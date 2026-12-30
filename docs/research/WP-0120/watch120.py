"""Offline B watch. Archived alerts stop before any counterfactual selection."""
from hashlib import sha256
from itertools import islice
import json
from pathlib import Path
import re
from runpy import run_path
from struct import pack

ROOT = Path(__file__).resolve().parents[1]
B = run_path(str(ROOT / "WP-0118/policy118.py"))
classify = run_path(str(ROOT / "WP-0119/bytes119.py"))["classify"]
box = run_path(str(ROOT / "WP-0015/astra/formats.py"))["BLOCK"]
PAGE, EOS, BLOCK, FORK = (B[k] for k in ("PAGE", "EOS", "BLOCK", "FORK"))
CONTROL = {0, EOS, PAGE, BLOCK, FORK}


def watch(decision, added, calls, horizon=1):
    """Trusted B event and successive (native ID, stable append, same live header).
    Return a zero-based call offset and field prefix only on a proven restart.
    """
    if decision["reason"] != "legal_survivor" or not added or not added.isspace():
        return None
    field = added
    for offset, (token, append, live) in enumerate(islice(calls, horizon)):
        if not live or not append:
            break
        if token == BLOCK and append == "<BLOCK>":
            return offset, field
        if token in CONTROL:
            break
        field += append
        if not re.fullmatch(r"\s*\d*", field):
            break  # delimiter, fused crossing or unsupported input
        try:
            if int(field.strip() or "0") > 998:
                break
        except ValueError:
            break
    return None


# Constructed survivor tests only. Inputs are already in guarded rank order.
# Ordinary byte strings and tail pieces here are stipulated compositional.
TAIL = {19: "1", 14: ",", 8834: "999", 63: "]", FORK: "<FORK>", 27: "9"}


def scan(left, field, below_restart, page_left, total_left, reserve):
    for token, raw in below_restart:
        if token in CONTROL:
            return "control"
        status = classify(raw, True)
        if status == "unknown":
            return "unknown"
        if status == "impossible":
            continue
        append = raw.decode()
        tail = B["_completion"](left, field + append)
        if tail is B["UNKNOWN"]:
            return "unknown"
        if tail is None:
            continue
        witness = B["_spell"](tail, TAIL.get)
        if witness is None:
            return "uncertified"
        cost = 1 + len(witness)
        if cost + 1 > page_left or cost + reserve > total_left:
            return "budget"
        header = f"<BLOCK>text[{left}," + field + append + "".join(map(TAIL.get, witness))
        assert box.fullmatch(header)
        if not append.isspace():
            return token
    return "exhausted"


def archive(packet, slot, j, expected, following):
    path = ROOT / f"WP-{packet:04}/evidence"
    trace = json.loads((path / f"scores-{slot}.json").read_bytes())
    out = json.loads((path / f"output-{slot}.json").read_bytes())
    ids = out["token_ids"]
    assert trace["arm"] == "B" and out["stop"] == "stop"
    events = {e["position"]: e for e in trace["events"]}
    for n in (j, j + 1):
        event = events[n]
        d = event["decision"]
        assert sha256(pack(f"<{n}I", *ids[:n])).hexdigest() == event["prefix"]
        prior = [i for i in range(max(0, n-1024)+34, n) if ids[i-34:i] == ids[n-34:n]]
        assert prior == event["earlier"]
        assert sorted({ids[i] for i in prior}) == d["blocked"] == ([223] if n == j else [])
        assert d["choice"] == ids[n] and ids[n] not in d["blocked"]
    e = events[j]
    parts = e["parts"]
    assert e["decision"]["free"] == 223 and parts["223"] == " "
    assert events[j+1]["follow"] and d["choice"] == d["free"] == d["native"] == following
    assert ids[j] == expected and d["reason"] == "winner_unchanged"
    start = max(i for i in range(j) if ids[i] == BLOCK)
    opening = "".join(parts[str(k)] for k in ids[start:j])
    assert opening in ("<BLOCK>text[55,", "<BLOCK>text[56,")
    space = parts[str(ids[j])]
    assert space == ("  " if expected == 262 else "\n")
    # Cross-check the literal continuation by block ordinal in the frozen output.
    body = "<BLOCK>" + out["raw"].split("<BLOCK>", ids[:j].count(BLOCK))[-1]
    piece = "<BLOCK>" if following == BLOCK else "883"
    assert body.startswith(opening + space + piece)
    assert bool(box.match(body)) == (following != BLOCK)
    calls = [(following, piece, True)]
    alert = watch(e["decision"], space, calls)
    assert watch(e["decision"], space, calls, 4) == alert
    assert alert == ((0, space) if following == BLOCK else None)
    print(packet, out["case"], j, repr(space), j+1, piece, "alert" if alert else "keep")


def controls():
    b = {"reason": "legal_survivor"}
    restart = BLOCK, "<BLOCK>", True
    blank = 201, "\n", True
    digit = 19, "1", True
    comma = 14, ",", True

    def test(*calls, cap=4):
        return watch(b, "\n", calls, cap)

    assert not watch({"reason": "winner_unchanged"}, "\n", [restart])
    assert not watch(b, " 1", [restart])
    calls = iter([blank, restart])
    assert not watch(b, "\n", calls) and next(calls) == restart
    assert test(blank, restart) == (1, "\n\n")
    assert test(digit, restart) == (1, "\n1")
    assert not test(digit, comma, restart)
    assert not test(*([blank]*4), restart)
    assert not test((BLOCK, "<BLOCK>", False))
    assert not test((BLOCK, None, True))
    assert not test((19, "1,999,999]<FORK>payload", True), restart)
    for token in CONTROL - {BLOCK}:
        assert not test((token, " ", True), restart)

    def choose(*rows, field="\n", page=9, total=24):
        return scan(55, field, rows, page, total, 16)

    good = (19, b"1")
    assert choose((2, b"1,,"), (3, b"999"), (4, b"\x82"), (201, b"\n"), good) == 19
    assert choose((14, b","), field="\n1") == 14
    assert choose((2, " ٠".encode())) == 2
    for token in CONTROL:
        assert choose((token, None), good) == "control"
    for uncertain in (None, b"\xd9", b"1,999,999]<FORK>x"):
        assert choose((3, uncertain), good) == "unknown"
    assert choose((201, b"\n"), good, page=8) == "budget"
    assert choose(good, page=8, total=23) == 19
    assert choose(good, page=7) == choose(good, total=22) == "budget"
    assert choose((201, b"\n")) == "exhausted"
    # After the only BLOCK veto, even a legal PAGE below a dead end bars progress.
    assert choose((14, b","), (PAGE, None), good) == "control"
    tops = {v for v in range(999) if str(v).startswith("1")}
    assert 172 in tops and tops.isdisjoint(range(314, 327))
    print("PAGE barrier and moved top exclusion passed")
    print("scope, expiry, byte, control, whole append and budget checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    archive(118, 2, 864, 262, 32718)
    archive(119, 3, 196, 201, BLOCK)
    archive(119, 5, 196, 201, BLOCK)
    controls()
