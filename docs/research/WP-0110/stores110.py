"""WP-0110 down slot and store checks, adapted from WP-0108 stores108.

The raw transcript for a batch is little-endian BF16 in [column, repeat,
prefix + flattened outputs + suffix] order. Compare every word before reducing
to a digest. Offline verification reconstructs the complete expected transcript.
A failed digest plus counts and a witness diagnose a failure, but cannot recover
all actual bytes. No Torch dependency for the reader.
"""

import hashlib
import struct
import sys
from functools import lru_cache
from typing import NamedTuple

N, K, S, G = 1280, 896, 6, 32
BATCH = 64
POISON = (0x7FC1, -45)  # 0x7fc1 and 0xffd3 as signed int16
GUARDS = ((0x5555, 0x2AAA), (0x5556, 0x2AAB))
SPOTS = (0, 5, 7, 31, 32, 127, 128, 129, 255, 256, 511, 512, 767, 768, 895)


class Batch(NamedTuple):
    digit: int | str
    name: str
    ids: tuple
    scales: tuple
    cols: tuple


def _scales(rows, sign):
    # q = 6*r + slot. The label at q has magnitude in [256**q, 128*256**q].
    # These intervals are disjoint even when slots share a source expert.
    return tuple(sign * (-256.0)**q for q in range(rows * S))


def _layouts():
    a = (3, 63, 4, 1, 0, 2)
    b = (7, 10, 6, 8, 5, 9)
    full = tuple(range(K))
    yield "one", (a,), _scales(1, 1), full
    yield "second", (b[::-1],), _scales(1, -1), full
    yield "apart", (a, b), _scales(2, 1), full
    yield "reverse", (b[::-1], a[::-1]), _scales(2, -1), full
    yield "shared", (a, a[1:] + a[:1]), _scales(2, 1), full
    groups = [tuple((6 * i + j) % 64 for j in (3, 5, 4, 1, 0, 2)) for i in range(11)]
    for i, row in enumerate(groups):
        yield f"single{i}", (row,), _scales(1, -1), SPOTS
        yield f"pair{i}", (row, groups[(i + 1) % 11][::-1]), _scales(2, -1), SPOTS


def _plan():
    for digit in (0, 1, 2, 3, "dense"):
        for name, ids, scales, columns in _layouts():
            cols = (0,) if digit == "dense" else columns
            for start in range(0, len(cols), BATCH):
                yield Batch(digit, name, ids, scales, cols[start:start + BATCH])


def _word(value):
    # Exact integers 1..128 times a signed power of two.
    return struct.pack("<f", value)[2:]


