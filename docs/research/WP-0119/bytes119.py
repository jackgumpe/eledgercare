"""Offline byte evidence for one saved WP-0118 abstention. No selector edits."""
from base64 import b64decode
from hashlib import sha256
import json
from math import inf, isfinite
from pathlib import Path
import runpy
from struct import pack, pack_into, unpack
from zlib import decompress


def classify(data, closed):
    """Classify exact token bytes at a verified complete UTF-8 boundary only."""
    if closed is not True or type(data) is not bytes or not data:
        return "unknown"
    pending = 0
    lo, hi = 0x80, 0xBF
    for b in data:
        if pending:
            if not lo <= b <= hi:
                return "impossible"
            pending -= 1
            lo, hi = 0x80, 0xBF
        elif b <= 0x7F:
            continue
        elif 0xC2 <= b <= 0xDF:
            pending = 1
        elif 0xE0 <= b <= 0xEF:
            pending = 2
            if b == 0xE0:
                lo = 0xA0
            elif b == 0xED:
                hi = 0x9F
        elif 0xF0 <= b <= 0xF4:
            pending = 3
            if b == 0xF0:
                lo = 0x90
            elif b == 0xF4:
                hi = 0x8F
        else:
            return "impossible"
    return "unknown" if pending else "complete"


DOCS = Path(__file__).resolve().parents[2]
OLD = DOCS / "research/WP-0118"
COORD = DOCS / "coordination/WP-0118"


def verify(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"changed evidence {path}")
    return data


def checked(path, expected):
    return json.loads(verify(path, expected))


def frontier():
    record = checked(OLD / "evidence/scores-8.json",
                     "139c381ea5515270c4b2c5c282c88e077f883502676de8a68fb3f90b13a91848")
    output = checked(OLD / "evidence/output-8.json",
                     "8c54c51f59cfcd9685fa0de95ecf0f4f7481826b475b862b0109734e069100af")
    event, = record["events"]
    n = event["position"]
    h = output["token_ids"][:n]
    assert record["arm"] == "B" and n == 196
    assert sha256(pack(f"<{n}I", *h)).hexdigest() == event["prefix"]
    raw = decompress(b64decode(event["raw"]["zlib_b64"], validate=True))
    assert sha256(raw).hexdigest() == event["raw"]["sha256"]
    values = unpack("<129280f", raw)
    assert all(map(isfinite, values))
    matches = [i for i in range(max(n - 1024, 0) + 34, n) if h[i-34:i] == h[-34:]]
    assert matches == event["earlier"] == [70]
    assert h[70] == 223 and [i for i, t in enumerate(h) if t == 128827] == [0, 126]
    assert max(range(len(values)), key=values.__getitem__) == 223
    buf = bytearray(raw)
    pack_into("<f", buf, 4 * 223, -inf)
    assert sha256(buf).hexdigest() == event["repeat"]
    pack_into("<f", buf, 4 * 1, -inf)  # EOS denied on page two
    assert sha256(buf).hexdigest() == event["page"] == event["issued"]
    masked = unpack("<129280f", buf)
    ranked = sorted((k for k, s in enumerate(masked) if isfinite(s)),
                    key=lambda k: (-masked[k], k))
    first = ranked[:10]
    assert first == [343, 16, 14, 285, 260, 710, 288, 565, 227, 201]
    decision = event["decision"]
    assert decision["reason"] == "unknown_candidate" and not event["cut"]
    assert decision["choice"] == decision["native"] == output["token_ids"][n] == first[0]
    assert event["parts"]["227"] is None and "201" not in event["parts"]
    return h, event, first, values


def receipt(h, event):
    x = checked(COORD / "byte-parts.json",
                "9f639c7700a8c9e92a8a1da69f041b967343c62c768409e9e218f75a1f490ad8")
    assert x["pin"] == "c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589"
    assert x["decoder"] == "ByteLevel" and x["enc"] == [129, 227]
    assert x["before"] == "".join(event["parts"][str(k)] for k in h[-5:]) == "<BLOCK>text[55,"
    assert h[-1] == 14 and x["parts"]["14"] == ","
    direct = set(range(33, 127)) | set(range(161, 173)) | set(range(174, 256))
    inverse = {chr(b): b for b in direct}
    inverse.update({chr(256 + i): b for i, b in enumerate(sorted(set(range(256)) - direct))})
    pair = bytes(inverse[s] for s in x["raw"])
    assert pair == x["pair"].encode("utf-8") == b"\xc2\x82"
    assert x["parts"]["129"] == x["parts"]["227"] == "\ufffd"
    assert x["appended"][:2] == ["\ufffd", "\ufffd1"]
    assert classify(pair[:1], True) == "unknown"
    assert classify(pair[1:], True) == "impossible"
    return x


def witness(h, event, first, x):
    selector = OLD / "policy118.py"
    grammar = DOCS / "research/WP-0015/astra/formats.py"
    verify(selector, "412c31449219b6bc99639886186ac5ac19ebaf28d9bf12efc4f19d509e03fca9")
    verify(grammar, "b832a7ee452f807a01a4acaa4d63fed927241f73b75fc1a47c7ae830ce28c0a6")
    policy = runpy.run_path(str(selector))
    block = runpy.run_path(str(grammar))["BLOCK"]

    def piece(k):
        return x["parts"].get(str(k))

    for k in first[:8]:
        assert piece(k) == event["parts"][str(k)]
        assert not piece(k).lstrip()[0].isdecimal()
        assert policy["_completion"](55, piece(k)) is None
    assert piece(201) == "\n" == x["appended"][2]
    tail = policy["_completion"](55, piece(201))
    ids = policy["_spell"](tail, piece)
    assert ids == [19, 14, 8834, 14, 8834, 63, 128829]
    extension = [201] + ids
    assert "".join(map(piece, extension)) == x["appended"][3] == "\n" + tail
    assert block.fullmatch(x["before"] + x["appended"][3]).groups() == (
        "text", "55", "1", "999", "999")
    page_left = 20000 - h[::-1].index(128827)
    total_left = min(24000, 131072 - 827) - len(h)
    reserve = 2 + 14 * (3 - h.count(128827))
    assert event["decision"]["budget"] == dict(page_left=page_left, total_left=total_left,
                                               reserve=reserve)
    assert len(extension) + 1 <= page_left and len(extension) + reserve <= total_left
    for i, k in enumerate(extension):
        assert k not in policy["_bans"](h + extension[:i])
    return extension, page_left, total_left, reserve


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    h, event, first, values = frontier()
    x = receipt(h, event)
    for rank, k in enumerate(first, 1):
        print(rank, k, values[k], ascii(x["parts"][str(k)]))
    print("Observed B kept 343. Only at this closed comma, 227 is impossible.")
    print("Conditional spelling, page left, total left, reserve", witness(h, event, first, x))


if __name__ == "__main__":
    main()
