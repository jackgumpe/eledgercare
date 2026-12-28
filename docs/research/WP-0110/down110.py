"""WP-0110. One packed BF16 down projection, one warp per output and slot.

Adapted from gate108. Here every flat slot q owns its own 896-word product,
including slots that share an expert across different physical rows.

The caller owns stable capture storage, stream ordering and validity checks on
the original IDs. Clamping bounds loads. Reject invalid routes before use.
"""

import re

import torch
import triton
import triton.language as tl

_OPTIONS = dict(num_warps=1, enable_fp_fusion=False)


@triton.jit
def _add(a, b):
    return tl.inline_asm_elementwise("add.rn.f32 $0, $1, $2;", constraints="=f,f,f",
                                     args=[a, b], dtype=tl.float32, is_pure=True, pack=1)


@triton.jit
def _merge(acc, shuffle: tl.constexpr):
    peer = tl.inline_asm_elementwise(shuffle, constraints="=f,f", args=[acc],
                                    dtype=tl.float32, is_pure=True, pack=1)
    return _add(acc, peer)


@triton.jit
def _down(W, X, IDs, Out):
    n = tl.program_id(0)
    q = tl.program_id(1)
    raw = tl.load(IDs + q)
    expert = tl.minimum(tl.maximum(raw, 0), 63).to(tl.int32)
    lane = tl.arange(0, 32)
    acc = tl.full((32,), 0., tl.float32)
    # Stripe s owns columns s + 32*t. Form a strict increasing left fold.
    for start in tl.static_range(0, 896, 32):
        w = tl.load(W + (expert * 1280 + n) * 896 + lane + start).to(tl.float32)
        x = tl.load(X + q * 896 + lane + start).to(tl.float32)
        term = tl.inline_asm_elementwise("mul.rn.f32 $0, $1, $2;", constraints="=f,f,f",
                                        args=[x, w], dtype=tl.float32, is_pure=True, pack=1)
        if start == 0:
            acc = term
        else:
            acc = _add(acc, term)

    # All lanes participate. Only lane zero stores the result of the half merges.
    acc = _merge(acc, "shfl.sync.bfly.b32 $0, $1, 16, 31, 0xffffffff;")
    acc = _merge(acc, "shfl.sync.bfly.b32 $0, $1, 8, 31, 0xffffffff;")
    acc = _merge(acc, "shfl.sync.bfly.b32 $0, $1, 4, 31, 0xffffffff;")
    acc = _merge(acc, "shfl.sync.bfly.b32 $0, $1, 2, 31, 0xffffffff;")
    acc = _merge(acc, "shfl.sync.bfly.b32 $0, $1, 1, 31, 0xffffffff;")
    tl.store(Out + q * 1280 + n + (lane & 0), acc.to(tl.bfloat16, fp_downcast_rounding="rtne"),
             mask=lane == 0)


def _rows(x):
    if not isinstance(x, torch.Tensor) or x.ndim != 3 or x.shape[0] not in (1, 2):
        raise ValueError("expected one or two rows of slot products")
    return x.shape[0]


def _metadata(W, x, ids, out):
    rows = _rows(x)
    spans = []
    for t, shape, dtype in ((W, (64, 1280, 896), torch.bfloat16),
                            (x, (rows, 6, 896), torch.bfloat16),
                            (ids, (rows, 6), torch.int64),
                            (out, (rows, 6, 1280), torch.bfloat16)):
        if (not isinstance(t, torch.Tensor) or t.device != x.device or t.layout != torch.strided
                or t.dtype != dtype or t.shape != shape or not t.is_contiguous() or t.is_neg()):
            raise ValueError(f"expected contiguous {dtype} {shape} on {x.device}")
        start = t.data_ptr()
        if not start or start % 16:
            raise ValueError("requires 16-byte aligned tensor addresses")
        end = start + t.numel() * t.element_size()
        if any(start < hi and lo < end for lo, hi in spans):
            raise ValueError("overlapping down buffers")
        spans.append((start, end))
    return rows


def launch(W, x, ids, out):
    """Fill independent BF16 [R,6,1280] storage and return the compiled kernel."""
    rows = _metadata(W, x, ids, out)
    if (not x.is_cuda or not isinstance(_down, triton.JITFunction)
            or x.device.index != torch.cuda.current_device()):
        raise ValueError("requires Triton JIT on the current CUDA device")
    return _down[(1280, 6 * rows)](W, x, ids, out, **_OPTIONS)


def down(W, x, ids):
    out = torch.empty((_rows(x), 6, 1280), dtype=torch.bfloat16, device=x.device)
    launch(W, x, ids, out)
    return out