@lru_cache(maxsize=8192)
def _slot(expert, scale, digit, tile):
    words = [_word(i * scale) for i in range(1, 129)]
    return b"".join(words[((expert * N + n) * K + 128 * tile) // 128**digit % 128]
                    for n in range(N))


def _expected(p):
    """K is a multiple of 128, so every higher digit is constant over a tile."""
    def payload(c):
        if p.digit == "dense":
            return b"".join((_word(s) + _word(-s)) * (N // 2) for s in p.scales)
        if p.digit == 0:
            return b"".join(_word(s * (1 + c % 128)) * N for s in p.scales)
        experts = (e for row in p.ids for e in row)
        return b"".join(_slot(e, s, p.digit, c // 128)
                        for e, s in zip(experts, p.scales, strict=True))

    def pair(c):
        data = payload(c)
        return b"".join(struct.pack("<H", a) * G + data + struct.pack("<H", b) * G
                        for a, b in GUARDS)

    if p.digit != 0 and p.cols[0] // 128 == p.cols[-1] // 128:
        return pair(p.cols[0]) * len(p.cols)
    return b"".join(map(pair, p.cols))


def _fill(torch, bank, digit):
    offsets = torch.arange(N * K, dtype=torch.int32, device=bank.device)
    if digit == "dense":
        rows = torch.arange(N, dtype=torch.int32, device=bank.device)[:, None]
        signs = (offsets.view(N, K) + rows).remainder_(2).mul_(-2).add_(1)
        signs[:, 0].mul_(2)  # An even alternating sum plus one signed unit.
        bank.copy_(signs)
        return
    # 64*N*K < 128**4. Together the four digits identify the full address.
    for e in range(64):
        a = offsets + e * N * K
        a.bitwise_right_shift_(7 * digit).bitwise_and_(127).add_(1)
        bank[e].view(-1).copy_(a)


def _inputs(torch, p, device):
    scale = torch.tensor(p.scales, dtype=torch.bfloat16, device=device)
    ids = torch.tensor(p.ids, dtype=torch.int64, device=device)
    if p.digit == "dense":
        x = scale[:, None].expand(len(scale), K).contiguous()[None]
    else:
        x = torch.zeros((K, len(scale), K), dtype=torch.bfloat16, device=device)
        x.diagonal(dim1=0, dim2=2).copy_(scale[:, None])
    return x.view(-1, len(p.ids), S, K), ids


def _compare(torch, p, actual):
    raw = actual.numpy().tobytes()
    expected = _expected(p)
    bad = poison = paired = guards = 0
    witness = None
    if raw != expected:
        diff = actual != torch.frombuffer(bytearray(expected), dtype=torch.int16).view_as(actual)
        bad = int(diff[:, :, G:-G].sum())
        guards = int(diff.sum()) - bad
        retained = [actual[:, j, G:-G] == v for j, v in enumerate(POISON)]
        poison = sum(int(t.sum()) for t in retained)
        paired = int((retained[0] & retained[1]).sum())
        i = int(diff.flatten().int().argmax())
        witness = [i, int(actual.flatten()[i]) & 0xFFFF]
    return dict(name=p.name, digit=p.digit, column=p.cols[0], sha256=hashlib.sha256(raw).hexdigest(),
                bad=bad, poison=poison, paired=paired, guards=guards, witness=witness)


def _fault(p, check, expected=None):
    i, word = check["witness"]
    launch, pos = divmod(i, len(p.ids) * S * N + 2 * G)
    col, repeat = divmod(launch, 2)
    expected = struct.unpack_from("<H", _expected(p) if expected is None else expected, 2 * i)[0]
    f = dict(name=p.name, digit=p.digit, column=p.cols[col], repeat=repeat,
             expected=expected, actual=word)
    if pos < G:
        return dict(f, guard="prefix", index=pos)
    pos -= G
    if pos >= len(p.ids) * S * N:
        return dict(f, guard="suffix", index=pos - len(p.ids) * S * N)
    slot, output = divmod(pos, N)
    row, slot = divmod(slot, S)
    return dict(f, row=row, slot=slot, q=S * row + slot, expert=p.ids[row][slot], output=output)


def _summary(checks):
    first = None
    launches = words = 0
    for p, c in zip(_plan(), checks):
        launches += 2 * len(p.cols)
        words += 2 * len(p.cols) * len(p.ids) * S * N
        if first is None and c["witness"] is not None:
            first = _fault(p, c)
    counts = {k: sum(c[k] for c in checks) for k in ("bad", "poison", "paired", "guards")}
    return dict(passed=first is None, first=first, checks=len(checks), launches=launches,
                words=words, guard_words=launches * 2 * G, **counts)


def run(device, launch):
    """Each repeat has separate output storage within a guarded batch arena."""
    import torch

    if sys.byteorder != "little":
        raise RuntimeError("little-endian host required")
    with torch.inference_mode():
        bank = torch.empty((64, N, K), dtype=torch.bfloat16, device=device)
        checks = []
        digit = layout = None
        for p in _plan():
            if digit != p.digit:
                _fill(torch, bank, p.digit)
                digit = p.digit
            key = (p.digit, p.name)
            if layout != key:
                x, ids = _inputs(torch, p, device)
                layout = key
            width = len(p.ids) * S * N + 2 * G
            arena = torch.empty((len(p.cols), 2, width), dtype=torch.int16, device=device)
            for j, (a, b) in enumerate(GUARDS):
                arena[:, j, :G].fill_(a)
                arena[:, j, G:-G].fill_(POISON[j])
                arena[:, j, -G:].fill_(b)
            for i, col in enumerate(p.cols):
                for j in range(2):
                    out = arena[i, j, G:-G].view(torch.bfloat16).view(len(p.ids), S, N)
                    launch(bank, x[col], ids, out)
            checks.append(_compare(torch, p, arena.cpu()))
            if checks[-1]["guards"]:
                break
        return dict(_summary(checks), checks=checks)


def _require(ok):
    if not ok:
        raise ValueError("invalid stores110 evidence")


def _check(p, c):
    _require(type(c) is dict and set(c) == {
        "name", "digit", "column", "sha256", "bad", "poison", "paired", "guards", "witness"})
    _require(c["name"] == p.name and type(c["digit"]) is type(p.digit) and c["digit"] == p.digit)
    _require(type(c["column"]) is int and c["column"] == p.cols[0])
    digest = c["sha256"]
    _require(type(digest) is str and len(digest) == 64 and all(ch in "0123456789abcdef" for ch in digest))
    _require(all(type(c[k]) is int for k in ("bad", "poison", "paired", "guards")))
    bad, poison, paired, guards = (c[k] for k in ("bad", "poison", "paired", "guards"))
    pairs = len(p.cols) * len(p.ids) * S * N
    _require(0 <= 2 * paired <= poison <= bad <= 2 * pairs and poison - paired <= pairs)
    _require(0 <= guards <= 4 * G * len(p.cols))
    expected = _expected(p)
    _require((hashlib.sha256(expected).hexdigest() == digest) == (bad + guards == 0))
    w = c["witness"]
    if not (bad + guards):
        _require(w is None)
        return
    _require(type(w) is list and len(w) == 2 and all(type(i) is int for i in w))
    i, word = w
    _require(0 <= i < len(expected) // 2 and 0 <= word < 65536)
    _require(struct.unpack_from("<H", expected, 2 * i)[0] != word)
    # Earlier words must be intact if this is the first differing word.
    size = len(p.ids) * S * N
    launch, pos = divmod(i, size + 2 * G)
    prior_outputs = launch * size + min(size, max(0, pos - G))
    _require(bad <= 2 * pairs - prior_outputs)
    _require(guards <= 4 * G * len(p.cols) - (i - prior_outputs))
    _require(paired <= pairs - (launch + 1) // 2 * size
             - (min(size, max(0, pos - G)) if launch % 2 == 0 else 0))
    fault = _fault(p, c, expected)
    if "guard" in fault:
        _require(guards > 0)
    else:
        retained = word == (POISON[fault["repeat"]] & 0xFFFF)
        _require(poison > 0 if retained else bad > poison)
    if bad + guards == 1:
        patched = bytearray(expected)
        struct.pack_into("<H", patched, 2 * i, word)
        _require(hashlib.sha256(patched).hexdigest() == digest)


def verify(record):
    """Reject malformed records and incomplete runs except at the first guard stop."""
    _require(type(record) is dict and type(record.get("checks")) is list)
    checks = record["checks"]
    plan = list(_plan())
    _require(0 < len(checks) <= len(plan))
    for i, c in enumerate(checks):
        _check(plan[i], c)
        _require(not c["guards"] or i == len(checks) - 1)
    _require(len(checks) == len(plan) or checks[-1]["guards"] > 0)
    summary = _summary(checks)
    # Preserve JSON scalar types including the distinction between False and 0.
    top = {k: v for k, v in record.items() if k != "checks"}
    target = {k: v for k, v in summary.items() if k != "checks"}
    _require(set(top) == set(target))
    _require(all(type(top[k]) is type(value) for k, value in target.items()))
    if target["first"] is not None:
        _require(set(top["first"]) == set(target["first"]))
        _require(all(type(top["first"][k]) is type(v) for k, v in target["first"].items()))
    _require(top == target)
    return summary
