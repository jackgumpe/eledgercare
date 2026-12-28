"""Hybrid expert projections. Triton moves raw words, PyTorch runs native dots.

The caller owns graph buffers, stream ordering and route validity. Keep every
source alive and immutable through final replay. Reject invalid original IDs
(range or per-row duplicates) before using results. Clamping only bounds loads.
"""

from collections.abc import Mapping

import torch
import triton
import triton.language as tl

_SHAPES = {"gate": (896, 1280), "up": (896, 1280), "down": (1280, 896)}
_WORDS = 896 * 1280
_BLOCK = 8192
_OPTIONS = dict(num_warps=8)


@triton.jit
def _packed_copy(W, IDs, Out, WORDS: tl.constexpr, BLOCK: tl.constexpr):
    tl.static_assert(WORDS % BLOCK == 0)
    q = tl.program_id(1)
    raw = tl.load(IDs + q)
    expert = tl.minimum(tl.maximum(raw, 0), 63).to(tl.int32)
    offsets = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    tl.store(Out + q * WORDS + offsets, tl.load(W + expert * WORDS + offsets))


@triton.jit(do_not_specialize=["group"])
def _direct_copy(W0, W1, W2, W3, W4, W5, W6, W7, IDs, Out, group,
                 WORDS: tl.constexpr, BLOCK: tl.constexpr):
    tl.static_assert(WORDS % BLOCK == 0)
    q = tl.program_id(1)
    raw = tl.load(IDs + q)
    expert = tl.minimum(tl.maximum(raw, 0), 63).to(tl.int32)
    # One group owns the entire destination slot, even for repeated IDs.
    if expert // 8 == group:
        member = expert % 8
        src = W0
        if member == 1:
            src = W1
        if member == 2:
            src = W2
        if member == 3:
            src = W3
        if member == 4:
            src = W4
        if member == 5:
            src = W5
        if member == 6:
            src = W6
        if member == 7:
            src = W7
        offsets = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
        tl.store(Out + q * WORDS + offsets, tl.load(src + offsets))


def _check(t, shape, device, dtype=torch.bfloat16):
    if (not isinstance(t, torch.Tensor) or t.device != device or t.layout != torch.strided
            or t.dtype != dtype or t.shape != shape or not t.is_contiguous() or t.is_neg()):
        raise ValueError(f"expected contiguous {dtype} {shape} on {device}")


def _rows(ids):
    if not isinstance(ids, torch.Tensor) or ids.ndim != 2 or ids.shape[0] not in (1, 2):
        raise ValueError("expected one or two rows of IDs")
    _check(ids, (ids.shape[0], 6), ids.device, torch.int64)
    if ids.is_cuda:
        if (not isinstance(_direct_copy, triton.JITFunction)
                or ids.device.index != torch.cuda.current_device()):
            raise ValueError("requires Triton JIT on the current CUDA device")
    elif ids.device.type != "cpu" or isinstance(_direct_copy, triton.JITFunction):
        raise ValueError("CPU testing requires Triton's interpreter")
    return ids.shape[0]


def _grid(ids, out):
    rows = _rows(ids)
    if not isinstance(out, torch.Tensor) or out.ndim != 3 or out.shape[1:] not in _SHAPES.values():
        raise ValueError("wrong output matrix dimensions")
    _check(out, (6 * rows, *out.shape[1:]), ids.device)
    return (_WORDS // _BLOCK, 6 * rows)


def _check_overlap(out, sources):
    # All tensors are contiguous. Check exact byte spans without reading device values.
    start = out.data_ptr()
    end = start + out.numel() * out.element_size()
    for source in sources:
        ptr = source.data_ptr()
        if ptr < end and ptr + source.numel() * source.element_size() > start:
            raise ValueError("staging output overlaps a source")


def copy_packed(weights, ids, out):
    """Fill caller-owned [6R,N,K] BF16 storage from a contiguous [64,N,K] bank."""
    grid = _grid(ids, out)
    _check(weights, (64, *out.shape[1:]), ids.device)
    _check_overlap(out, (weights, ids))
    _packed_copy[grid](weights.view(torch.int16), ids, out.view(torch.int16),
                       _WORDS, _BLOCK, **_OPTIONS)


def copy_direct(weights, ids, out):
    """Fill caller-owned [6R,N,K] BF16 storage from 64 original [N,K] matrices."""
    if not isinstance(weights, tuple) or len(weights) != 64:
        raise ValueError("expected a tuple of 64 original weights")
    grid = _grid(ids, out)
    for w in weights:
        _check(w, out.shape[1:], ids.device)
    _check_overlap(out, (*weights, ids))
    dest = out.view(torch.int16)
    for group in range(8):
        sources = tuple(w.view(torch.int16) for w in weights[8*group:8*group+8])
        _direct_copy[grid](*sources, ids, dest, group, _WORDS, _BLOCK, **_OPTIONS)


def _linear(copy, weights, ids, inputs, shape):
    # The last native call on this stream precedes release of this staging tensor.
    selected = torch.empty((len(inputs), *shape), device=ids.device, dtype=torch.bfloat16)
    copy(weights, ids, selected)
    return tuple(torch.nn.functional.linear(row, selected[i]) for i, row in enumerate(inputs))


@torch.no_grad()
def _project(copy, weights, x, ids):
    rows = _rows(ids)
    _check(x, (rows, 1280), ids.device)
    if not isinstance(weights, Mapping) or not _SHAPES.keys() <= weights.keys():
        raise ValueError("expected gate, up and down matrices")
    inputs = tuple(x[r:r+1] for r in range(rows) for _ in range(6))
    gate = _linear(copy, weights["gate"], ids, inputs, _SHAPES["gate"])
    act = tuple(torch.nn.functional.silu(g) for g in gate)
    up = _linear(copy, weights["up"], ids, inputs, _SHAPES["up"])
    product = tuple(a * u for a, u in zip(act, up, strict=True))
    down = _linear(copy, weights["down"], ids, product, _SHAPES["down"])
    return tuple(torch.cat(stage, dim=0).view(rows, 6, -1)
                 for stage in (gate, up, act, product, down))


def packed(bank, x, ids):
    return _project(copy_packed, bank, x, ids)


def direct(original, x, ids):
    return _project(copy_direct, original, x, ids)
