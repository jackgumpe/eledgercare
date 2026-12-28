"""WP-0105 fixed slot dispatch with BF16 width-one projections.

The caller owns route validity, fencing and capture buffers. It must check the
original IDs for bounds and per-row uniqueness before accepting any outputs.
Only the diagnostic reference selects experts on the host.
"""

from collections.abc import Mapping

EXPERTS, SLOTS, HIDDEN, INNER = 64, 6, 1280, 896


def _validate(bank, x, ids):
    """Check metadata only, including when called during stream capture."""
    import torch

    if not isinstance(x, torch.Tensor) or x.ndim != 2 or x.shape[0] not in (1, 2):
        raise ValueError("expected one or two input rows")
    if x.device.type not in ("cpu", "cuda") or not isinstance(bank, Mapping):
        raise ValueError("expected a CPU or CUDA tensor and an expert bank")

    def require(name, value, shape, dtype):
        if (not isinstance(value, torch.Tensor) or value.layout != torch.strided
                or value.shape != shape or value.dtype != dtype
                or value.device != x.device or not value.is_contiguous()):
            raise ValueError(f"{name} must be contiguous {dtype} {shape} on {x.device}")

    rows = x.shape[0]
    require("x", x, (rows, HIDDEN), torch.bfloat16)
    require("ids", ids, (rows, SLOTS), torch.int64)
    for name in ("gate", "up"):
        require(name, bank.get(name), (EXPERTS, INNER, HIDDEN), torch.bfloat16)
    require("down", bank.get("down"), (EXPERTS, HIDDEN, INNER), torch.bfloat16)


def _linear(weights, route, inputs):
    import torch

    # Only this projection's six or twelve selected matrices need to stay live.
    # All indexing below uses fixed slot offsets. The route itself stays on device.
    selected = torch.index_select(weights, 0, route)
    return tuple(torch.nn.functional.linear(row, selected[i]) for i, row in enumerate(inputs))


def project(bank, x, ids):
    """Gather weights by device ID and return gate, up, SiLU, product and down.

    Row r and original gate slot s always occupy flat destination 6*r + s.
    The bounds clamp is defensive. It cannot establish route validity.
    """
    import torch

    _validate(bank, x, ids)
    with torch.no_grad():
        rows = x.shape[0]
        route = ids.reshape(-1).clamp(0, EXPERTS - 1)
        inputs = tuple(x[r:r+1] for r in range(rows) for _ in range(SLOTS))
        gate = _linear(bank["gate"], route, inputs)
        act = tuple(torch.nn.functional.silu(g) for g in gate)
        up = _linear(bank["up"], route, inputs)
        product = tuple(a * u for a, u in zip(act, up, strict=True))
        down = _linear(bank["down"], route, product)
        return tuple(torch.cat(stage, dim=0).view(rows, SLOTS, -1)
                     for stage in (gate, up, act, product, down))


def reference(bank, x, ids):
    """Host diagnostic only. Visit active experts in ID order within each row."""
    import torch
    from torch.nn import functional as F

    _validate(bank, x, ids)
    routes = ids.tolist()
    if any(len(set(row)) != SLOTS or min(row) < 0 or max(row) >= EXPERTS for row in routes):
        raise ValueError("invalid diagnostic route")
    with torch.no_grad():
        packed = []
        for r, row in enumerate(routes):
            restored = [None] * SLOTS
            for s, expert in sorted(enumerate(row), key=lambda pair: pair[1]):
                gate = F.linear(x[r:r+1], bank["gate"][expert])
                act = F.silu(gate)
                up = F.linear(x[r:r+1], bank["up"][expert])
                product = act * up
                down = F.linear(product, bank["down"][expert])
                restored[s] = (gate, up, act, product, down)
            packed.extend(restored)
        return tuple(torch.stack(stage).reshape(len(routes), SLOTS, -1)
                     for stage in zip(*packed, strict=True))
