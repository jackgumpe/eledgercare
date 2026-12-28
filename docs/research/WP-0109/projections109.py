"""WP-0109 shadow projections. The caller owns route rejection and graph storage."""

import torch
import torch.nn.functional as F

import gate108
import transport107


def _project(bank, x, ids, *, custom_gate):
    rows = len(x)
    if custom_gate:
        gate = gate108.gate(bank["gate"], x, ids)
        gate_rows = gate.view(-1, 896).split(1)
    else:
        inputs = tuple(x[r:r+1] for r in range(rows) for _ in range(6))
        gate_rows = transport107._linear(transport107.copy_packed, bank["gate"], ids,
                                         inputs, (896, 1280))

    # Preserve the original one-row BF16 boundaries. Every tuple uses q = 6*r+j.
    act = tuple(F.silu(g) for g in gate_rows)
    up_value = gate108.gate(bank["up"], x, ids)
    up_rows = up_value.view(-1, 896).split(1)
    product = tuple(a * u for a, u in zip(act, up_rows, strict=True))
    down = transport107._linear(transport107.copy_packed, bank["down"], ids,
                                product, (1280, 896))

    # Custom projections already occupy the final contiguous output storage.
    if not custom_gate:
        gate = torch.cat(gate_rows).view(rows, 6, 896)
    return (gate, up_value, *(torch.cat(stage).view(rows, 6, -1)
                              for stage in (act, product, down)))


def up(bank, x, ids):
    """Custom up only. Gate and down retain the packed-copy singleton path."""
    return _project(bank, x, ids, custom_gate=False)


def both(bank, x, ids):
    """Distinct gate and up calls on the same input. Down stays native."""
    return _project(bank, x, ids, custom_gate=True)
