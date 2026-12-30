"""Offline views of recorded B outputs. Never feed a view back to a decoder."""
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0119"
sys.path.insert(0, str(OLD))
import grade119 as grade
import grade118

BLOCK, FORK, PAGE = 128828, 128829, 128827


def read(path):
    return json.loads(path.read_bytes())


def repeated(ids):
    """All repeat violations as (earlier end, later end, emitted ID), latest witness per end."""
    last, hits = {}, []
    for j in range(34, len(ids)):
        gram = tuple(ids[j-34:j+1])
        i = last.get(gram)
        if i is not None and j-i <= 990:
            hits.append((i, j, ids[j]))
        last[gram] = j
    return hits


def spell(ids, pieces):
    return "".join(pieces[str(k)] for k in ids)


def deletion(ids, trace):
    """Find one eligible half-open deletion interval. No reference text or labels."""
    if trace["arm"] != "B":
        return None
    events = trace["events"]
    edits = [e for e in events if e["decision"]["choice"] != e["decision"]["native"]]
    if len(edits) != 1:
        return None
    e, = edits
    j, d = e["position"], e["decision"]
    if d["reason"] != "legal_survivor" or d["choice"] != 201 or d["free"] != 223 or 223 not in d["blocked"]:
        return None
    after = [f for f in events if f["position"] == j+1 and f["follow"]]
    if len(after) != 1:
        return None
    a = after[0]["decision"]
    if a["blocked"] or not (a["free"] == a["native"] == a["choice"] == BLOCK):
        return None
    if ids[j:j+2] != [201, BLOCK] or BLOCK not in ids[:j]:
        return None
    for event in (e, after[0]):
        n = event["position"]
        if sha256(pack(f"<{n}I", *ids[:n])).hexdigest() != event["prefix"]:
            return None
    parts = trace.get("spelling", {})
    if any(not parts.get(str(k)) or "\ufffd" in parts[str(k)] for k in ids):
        return None
    start = j - 1 - ids[:j][::-1].index(BLOCK)
    opening = ids[start:j]
    match = re.fullmatch(r"<BLOCK>text\[([0-9]{1,3}),", spell(opening, parts))
    end = j+1+len(opening)
    if (not match or int(match[1]) >= 999 or parts[str(BLOCK)] != "<BLOCK>"
            or parts["201"] != "\n" or ids[j+1:end] != opening):
        return None
    return j+1, end


def projected(out, trace):
    """Return a separate candidate only on a failed strict parse with a checked restart."""
    ids = out["token_ids"]
    cut = deletion(ids, trace)
    if cut is None or out["stop"] != "stop" or repeated(ids) or grade.prev.token_loop(ids) is not None:
        return None
    parts = trace["spelling"]
    if spell(ids, parts) != out["raw"]:
        return None
    lo, hi = cut
    kept = ids[:lo] + ids[hi:]
    if repeated(kept) or grade.prev.token_loop(kept) is not None:
        return None
    assert kept[:lo] + ids[lo:hi] + kept[lo:] == ids
    page = ids[:lo].count(PAGE) - 1
    raw = [p["raw"] for p in out["parsed"]]
    assert "".join(raw) == out["raw"] and len(raw) == 3 and 0 <= page < 3
    try:
        grade.prev.reader.visible_page(raw[page], [792, 1224])
    except RuntimeError as exc:
        if str(exc) != "malformed token":
            return None
    else:
        return None
    text = spell(kept, parts)
    pieces = text.split("<PAGE>")
    if pieces[0] or len(pieces) != 4:
        return None
    pages = ["<PAGE>" + chunk for chunk in pieces[1:]]
    for i, view in enumerate(pages):
        if i != page and view != raw[i]:
            return None
        try:
            grade.prev.reader.visible_page(view, [792, 1224])
        except (RuntimeError, ValueError):
            return None
    return pages


def history(packet, slot):
    folder = HERE.parent / f"WP-0{packet}/evidence"
    out, trace = (read(folder / f"{name}-{slot}.json") for name in ("output", "scores"))
    assert trace["arm"] == "B" and out["stop"] == "stop"
    assert len(out["token_ids"]) == out["count"]
    assert sha256(out["raw"].encode()).hexdigest() == out["raw_sha256"]
    return out, trace


def prior():
    out, trace = history(118, 2)
    assert out["token_ids"][864:866] == [262, 32718]  # two spaces, then 883
    assert projected(out, trace) is None
    scored = [grade118.one("w62", grade.prev.TRUTH[p["source_page"]-1], p["raw"])
              for p in out["parsed"]]
    assert all(p["passed"] for p in scored) and sum(len(p["ids"]["observed"]) for p in scored) == 66
    print("WP-0118 B unchanged, 3 raw page passes, 66 order occurrences")


