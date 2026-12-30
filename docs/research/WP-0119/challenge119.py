"""Adversarial byte boundaries and repeat controls. No model, tokenizer or renderer."""
import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0118"
PLAN = OLD.parents[1] / "coordination/WP-0118"
sys.path.insert(0, str(OLD))
import grade118
import policy118


def archived(path):
    name = str(path.relative_to(HERE.parents[2]))
    digest, = (line.split()[0] for line in (PLAN / "SHA256SUMS").read_text().splitlines()
               if line.split()[1] == name)
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def byte_tests(classify, receipt):
    counts = Counter()

    def check(data, expected, closed=True):
        result = classify(data, closed)
        assert type(result) is str and result == expected, (data, closed, result, expected)
        counts[expected] += 1

    # Generate the positive language and its proper prefixes from scalar values.
    # Keep only short words and unfinished prefixes. No decoding oracle on errors.
    complete = {bytes(pair) for pair in product(range(128), repeat=2)}
    partial = {}
    for cp in range(0x110000):
        if 0xd800 <= cp <= 0xdfff:
            continue
        word = chr(cp).encode("utf-8")
        check(word, "complete")
        if len(word) <= 2:
            complete.add(word)
        for cut in range(1, len(word)):
            partial.setdefault(word[:cut], word[cut:])
    assert complete.isdisjoint(partial)
    assert counts["complete"] == 0x110000 - 0x800
    # A two-byte unfinished word may also be ASCII followed by a new lead.
    leads = [p for p in partial if len(p) == 1]
    unfinished = set(partial) | {bytes([n]) + lead for n in range(128) for lead in leads}
    for width in (1, 2):
        for octets in product(range(256), repeat=width):
            data = bytes(octets)
            label = "complete" if data in complete else "unknown" if data in unfinished else "impossible"
            check(data, label)
            check(data, "unknown", False)
            check(b" 7\xc2\xa0" + data, label)
    # Internal partial characters cannot borrow a continuation past a later ASCII byte.
    for prefix, suffix in partial.items():
        check(prefix, "unknown")
        check(prefix + suffix, "complete")
        check(prefix + b"1", "impossible")
    for hexdump in ("c0 80", "e0 9f", "ed a0", "ed bf bf", "f0 8f", "f4 90",
                    "f5 80 80 80", "ef bf bd 82", "31 e2 80 20", "f0 90 80 c2"):
        check(bytes.fromhex(hexdump), "impossible")
    for bad in (None, b"", "2", 130, bytearray(b"2"), memoryview(b"2")):
        check(bad, "unknown")
    for flag in (None, 0, 1, "closed"):
        check(b"\x82", "unknown", flag)
        check(b"2", "unknown", flag)

    assert receipt["decoder"] == "ByteLevel" and receipt["before"].endswith("[55,")
    assert receipt["enc"] == [129, 227] and receipt["pair"].encode() == b"\xc2\x82"
    assert receipt["parts"]["129"] == receipt["parts"]["227"] == "\ufffd"
    check(b"\xc2", "unknown")
    check(b"\x82", "impossible")
    check(b"\x82", "unknown", False)
    check("\ufffd".encode(), "complete")
    check(b",\x82", "impossible")

    # The very same final byte can complete whitespace or a legal decimal field.
    space, digit = b"\xe2\x80\x82", b"\xe1\xaa\x82"
    for whole in (space, digit, b"\xc2\x82"):
        check(whole[:-1], "unknown")
        check(whole, "complete")
    assert space.decode().isspace() and int(digit.decode()) == 2
    for data, valid in ((space + digit, True), (b"\xc2\x82", False), ("\ufffd".encode(), False)):
        raw = "<PAGE><BLOCK>text[55," + data.decode() + ",605,313]<FORK>Order"
        try:
            span, = grade118.prev.reader.visible_page(raw, [792, 1224])["spans"]
        except RuntimeError:
            assert not valid
        else:
            assert valid and span["bbox"][1] == round(2 * 1224 / 999, 3)
    print("byte calls", counts.total(), dict(counts), "proper scalar prefixes", len(partial))


def ranking(*order):
    values = [-1000.0] * policy118.VOCAB
    for position, token in enumerate(order):
        values[token] = float(len(order) - position)
    return values


