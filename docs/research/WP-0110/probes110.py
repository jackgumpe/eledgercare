"""WP-0110 per-slot down arithmetic challenges and offline word verifier.

Evidence is base64(zlib(little-endian BF16 words)). Concatenate R=1 then R=2,
each in [repeat, turn, native/custom, row, slot, output] order. Only run needs
Torch. The fitted old grid is a prediction, never invoked as a second kernel.
"""

from array import array
import base64
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import struct
import sys
import zlib

from triple107 import reconstruct


K, N, FRESH = 896, 1280, 4096
ROUTE = (3, 63, 4, 1, 0, 2)
ROUTES = (ROUTE, ROUTE[::-1])
TURNS = 22 + (3 * FRESH + N - 1) // N
RAW_BYTES = (1 + 2) * 2 * TURNS * 2 * 6 * N * 2
PRIOR = "559d0790f646108a864cceb70be52d080ffbb349c7c84e2f0a4e50d0eb795f22"


def _panel():
    a, b, t = -11/256, -2**-13, -3 * 2**-31
    rows = [{0: a, 1: b, h: t, h+1: t} for h in (2, 32, 128)]
    rows += [{0: t, 1: t, 2: a, 3: b}, {0: a, 1: b, 47: t, 48: t}]
    for i, j, m in ((0, 128, 1), (0, 33, 32), (95, 15, 127), (1, 0, 2),
                    (16, 0, 17), (63, 255, 128), (32, 0, 48), (0, 256, 1),
                    (512, 0, 768), (K//2, 0, K//2+1)):
        rows.append({i: 2**26, j: 1, m: -2**26})
    rows += [{0: s*x, 1: s*2**-8} for s in (1, -1) for x in (1, 129/128)]
    rows += [{0: 1, 128: -2**-27, 256: -1, 384: a, 512: b}, {K-1: 1}, {K-1: -1}]
    return rows


def _excluded():
    # Reproduce both adaptive query traces, including each final holdout batch.
    path = Path(__file__).resolve().parents[1] / "WP-0107/evidence/trial-8.json"
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PRIOR:
        raise ValueError("wrong prior trace")
    seen = {tuple(sorted(row)) for row in _panel() if len(row) == 3}
    for name in ("native", "grid"):
        source = json.loads(raw)["trees"][str(K)][name]
        answers = iter(source["answers"])

        def replay(batch):
            seen.update(tuple(sorted(t)) for t in batch)
            return list(map(int, next(answers)))

        report = reconstruct(K, replay)
        if report != {k: v for k, v in source.items() if k != "answers"} or next(answers, None):
            raise ValueError("prior reconstruction")
    return seen


def _fixtures():
    rows, seen = _panel(), _excluded()
    rng = Random(110)
    digest = sha256()
    for _ in range(FRESH):
        while True:
            a, b, c = sorted(rng.sample(range(K), 3))
            if (a, b, c) not in seen:
                break
        seen.add((a, b, c))
        digest.update(struct.pack("<3H", a, b, c))
        for i, j, m in ((a, b, c), (b, c, a), (c, a, b)):
            rows.append({i: 1, j: 2**26, m: -2**26})
    rows.append({})  # positive-zero padding in the final turn
    return rows, digest.hexdigest()


def _predict(terms, old=False):
    # Dyadic witness products are exact. Each nontrivial sum fits binary64
    # before rounding to FP32. Empty positions add positive zero.
    def add(a, b):
        if not a or not b:
            return a + b
        return struct.unpack("<f", struct.pack("<f", a + b))[0]

    lanes = [0.] * (128 if old else 32)
    for i, v in sorted(terms.items()):
        j = i % len(lanes)
        lanes[j] = add(lanes[j], v)
    if old:
        groups = [0.] * 16
        for i, v in enumerate(lanes):
            groups[i//8] = add(groups[i//8], v)
        lanes = groups
    while len(lanes) > 1:
        h = len(lanes)//2
        lanes = [add(lanes[i], lanes[i+h]) for i in range(h)]
    u = struct.unpack("<I", struct.pack("<f", lanes[0]))[0]
    return (u + 0x7fff + ((u >> 16) & 1)) >> 16


def _predictions(rows):
    expected = [_predict(v) for v in rows]
    old = [_predict(v, True) for v in rows]
    counts = dict(fresh=FRESH, old_panel=sum(x != y for x, y in zip(expected[:22], old[:22])),
                  old_triples=sum(expected[i:i+3] != old[i:i+3] for i in range(22, len(rows)-1, 3)))
    if counts["old_panel"] != 5 or not counts["old_triples"]:
        raise ValueError("negative control did not distinguish down orders")
    for values in (expected, old):
        if any(sorted(values[i:i+3]) != [0, 0, 0x3f80] for i in range(22, len(rows)-1, 3)):
            raise ValueError("invalid cancellation prediction")
    return expected, counts


def _words(width):
    return 2 * TURNS * width * 6 * N


def precheck():
    """CPU-only fixture census. No Torch, device or kernel needed."""
    rows, digest = _fixtures()
    _, counts = _predictions(rows)
    return dict(passed=True, **counts, triples_sha256=digest, turns=TURNS,
                words_per_arm=_words(1) + _words(2))


def _summary(raw, rows):
    expected, counts = _predictions(rows)
    # Each physical product q = 6*r+s is scaled by 2**q. On these finite
    # dyadics that raises each nonzero BF16 exponent by q without changing
    # rounding or sign. The interleaved +0 words must remain positive zeros.
    scaled = [[w + 128*q if w else 0 for w in expected] for q in range(12)]
    first = None
    offset = 0
    block = struct.Struct(f"<{N}H")
    for width in (1, 2):
        count = dict(words_per_arm=_words(width), native_bad=0, custom_bad=0, disagree=0)
        counts[str(width)] = count
        for repeat in range(2):
            for turn in range(TURNS):
                step = width * 6 * block.size
                for r, route in enumerate(ROUTES[:width]):
                    for s, expert in enumerate(route):
                        native = block.unpack_from(raw, offset)
                        custom = block.unpack_from(raw, offset + step)
                        offset += block.size
                        # Invert the in-tile shift to recover each source probe.
                        shift = ROUTE.index(expert) + repeat
                        cols = [n//16*16 + (n-shift) % 16 for n in range(N)]
                        if turn < 22:
                            indices = [(turn+n) % 22 for n in cols]
                        else:
                            indices = [min(len(rows)-1, 22+(turn-22)*N+n) for n in cols]
                        target = scaled[6*r+s]
                        want = tuple(target[i] for i in indices)
                        if want == native == custom:
                            continue
                        for n, (w, a, b) in enumerate(zip(want, native, custom, strict=True)):
                            count["native_bad"] += a != w
                            count["custom_bad"] += b != w
                            count["disagree"] += a != b
                            if first is None and (a != w or b != w):
                                first = dict(width=width, repeat=repeat, turn=turn, row=r, slot=s,
                                             expert=expert, output=n, probe=indices[n],
                                             expected=w, native=a, custom=b)
                offset += step
    return dict(passed=first is None, first=first, counts=counts)


def _record(raw, rows, digest):
    if len(raw) != RAW_BYTES:
        raise ValueError("incomplete arithmetic capture")
    return dict(version=110, triples_sha256=digest, words_sha256=sha256(raw).hexdigest(),
                words=base64.b64encode(zlib.compress(raw)).decode("ascii"), **_summary(raw, rows))


def _same(got, want):
    # bool and int compare equal in Python. Reject such substitutions in evidence.
    if type(got) is not type(want):
        return False
    if type(want) is dict:
        return got.keys() == want.keys() and all(_same(got[k], v) for k, v in want.items())
    return got == want


def verify(record):
    """Recompute all counts without Torch. Malformed records raise ValueError."""
    fields = {"version", "triples_sha256", "words_sha256", "words", "passed", "first", "counts"}
    if type(record) is not dict or set(record) != fields:
        raise ValueError("probe fields")
    text = record["words"]
    if type(text) is not str or len(text) >= 2**20:
        raise ValueError("probe encoding")
    data = base64.b64decode(text, validate=True)
    inflater = zlib.decompressobj()
    try:
        raw = inflater.decompress(data, RAW_BYTES+1)
    except zlib.error as exc:
        raise ValueError("probe compression") from exc
    if (not inflater.eof or inflater.unused_data or len(raw) != RAW_BYTES
            or base64.b64encode(data).decode("ascii") != text
            or record["words_sha256"] != sha256(raw).hexdigest()):
        raise ValueError("damaged probe payload")
    rows, digest = _fixtures()
    if type(record["version"]) is not int or record["version"] != 110 or record["triples_sha256"] != digest:
        raise ValueError("probe identity")
    summary = _summary(raw, rows)
    supplied = {k: record[k] for k in summary}
    if not _same(supplied, summary):
        raise ValueError("probe summary")
    return summary


def _capture(device, launch, rows):
    import torch
    source = torch.zeros((len(rows), K), dtype=torch.bfloat16, device="cpu")
    entries = [(i, c, v) for i, row in enumerate(rows) for c, v in row.items()]
    i, c, v = (torch.tensor(col, device="cpu") for col in zip(*entries))
    source[i, c] = v.to(torch.bfloat16)
    source = source.to(device)
    bank = torch.zeros((64, N, K), dtype=torch.bfloat16, device=device)
    column = torch.arange(N, device=device)
    packed = array("h")
    for width in (1, 2):
        ids = torch.tensor(ROUTES[:width], dtype=torch.int64, device=device)
        scales = torch.tensor([2**q for q in range(6*width)], device=device, dtype=torch.bfloat16)
        x = scales.view(width, 6, 1).expand(width, 6, K).contiguous()
        out = torch.empty((width, 6, N), dtype=torch.bfloat16, device=device)
        if any(t.data_ptr() % 16 for t in (bank, x, ids, out)):
            raise RuntimeError("unaligned fixture")
        tape = torch.empty((2, TURNS, 2, width, 6, N), dtype=torch.int16, device=device)
        for repeat in range(2):
            for turn in range(TURNS):
                if turn < 22:
                    key = (turn + column) % 22
                else:
                    key = (22 + (turn-22)*N + column).clamp_max(len(rows)-1)
                matrix = source.index_select(0, key).view(-1, 16, K)
                for slot, expert in enumerate(ROUTE):
                    bank[expert].copy_(matrix.roll(slot + repeat, 1).view(N, K))
                for r, route in enumerate(ROUTES[:width]):
                    for s, expert in enumerate(route):
                        y = torch.nn.functional.linear(x[r, s:s+1], bank[expert])
                        tape[repeat, turn, 0, r, s].copy_(y[0].view(torch.int16))
                out.view(torch.int16).fill_(0x7fc1)
                launch(bank, x, ids, out)
                tape[repeat, turn, 1].copy_(out.view(torch.int16))
        packed.extend(tape.cpu().flatten().tolist())
    if sys.byteorder != "little":
        packed.byteswap()
    return packed.tobytes()


def run(device, launch):
    """Use only the caller's stream. Runtime failures propagate."""
    import torch
    rows, digest = _fixtures()
    with torch.inference_mode():
        raw = _capture(device, launch, rows)
    result = _record(raw, rows, digest)
    if len(json.dumps(result)) >= 2**20:
        raise RuntimeError("probe evidence exceeds 1 MiB")
    return result
