"""WP-0107 exact operand probes. Only run() calls the unmodified GPU grid.

Coordinates are [active input column, flat slot, output]. Each checksum sums
the unsigned BF16 words weighted by their one-based contiguous positions.
The largest check has 1280 * 12 * 896 words. Even all 65535 fits signed int64.
Counters use bit equality independent of the checksums.
"""

import torch
from torch.nn.functional import linear

_PROJECTIONS = ("gate", "up", "down")
_DIGITS = (0, 1, 2, 3, "dense")
_BATCH = 64


def _routes():
    a = [3, 63, 4, 1, 0, 2]
    b = [7, 10, 6, 8, 5, 9]
    return {"one": [a], "apart": [a.copy(), b], "reverse": [b[::-1], a[::-1]]}


def _fill(bank, m, digit):
    """One disposable contiguous bank. At most one expert's worth per scratch array."""
    _, n, k = bank.shape
    offsets = torch.arange(n * k, dtype=torch.int32, device=bank.device)
    if digit == "dense":
        # Both production K are even, so a flat offset has column parity.
        parity = torch.arange(n, device=bank.device, dtype=torch.int32)[:, None]
        signs = (offsets.view(n, k) + parity).remainder_(2).mul_(-2).add_(1)
        signs[:, 0].mul_(2)
        bank.copy_(signs)
        return
    for expert in range(64):
        address = offsets + (m * 64 + expert) * n * k
        address.bitwise_right_shift_(7 * digit).bitwise_and_(127).add_(1)
        bank[expert].view(-1).copy_(address)


def _probes(k, rows, down, dense, device):
    """One storage block of contiguous singleton inputs, reused across slots."""
    count = 6 * rows if down else rows
    if dense:
        return torch.ones((1, count, k), dtype=torch.bfloat16, device=device)
    x = torch.zeros((k, count, k), dtype=torch.bfloat16, device=device)
    # Powers of two through 2**88. The largest expected product is 2**95.
    scales = torch.tensor([256.0**u for u in range(count)], dtype=torch.float32, device=device)
    x.diagonal(dim1=0, dim2=2).copy_(scales[:, None])
    return x


def _expected(m, n, k, digit, ids, start, stop):
    """Compute unsigned BF16 words without reading either operand or rounding to BF16."""
    outputs = torch.arange(n, device=ids.device, dtype=torch.int32)
    slots = ids.numel()
    if digit == "dense":
        # Sum of an even alternating series plus one extra signed unit.
        return (0x3f80 + 0x8000 * (outputs % 2)).expand(1, slots, n)
    columns = torch.arange(start, stop, device=ids.device, dtype=torch.int32)
    experts = ids.reshape(-1, 1).to(torch.int32)
    base = (64 * m + experts) * (n * k) + outputs * k
    address = base[None, :, :] + columns[:, None, None]
    labels = ((address // (128**digit)) % 128) + 1
    # Integers 1..128 are exact in BF16. Scaling by 256**u increases
    # the exponent by 8*u without changing any stored fraction bit.
    unit = labels.float().view(torch.int32) >> 16
    u = torch.arange(slots, device=ids.device, dtype=torch.int32)
    if m != 2:
        u = u // 6
    return unit + 1024 * u[:, None]


def _words(t):
    if t.dtype != torch.bfloat16 or not t.is_contiguous():
        raise ValueError("expected contiguous BF16 projection output")
    return t.view(torch.int16).to(torch.int32).bitwise_and_(65535)


def _compare(expected, native, grid, start):
    """Summarize one batch on device. Never branch on a comparison result here."""
    if expected.shape != native.shape or native.shape != grid.shape:
        raise ValueError("projection shape changed")
    offset = start * expected.shape[1] * expected.shape[2]
    want, ref, got = (v.reshape(-1) for v in (expected, _words(native), _words(grid)))
    positions = torch.arange(offset + 1, offset + 1 + want.numel(),
                             device=want.device, dtype=torch.int64)
    totals = [(v * positions).sum() for v in (want, ref, got)]
    totals.append((ref != got).sum())
    for v in (ref, got):
        bad = (v != want).int()
        # argmax returns the first max. Ignore the sample when bad.sum() is zero.
        index = bad.argmax().view(1)
        totals.extend([bad.sum(), ((v & 0x7f80) == 0x7f80).sum(), index[0] + offset,
                       want.index_select(0, index)[0], v.index_select(0, index)[0]])
    return torch.stack(totals)


def _record(name, route, digit, columns, slots, n, batches):
    """One host transfer per check. Preserve the first fault even across batches."""
    rows = torch.stack(batches).cpu().tolist()
    values = [sum(v) for v in zip(*rows, strict=True)]
    result = dict(projection=name, route=route, digit=digit, columns=columns,
                  words=columns * slots * n, disagree=values[3],
                  checksum=dict(oracle=values[0], native=values[1], grid=values[2]))
    for arm, begin in (("native", 4), ("grid", 9)):
        first = None
        for row in rows:
            if row[begin]:
                at, expected, actual = row[begin+2:begin+5]
                column, slot = divmod(at // n, slots)
                first = [column, slot, at % n, expected, actual]
                break
        result[arm] = dict(bad=values[begin], nonfinite=values[begin+1], first=first)
    return result


def _sweep(bank, m, digit, route, rows, grid):
    _, n, k = bank.shape
    down = m == 2
    ids = torch.tensor(rows, device=bank.device, dtype=torch.int64)
    oracle_ids = ids.clone()
    x = _probes(k, len(rows), down, digit == "dense", bank.device)
    # Host selection is for the static diagnostic reference only. The grid
    # receives the full bank and device IDs. Down reads a separate vector per slot.
    jobs = [(6*r+j if down else r, bank[e])
            for r, row in enumerate(rows) for j, e in enumerate(row)]
    batches = []
    for start in range(0, len(x), _BATCH):
        stop = min(start + _BATCH, len(x))
        native, actual = [], []
        for c in range(start, stop):
            inputs = x[c]
            native.extend(linear(inputs[u:u+1], weight) for u, weight in jobs)
            values = inputs.view(len(rows), 6, k) if down else inputs
            output = grid(bank, values, ids, down)
            if output.shape != (len(rows), 6, n) or not output.is_contiguous():
                raise ValueError("grid layout changed")
            actual.append(output)
        expected = _expected(m, n, k, digit, oracle_ids, start, stop)
        batches.append(_compare(expected, torch.cat(native).view_as(expected),
                                torch.stack(actual).view_as(expected), start))
    return _record(_PROJECTIONS[m], route, digit, len(x), ids.numel(), n, batches)


@torch.inference_mode()
def run(device):
    """Run all 45 checks on the caller's current stream, including after mismatches."""
    import slot

    device = torch.device(device)
    if device.type != "cuda" or device.index not in (None, torch.cuda.current_device()):
        raise ValueError("address probes require the caller's current CUDA device")
    routes = _routes()
    checks = []
    storage = torch.empty((64, 896, 1280), dtype=torch.bfloat16, device=device)
    for m in range(3):
        bank = storage.view(64, 1280, 896) if m == 2 else storage
        for digit in _DIGITS:
            _fill(bank, m, digit)
            for route, rows in routes.items():
                checks.append(_sweep(bank, m, digit, route, rows, slot._linear))
    return dict(routes=routes, checks=checks)
