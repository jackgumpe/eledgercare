"""WP-0105 fixed-slot, device-indexed projections for one frozen expert layer."""

import torch
import triton
import triton.language as tl


_TILE_N = 16
_TILE_K = 128
_LAUNCH = dict(num_warps=4, num_stages=2)


@triton.jit
def _matvec(X, W, IDs, Y, K: tl.constexpr, N: tl.constexpr,
            PER_SLOT: tl.constexpr, TN: tl.constexpr, TK: tl.constexpr):
    tl.static_assert(N % TN == 0)
    tl.static_assert(K % TK == 0)
    slot = tl.program_id(1)
    n = tl.program_id(0) * TN + tl.arange(0, TN)

    # Clamp in signed int64 before narrowing. The caller rejects invalid records.
    raw = tl.load(IDs + slot)
    expert = tl.minimum(tl.maximum(raw, 0), 63).to(tl.int32)
    row = slot if PER_SLOT else slot // 6
    # Largest bank element offset is 64 * 1280 * 896 - 1, within int32.
    base = (expert * N + n) * K
    acc = tl.zeros((TN, TK), dtype=tl.float32)
    for start in range(0, K, TK):
        k = start + tl.arange(0, TK)
        x = tl.load(X + row * K + k).to(tl.float32)
        w = tl.load(W + base[:, None] + k[None, :]).to(tl.float32)
        acc += w * x[None, :]
    tl.store(Y + slot * N + n, tl.sum(acc, axis=1).to(tl.bfloat16))


def _check(tensor, shape, dtype, device):
    if (tensor.shape != shape or tensor.dtype != dtype or tensor.device != device
            or tensor.layout != torch.strided or not tensor.is_contiguous()
            or tensor.is_neg()):
        raise ValueError(f"expected contiguous {dtype} {shape} on {device}")


def _validate(bank, x, ids):
    if x.ndim != 2 or x.shape[0] not in (1, 2):
        raise ValueError("expected one or two input rows")
    rows = x.shape[0]
    _check(x, (rows, 1280), torch.bfloat16, x.device)
    _check(ids, (rows, 6), torch.int64, x.device)
    for key in ("gate", "up"):
        _check(bank[key], (64, 896, 1280), torch.bfloat16, x.device)
    _check(bank["down"], (64, 1280, 896), torch.bfloat16, x.device)


def _linear(weights, x, ids, per_slot):
    _, n, k = weights.shape
    rows = ids.shape[0]
    y = torch.empty((rows, 6, n), dtype=torch.bfloat16, device=x.device)
    grid = (n // _TILE_N, rows * 6)
    _matvec[grid](x, weights, ids, y, k, n, per_slot, _TILE_N, _TILE_K, **_LAUNCH)
    return y


def project(bank, x, ids):
    """Caller validates device route values and fences before consuming results."""
    _validate(bank, x, ids)
    if not x.is_cuda or x.device.index != torch.cuda.current_device():
        raise ValueError("requires tensors on the current CUDA device")
    if not isinstance(_matvec, triton.JITFunction):
        raise RuntimeError("requires Triton JIT execution")
    gate = _linear(bank["gate"], x, ids, False)
    up = _linear(bank["up"], x, ids, False)
    activated = torch.nn.functional.silu(gate)
    product = activated * up
    down = _linear(bank["down"], product, ids, True)
    return gate, up, activated, product, down
