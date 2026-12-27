"""WP-0097. Count causal two-ID continuations. No model or timing."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

SAVED = Path(__file__).resolve().parents[2] / "WP-0092/evidence"
DOCUMENT = "3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396"
EOS, HISTORY = 1, 1024


def check(test, why):
    if not test:
        raise ValueError(why)


def windows():
    joined = (SAVED / "document-1.json").read_bytes()
    check(sha256(joined).hexdigest() == DOCUMENT, "document drift")
    manifest = json.loads(joined)
    check(len(manifest["outputs"]) == 16, "window count")
    pages, result = [], {}
    for i, digest in enumerate(manifest["outputs"], 1):
        slot, name = i + 16, f"w{i:02d}"
        data = (SAVED / f"output-{slot}.json").read_bytes()
        check(sha256(data).hexdigest() == digest, f"{name} output drift")
        out = json.loads(data)
        trace = json.loads((SAVED / f"trace-{slot}.json").read_bytes())
        ids, kw, w = out["token_ids"], out["kwargs"], out["witness"]
        n = len(ids)
        check(out["case"] == name and out["native_match"] and out["count"] == n
              and out["stop"] == "stop" and w["eos"] == EOS and EOS not in ids
              and w["ngram"] == w["page"] == w["forwards"] == n + 1, name)
        check(kw["temperature"] == 0 and kw["page_count_guard"]
              and n + 2 <= kw["max_new_tokens"]
              and len(w["prompt_ids"]) + n + 2 < kw["max_length"], f"{name} limits")
        choices = tuple(ids) + (EOS,)
        check(trace["case"] == name and trace["slot"] == slot and trace["mode"] == "P"
              and trace["reset"] and trace["restored"]
              and [(k, v) for _, v, k in trace["choices"]] == list(enumerate(choices)),
              f"{name} trace")
        pages.extend(out["parsed"])
        result[name] = choices
    check(pages == manifest["pages"] and sum(map(len, result.values())) == 6121, "join")
    return result


def suffix(past):
    """Longest key, then latest occurrence with both followers in the prefix."""
    for size in range(min(8, len(past) - 2), 1, -1):
        key = past[-size:]
        for end in range(len(past) - 2, size - 1, -1):
            if past[end-size:end] == key:
                return past[end:end+2]
    return ()


def repeat(past):
    return past[-1:] * 2


def predictions(stream, propose):
    """Ask before reading even one more choice. Drop all history at reset."""
    past = ()
    while True:
        draft = propose(past)
        target = next(stream)
        yield draft, target
        if target == EOS:
            return
        past = (past + (target,))[-HISTORY:]


def score(choices, propose):
    rows = list(predictions(iter(choices), propose))
    check(len(rows) == len(choices) and rows[0][0] == () and rows[-1][1] == EOS, "boundary")
    counts = Counter(N=len(rows), D=len(rows)-1)
    start = 1  # prefill chose row zero
    for t, (draft, target) in enumerate(rows[1:], 1):
        # Neither rule drafts EOS. A hit always has a next choice.
        check(not draft or (len(draft) == 2 and EOS not in draft), "draft")
        hit = bool(draft) and draft[0] == target
        pair = hit and draft[1] == rows[t+1][1]
        counts["A"] += bool(draft)
        counts["M"] += hit
        counts["P"] += pair
        if t == start:
            counts["R"] += 1
            counts["B"] += bool(draft)
            counts["H"] += hit
            counts["F"] += pair
            counts["Z"] += hit and rows[t+1][1] == EOS
            start += 1 + hit
    counts["S"] = counts["R"] - counts["B"]
    counts["X"] = counts["B"] - counts["H"]
    check(start == len(rows) and counts["R"] + counts["H"] == counts["D"], "partition")
    return counts


def tests():
    # The latest occurrence can lose to a longer one.
    check(suffix((2,3,4,5,6,3,4,7,8,2,3,4)) == (5,6), "longest")
    check(suffix((2,3,4,5,2,3,6,7,2,3)) == (6,7), "latest")
    check(suffix((2,3,2)) == () and suffix((2,3,2,3)) == (2,3), "overlap")
    key = tuple(range(2, 11))
    check(suffix(key + (11,12) + key[1:] + (13,14) + key) == (13,14), "key cap")
    prefix = (2,3,4,5,2,3)
    for tail in [(4,5,EOS), (4,7,EOS), (9,EOS), (4,EOS), (EOS,)]:
        check(list(predictions(iter(prefix + tail), suffix))[6][0] == (4,5), "future")
    edge = (2,3,4,5) + (9,) * (HISTORY - 6) + (2,3)
    for seq, want in [(edge, (4,5)), (edge[:-2] + (9,2,3), ())]:
        check(list(predictions(iter(seq + (EOS,)), suffix))[-1][0] == want, "horizon")
    for seq, want in [((EOS,), (0,0,0,0,0)), ((2,3,EOS), (2,0,0,0,0)),
                      (prefix + (4,5,EOS), (7,2,1,1,0)),
                      (prefix + (4,EOS), (6,1,1,0,1)),
                      (prefix + (9,EOS), (7,1,0,0,0))]:
        c = score(seq, suffix)
        check(tuple(c[k] for k in "RBHFZ") == want, "worked cases")
    c = score(prefix + (4,7,EOS), suffix)
    check((c["H"], c["F"], c["Z"]) == (1,0,0), "correction")
    c = score((9,9,9,EOS), repeat)
    check((c["M"], c["H"], c["X"]) == (2,1,1), "overlapping hits")


def main():
    tests()
    data = windows()
    print("PASS controls, pinned outputs, trace decisions and page join")
    print("Offline only. N decisions include prefill and EOS. D serial decode decisions.")
    print("At all D starts count A attempts, M first hits, P pair hits.")
    print("In disjoint rounds count R total, S serial, B attempts, X misses, H first hits, F pair hits, Z second EOS.")
    keys = "NDAMPRSBXHFZ"
    print(f"{'rule':7} {'window':6}", *(f"{key:>4}" for key in keys), " D/R   H/B")
    totals = {}
    for rule in (suffix, repeat):
        rows = {name: score(ids, rule) for name, ids in data.items()}
        rest = sum((c for name, c in rows.items() if name != "w02"), Counter())
        totals[rule] = {"ex_w02": rest, "all": rest + rows["w02"]}
        for name, c in [*rows.items(), *totals[rule].items()]:
            rate = f"{c['H']/c['B']:.3f}" if c["B"] else "  n/a"
            print(f"{rule.__name__:7} {name:6}", *(f"{c[k]:4}" for k in keys),
                  f"{c['D']/c['R']:.3f}", rate)

    advance = all(c["R"] < min(c["D"], totals[repeat][name]["R"])
                  for name, c in totals[suffix].items())
    print("Suffix qualifies for a verifier correctness test only." if advance else
          "Hold suffix. It failed to beat both controls on both populations.")


if __name__ == "__main__":
    main()
