"""Causal suffix choices on a recorded stream. Python 3.12, no model dependencies."""
from collections import deque
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

EOS = 1
EVIDENCE = Path(__file__).resolve().parents[1] / "WP-0092" / "evidence"
WINDOWS = (
    ("w09", 25, 210,
     "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf",
     "52d58603d84362750f7ddd8b97c832c29dff160dff76303cc7f293e79a98ecc8"),
    ("w02", 18, 2878,
     "a6fd2ec34a2180cda7d1059289bcf18b86fe2ac05cf1495a3bdb46a11e9d42a3",
     "f343a91ba46972bbc802ba2eede910b70155d6c010c81511c9936976f48305d3"),
)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def propose(history, k):
    """Only an immutable prefix tail and a policy enter this function. End is local."""
    best = (0, None, None)
    for end in range(len(history) - k, 1, -1):
        length = 0
        while length < min(8, end) and history[end - 1 - length] == history[-1 - length]:
            length += 1
        if length >= 2 and length > best[0]:  # Newest first, retain it on ties.
            best = (length, end, history[end])
            if length == 8:
                break
    return best


def targets(ids):
    for token in ids:
        require(type(token) is int and token >= 0 and token != EOS, "invalid emitted ID")
        yield token
    yield EOS


def rounds(ids, k):
    """Return [choice index, match length, absolute first follower index, draft] rows."""
    require(type(k) is int and k in (1, 2), "expected one or two known followers")
    stream = targets(ids)
    first = next(stream)
    if first == EOS:
        return []  # Stop at prefill.
    tail = deque([first], maxlen=1024)
    rows = []
    t = 1
    while True:
        length, end, draft = propose(tuple(tail), k)
        absolute = None if end is None else t - len(tail) + end
        rows.append([t, length, absolute, draft])
        # Only now reveal the decision. Install the correction on every miss.
        actual = next(stream)
        if actual == EOS:
            return rows
        tail.append(actual)
        t += 1
        if actual == draft:
            second = next(stream)
            if second == EOS:
                return rows
            tail.append(second)
            t += 1


def check_controls():
    # Independent enumeration of eligible absolute slices, including overlaps.
    for n in range(11):
        for h in product((2, 3), repeat=n):
            for k in (1, 2):
                matches = ((size, e, h[e]) for size in range(2, 9) for e in range(size, n-k+1)
                           if h[e-size:e] == h[-size:])
                require(propose(h, k) == max(matches, default=(0, None, None)), (h, k))
    require(rounds([], 1) == [] and rounds([7], 2) == [[1, 0, None, None]], "reset")
    require(rounds([7]*4, 1)[-1] == [3, 2, 2, 7], "overlap and second-row stop")
    require(rounds([7]*4, 2)[-1] == [4, 2, 2, 7], "proposal at first-row stop")
    for k in (1, 2):
        x = [2, 3, 9, 3, 4, 5, 2, 3, 4, 5]
        rows = rounds(x, k)
        require(rows[-2:] == [[8, 2, 2, 9], [9, 2, 5, 5]], "reject and try again")
        for future in ([], [9], [9, 7, 4]):
            require(rounds(x[:8] + future, k)[:8] == rows[:8], "future changed draft")
        for edge in (1039, 1040):
            y = [11, 2, 3, 8, *range(20, edge), 2, 3]
            expected = [1025, 2, 3, 8] if edge == 1039 else [1026, 0, None, None]
            require(rounds(y, k)[-1] == expected, "absolute index or expiry")


def load(case, slot, size, out_pin, trace_pin):
    def read(kind, digest):
        data = (EVIDENCE / f"{kind}-{slot}.json").read_bytes()
        require(sha256(data).hexdigest() == digest, f"{kind} pin {slot}")
        return json.loads(data)

    out, trace = read("output", out_pin), read("trace", trace_pin)
    ids = out["token_ids"]
    require(trace["slot"] == slot and trace["mode"] == "P" and out["case"] == trace["case"] == case
            and out["native_match"] and out["stop"] == "stop" and out["witness"]["eos"] == EOS
            and len(ids) == out["count"] == size, "window identity")
    require([(i, value) for _, value, i in trace["choices"]] == list(enumerate(ids + [EOS])),
            "reference choices")
    return ids


def account(ids, k, rows):
    """Check interval coverage separately from the streaming walk."""
    cursor = 1
    attempts = hits = 0
    for t, length, end, draft in rows:
        require(t == cursor <= len(ids), "gap or double count")
        if draft is None:
            require((length, end) == (0, None), "abstention")
        else:
            require(2 <= length <= 8 and max(0, t-1024) <= end-length and end+k <= t
                    and ids[end-length:end] == ids[t-length:t] and ids[end] == draft, "witness")
            attempts += 1
        hit = t < len(ids) and ids[t] == draft
        hits += hit
        cursor += 1 + hit
    require(cursor == len(ids) + 1 and len(rows) + hits == len(ids), "coverage through stop")
    stop = "second" if rows[-1][0] < len(ids) else ("abstain" if rows[-1][3] is None else "miss")
    return len(ids), len(rows), len(rows)-attempts, attempts, hits, attempts-hits, len(rows)+attempts, stop


def main():
    check_controls()
    print("PASS 4094 binary prefix/policy checks and constructed round controls")
    print("case k decisions rounds abstentions attempts hits misses evaluated_rows EOS sha256")
    for spec in WINDOWS:
        ids = load(*spec)
        for k in (1, 2):
            rows = rounds(ids, k)
            digest = sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
            print(spec[0], k, *account(ids, k, rows), digest)


if __name__ == "__main__":
    main()