def compile_offline():
    """Compile the same four aligned pointer types and options without device discovery."""
    from triton.backends.compiler import GPUTarget
    from triton.compiler import ASTSource

    signature = dict(W="*bf16", X="*bf16", IDs="*i64", Out="*bf16")
    attrs = {(i,): [["tt.divisibility", 16]] for i in range(4)}
    source = ASTSource(_down, signature, {}, attrs)
    return triton.compile(source, target=GPUTarget("cuda", 120, 32), options=_OPTIONS)


def _instructions(ptx):
    """Accept only the straight-line lowering under study. Ignore debug locations."""
    if (not re.search(r"(?m)^\.target sm_120a?$", ptx)
            or ptx.count(".entry ") != 1 or ".visible .entry _down(" not in ptx):
        raise ValueError("unexpected entry or target")
    params = re.findall(r"(?m)^\s*\.param[^\n]*\b_down_param_(\d+)", ptx)
    if params[:4] != ["0", "1", "2", "3"]:
        raise ValueError("unexpected pointer order")
    body = re.search(r"(?ms)^\.reqntid 32\s*\n\{\n(.*?)^\}", ptx)
    if not body:
        raise ValueError("expected exactly one 32-thread warp")
    for line in body[1].splitlines():
        line = line.partition("//")[0].strip()
        if not line or line.startswith((".loc", ".reg")) or line.endswith(":"):
            continue
        if not line.endswith(";"):
            raise ValueError("unexpected PTX statement")
        yield "".join(line[:-1].split())


def _check_trace(ops):
    # Match the pinned compiler's register flow including address strides. A
    # changed lowering needs inspection even if instruction counts still agree.
    defined = set()

    def step(op, *args):
        line = next(ops, "")
        dst, _, sources = line[len(op):].partition(",")
        if (not line.startswith(op) or sources != ",".join(args)
                or not re.fullmatch(r"%[a-z]+[0-9]+", dst) or dst in defined):
            raise ValueError(f"expected {op} with {args}, saw {line}")
        defined.add(dst)
        return dst

    def require(expected):
        line = next(ops, "")
        if line != expected:
            raise ValueError(f"expected {expected}, saw {line}")

    def load(ptr, bits):
        dst = step(f"mov.u{bits}", "0x0")
        require(f"ld.global.b{bits}{{{dst}}},[{ptr}+0]")
        return dst

    def operand(ptr):
        return step("cvt.f32.bf16", load(ptr, 16))

    w = step("ld.param.b64", "[_down_param_0]")
    x = step("ld.param.b64", "[_down_param_1]")
    n = step("mov.u32", "%ctaid.x")
    ids = step("ld.param.b64", "[_down_param_2]")
    q = step("mov.u32", "%ctaid.y")
    out = step("ld.param.b64", "[_down_param_3]")
    raw = load(step("mad.wide.u32", q, "8", ids), 64)
    bounded = step("min.s64", step("max.s64", raw, "0"), "63")
    expert = step("cvt.u32.u64", bounded)
    lane = step("and.b32", step("mov.u32", "%tid.x"), "31")
    offset = step("mul.lo.s32", step("mad.lo.s32", expert, "1280", n), "896")
    base = step("mad.wide.s32", offset, "2", w)
    lane_bytes = step("mul.wide.u32", lane, "2")
    wp = step("add.s64", base, lane_bytes)
    first = operand(wp)
    # Product addresses must scale the flat slot q itself, never a row or expert.
    product = step("mul.lo.s32", q, "896")
    xp = step("add.s64", step("mad.wide.u32", product, "2", x), lane_bytes)
    acc = step("mul.rn.f32", operand(xp), first)
    for t in range(1, 28):
        delta = str(64 * t)
        weight = operand(step("add.s64", wp, delta))
        value = operand(step("add.s64", xp, delta))
        acc = step("add.rn.f32", acc, step("mul.rn.f32", value, weight))

    for distance in (16, 8, 4, 2, 1):
        peer = step("shfl.sync.bfly.b32", acc, str(distance), "31", "0xffffffff")
        acc = step("add.rn.f32", acc, peer)
    pred = step("setp.eq.b32", lane, "0")
    op = step("mad.wide.u32", step("mul.lo.s32", q, "1280"), "2", out)
    op = step("mad.wide.u32", n, "2", op)
    result = step("cvt.rn.bf16.f32", acc)
    require(f"@{pred}st.global.b16[{op}+0],{{{result}}}")
    require("ret")
    if next(ops, None) is not None:
        raise ValueError("extra instructions")


def inspect_ptx(ptx):
    """Check offline or actual launch kernel.asm['ptx'] outside capture."""
    try:
        if not isinstance(ptx, str):
            raise ValueError("expected PTX text")
        _check_trace(_instructions(ptx))
    except ValueError as err:
        return dict(passed=False, reason=str(err))
    return dict(passed=True, reason=None, lanes=32, products=28, fp32_adds=32,
                merges=[16, 8, 4, 2, 1], bf16_rounds=1)
