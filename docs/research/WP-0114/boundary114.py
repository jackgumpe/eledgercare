"""Count matching suffixes in archived Stock emissions. Python standard library only."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "docs/research/WP-0113"
TRACE = ROOT / "docs/coordination/WP-0113/mechanism.json"
SOURCE = ROOT / "research/astra/sources/hf-modeling_unlimitedocr.py.txt"
K = 34
WINDOW = 1024
PINS = {
    SOURCE: "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f",
    OLD / "fragments.json": "83bee13c7f478e5475281263d5e6a86ea9d5560a700bc9721ce28809d50a81cc",
    OLD / "truth.json": "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae",
    TRACE: "7c63a3dbc47f334fb29d85e638e91117aae77fb4749bc1ba329b16793d7ce961",
}
# SHA-256 over 64 binary SHA-256 digests, output-0-0 through output-0-63.
STOCK = "fcb56cbcd4fbffec50819a8e3ff2feb093c3f30a944e98b118130ee172ba8b68"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(path):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == PINS[path], f"wrong bytes in {path}")
    return data


def read_stream(w, obj, fragments):
    cfg = obj["kwargs"]
    settings = cfg["no_repeat_ngram_size"], cfg["ngram_window"], cfg["ngram_whitelist_token_ids"]
    require(settings == (35, WINDOW, None), f"unexpected rule w{w}")
    ids = obj["token_ids"]
    text = [fragments[str(token)] for token in ids]
    require(obj["case"] == f"w{w:02}" and len(ids) == obj["count"], f"wrong stream w{w}")
    require("".join(text) == obj["raw"] and text.count("<PAGE>") == 3, f"bad alignment w{w}")
    return ids, text


def matches(ids, k, window):
    """Return (earlier follower, current decision) in decision order, retaining overlaps."""
    require(k >= 1 and window >= 1, "positive suffix and window required")
    pairs = []
    for distance in range(1, min(window - k + 1, len(ids) - k)):
        run = 0
        for t in range(distance, len(ids) - 1):
            run = run + 1 if ids[t] == ids[t - distance] else 0
            if run >= k:
                pairs.append((t + 1 - distance, t + 1))
    return sorted(pairs, key=lambda pair: (pair[1], pair[0]))


def explain(w, ids, text, truth, i, j):
    # Classify the two equal spans before looking at the predecessor trace.
    a, b = i - K, j - K
    require(ids[a:i] == ids[b:j] and a > 0 and ids[a-1] != ids[b-1], "wrong left edge")
    require(ids[i] != ids[j], "archived token repeats a forbidden ID")
    prefix = text[b:j]
    require(prefix[:2] == ["]", "<FORK>"], "unexpected start")
    split = prefix.index("<BLOCK>")
    require("".join(prefix[split:]) in ("<BLOCK>text[56,", "<BLOCK>text[56, "), "header mismatch")
    content = "".join(prefix[2:split])
    page = 3 * (w - 1) + text[:b].count("<PAGE>")
    require("<PAGE>" not in text[a:j] and truth[page-1]["page"] == page, "page mismatch")
    lines = [row[0] for row in truth[page-1]["lines"]]
    starts = [n for n in range(len(lines) - 3)
              if lines[n:n+2] == lines[n+2:n+4] and " ".join(lines[n:n+2]) + "\n" == content]
    require(len(starts) == 1 and text.index("<BLOCK>", a) == a + split, "truth mismatch")
    require(text.index("<FORK>", a + split) == b + 1, "nonadjacent blocks")
    event = dict(window=w, page=page, earlier=i, position=j, prefix="".join(prefix),
                 excluded_id=ids[i], excluded=text[i], emitted_id=ids[j], emitted=text[j],
                 following="".join(text[j:j+14]))
    detail = dict(order=content.split()[1], starts=[a, b], distance=j-i,
                  preceding=[text[a-1], text[b-1]], content=prefix[2:split], header=prefix[split:])
    return event, detail


def analyze():
    pinned(SOURCE)  # Bind the public rule as text without importing runtime code.
    truth = json.loads(pinned(OLD / "truth.json"))
    fragments = json.loads(pinned(OLD / "fragments.json"))["parts"]
    aggregate = sha256()
    evidence, rows = [], []
    total = 0
    for w in range(1, 65):
        data = (OLD / "raw-evidence" / f"output-0-{w-1}.json").read_bytes()
        aggregate.update(sha256(data).digest())
        ids, text = read_stream(w, json.loads(data), fragments)
        total += len(ids)
        short, actual, long = (matches(ids, k, WINDOW) for k in (K-1, K, K+1))
        require(len(actual) <= 1 and not long, f"unexpected matches w{w}")
        require(short == [(u, v) for i, j in actual for u, v in ((i-1, j-1), (i, j))],
                f"unexpected shorter suffix w{w}")
        for i, j in actual:
            event, detail = explain(w, ids, text, truth, i, j)
            evidence.append(event)
            rows.append({**event, **detail, "short_first": [i-1, j-1, text[j-1]]})
    require(aggregate.hexdigest() == STOCK, "wrong Stock archive")
    require(len(rows) == 4 and total == 24565, "unexpected totals")
    require(evidence == json.loads(pinned(TRACE))["conflicts"], "disagreement with saved trace")
    return {"streams": 64, "emitted": total, "matches": rows}


if __name__ == "__main__":
    print(json.dumps(analyze(), ensure_ascii=False))