def compare(slot):
    out, trace = history(119, slot)
    case, ids = out["case"], out["token_ids"]
    truth = read(OLD / "truth.json")
    refs = [truth[p["source_page"]-1] for p in out["parsed"]]
    raw = [p["raw"] for p in out["parsed"]]
    assert deletion(ids, trace) == (197, 202)
    assert ids[191:196] == ids[197:202] == [BLOCK, 2067, 61, 2315, 14]
    assert ids[196] == 201 and ids[202] == 223
    assert not repeated(ids)
    print(case, "raw IDs", len(ids), "raw repeat hits", repeated(ids))
    for name, lo, hi in (("second", 197, 202), ("first", 191, 196), ("first+LF", 191, 197)):
        test = ids[:lo] + ids[hi:]
        hits = repeated(test)
        print(case, "omit", name, "IDs", len(test), "repeat hits", hits)
        if name == "first+LF":
            values = [223, 10925, 14, 223] if case == "aligned" else [223]
            assert hits == [(70+k, 196+k, token) for k, token in enumerate(values)]
        else:
            assert not hits
    view = projected(out, trace)
    assert view is not None and view[0] == raw[0] and view[2] == raw[2]
    assert projected(out, dict(trace, arm="S")) is None
    assert projected(out, dict(trace, spelling={})) is None
    assert deletion(ids[:200]+[3661]+ids[201:], trace) is None
    for label, pages in (("raw", raw), ("view", view)):
        results = [grade.one(case, ref, text) for ref, text in zip(refs, pages, strict=True)]
        middle = results[1]
        codes = [r["ids"]["observed"] for r in results]
        print(case, label, "orders", codes, "Maple error", middle["failure"],
              "row 703", middle["geometry"]["rows"][2]["observed"])
        assert codes[0] == ["701", "702"] and codes[2] == ["704", "705"]
        assert results[0]["passed"] and results[2]["passed"]
        if label == "raw":
            assert middle["failure"] == "malformed token" and codes[1] == []
        else:
            assert middle["passed"] and codes[1] == ["701", "703"]
            assert middle["geometry"]["following_band"] == case
            expected = ([43.604, 210.739, 480.432, 252.396] if case == "aligned" else
                        [43.604, 389.622, 479.64, 432.505])
            assert middle["geometry"]["rows"][2]["observed"] == expected
            assert grade.prev.duplicate_pairs(results)["701"]["retained_pages"] == [
                refs[0]["page"], refs[1]["page"]]
    if case == "moved":
        attacks(view[1], refs[1])


def attacks(page, ref):
    # Constructed completions only. No score vector for another continuation.
    head = "<BLOCK>text[55,\n"
    assert head + " 318, 605, 353]<FORK>Order 703" in page
    stale = page.replace(head + " 318, 605, 353]", head + " 172, 605, 206]")
    wrong = grade.one("moved", ref, stale)
    assert wrong["ok"] and not wrong["passed"] and wrong["geometry"]["following_band"] == "aligned"
    immediate = grade.one("moved", ref, stale.replace(head + " 172", "<BLOCK>text[55,172"))
    assert immediate["ok"] and not immediate["passed"]
    payload = " ".join(line[0] for line in ref["lines"][1:3])
    target = " ".join(line[0] for line in ref["lines"][3:5])
    copied = grade.one("moved", ref, page.replace(target, payload))
    assert not copied["failure"] and copied["raw_repeats"] and copied["ids"]["observed"] == ["701", "701"]
    assert copied["ids"]["missing"] == ["703"] and not copied["passed"]
    restarted = page.replace(head, head + "3<BLOCK>text[55,")
    assert grade.one("moved", ref, restarted)["failure"] == "malformed token"
    print("constructed stale top passes text only, payload copy loses 703, restart after digit rejected")


def seams():
    # Construct a match spanning the deletion, and another entirely away from it.
    opening = [BLOCK, 2067, 61, 2315, 14]
    key = list(range(100, 128)) + opening
    prefix = [301] + key + [223, 302] + key + [201, 223, 301] + key + [201]
    assert not repeated(prefix + opening + [223]) and repeated(prefix + [223])
    old = list(range(35))
    gap = list(range(1000, 1960))
    assert not repeated(old + gap + old)
    assert repeated(old + gap[5:] + old) == [(34, 1024, 34)]
    print("both local and distant 35-ID violations caught")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    prior()
    compare(3)
    compare(5)
    seams()