def repeats(receipt):
    out = archived(OLD / "evidence/output-7.json")
    trace = archived(OLD / "evidence/scores-7.json")
    truth = archived(OLD / "truth.json")
    parts = {int(k): v for k, v in (receipt["parts"] | trace["events"][0]["parts"]).items()}
    ids, h = out["token_ids"], out["token_ids"][:196]
    space, invalid, newline, aligned, moved = 223, 343, 201, 9049, 18369
    assert h[36:70] == h[-34:] and h[70:72] == [space, aligned]
    assert h[126] == policy118.PAGE and h[194:196] == [2315, 14]
    assert [parts[k] for k in (space, invalid, newline, aligned, moved)] == [" ", " (", "\n", "131", "278"]

    # Constructed rankings on an archived prefix. No attempt to replay B with altered byte rules.
    trigger = ranking(space, invalid, newline)
    next_scores = ranking(aligned, moved)
    seen = set()
    for arm, choice in zip("SAB", (invalid, space, newline), strict=True):
        used = seen if arm == "A" else set()
        event = policy118.decide(arm, h, trigger, parts.get, used)
        assert (event["free"], event["native"], event["blocked"]) == (space, invalid, [space])
        assert event["choice"] == choice
        if arm != "S":
            step = policy118.decide(arm, h + [choice], next_scores, parts.get, used)
            assert step["free"] == aligned
            assert step["blocked"] == ([aligned] if arm == "A" else [])
            assert step["choice"] == (moved if arm == "A" else aligned)
    assert seen == {tuple(h[-34:])}
    near = h[:-2] + [3661, 14]  # change only the left edge 55 -> 56
    assert parts[3661] == "56"
    for arm in "SAB":
        event = policy118.decide(arm, near, trigger, parts.get, set())
        assert not event["blocked"] and event["choice"] == event["native"] == space

    cedar, maple, pine = [p["raw"] for p in out["parsed"]]
    old = "[55, 278, 605, 313]<FORK>Order 703"
    assert maple.count(old) == 1
    alternative = maple.replace(old, "[55,\n131, 605, 165]<FORK>Order 703")
    assert grade118.prev.token_loop(ids) is None
    for index, case in ((0, "aligned"), (3, "moved")):
        for arm, middle in (("A", maple), ("B", alternative)):
            pages = [grade118.one(case, truth[index+i], raw)
                     for i, raw in enumerate((cedar, middle, pine))]
            pairs = grade118.prev.duplicate_pairs(pages)
            assert pairs["701"]["retained_pages"] == [index+1, index+2]
            assert all(page["ok"] and not page["raw_repeats"] for page in pages)
            assert pages[0]["passed"] and pages[2]["passed"]
            assert pages[1]["geometry"]["following_band"] == ("moved" if arm == "A" else "aligned")
            assert pages[1]["passed"] == ((case == "moved") == (arm == "A"))
            print("constructed", case, arm, "Maple passed", pages[1]["passed"], "701 twice")

    # The same prefix also precedes an illicit copy on Maple. Test text and ID alarms separately.
    block = ids[149:191]
    assert len(block) == 42 and block[0] == policy118.BLOCK and block[14] == policy118.FORK
    start = maple.index("<BLOCK>text[55, 91,")
    stop = maple.index("<BLOCK>text[55, 278,")
    for n in (2, 3):
        copied = ids[:149] + block * n + ids[191:]
        assert copied[:196] == h
        loop = grade118.prev.token_loop(copied)
        assert (loop is None) if n == 2 else (loop is not None and loop["period"] == 42)
        raw = maple[:start] + maple[start:stop] * n + maple[stop:]
        page = grade118.one("moved", truth[4], raw)
        assert not page["passed"] and page["ids"]["extra"] == ["701"] * (n-1)
        assert len(page["raw_repeats"]) == 2 and set(page["raw_repeats"].values()) == {n}
        event = policy118.decide("A", copied[:238], trigger, parts.get, seen.copy())
        assert event["reason"] == "used_suffix" and event["choice"] == invalid
        print("constructed 701 copies on Maple", n, "rejected, ID loop", loop)


def main():
    if not __debug__:
        raise RuntimeError("assertions required")
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", type=Path, default=HERE / "bytes119.py")
    path = parser.parse_args().policy.resolve(strict=True)
    print("bytes119.py sha256", sha256(path.read_bytes()).hexdigest(), flush=True)
    spec = importlib.util.spec_from_file_location("bytes119", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    receipt = archived(PLAN / "byte-parts.json")
    byte_tests(module.classify, receipt)
    repeats(receipt)


if __name__ == "__main__":
    main()
