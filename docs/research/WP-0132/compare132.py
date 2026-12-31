"""Score word-sized geometric hypotheses. No semantic selection or reader invocation."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
VARIANTS = ("original", "double", "squeeze", "track", "both", "move")


def require(p, msg):
    if not p:
        raise ValueError(msg)


def load():
    raw = (HERE / "runs.jsonl").read_bytes()
    require(sha256(raw).hexdigest() ==
            "e1be783855d40be42eddbac63327a0d46b7b031f12a126089a3743ecade84c08", "input geometry")
    lines = [json.loads(line) for line in raw.splitlines()]
    ids = Counter(c for *_, c in lines if c)
    require((len(lines), sum(len(r[4]) for r in lines), ids.total(), len(ids),
             sum(n for n in ids.values() if n > 1)) == (1116, 9680, 444, 429, 30), "population")
    return lines, ids


def transform(source, kind):
    _, _, h, runs, ends, code = source
    blocks = [runs[i:j] for i, j in zip([0]+ends[:-1], ends, strict=True)]
    gaps = [runs[i][0]-runs[i-1][2] for i in ends[:-1]]
    field = 1 if code else None
    if kind == "move" and code:
        blocks = blocks[2:] + blocks[:2]
        field = len(blocks)-1
    k = 2 if kind == "double" else 1
    words, result, x = [], [], 0
    for idx, word in enumerate(blocks):
        first = len(result)
        if idx:
            g = gaps[idx-1]
            x += max(1, g//2) if kind in ("squeeze", "both") else g
        for j, (l, t, r, b) in enumerate(word):
            if j:
                x += l-word[j-1][2]
                if kind in ("track", "both"):
                    x += (h+7)//8
            result.append((k*x, k*t, k*(x+r-l), k*b))
            x += r-l
        words.append((first, len(result)))
    if kind == "original":
        require(result == list(map(tuple, runs)), "identity transform")
    return tuple(result), k*h, set(words), words[field] if code else None


def fixed(runs, h, relative=False):
    ends = [0]
    for i in range(1, len(runs)):
        g = runs[i][0] - runs[i-1][2]
        cut = 10*g >= 3*h if relative else g >= 15
        if cut:
            ends.append(i)
    return list(zip(ends, ends[1:]+[len(runs)])) if runs else []


def validated(pairs, n, hard):
    require(type(pairs) is list and len(pairs) <= 3*n, "budget")
    require(all(type(p) is tuple and len(p) == 2 and all(type(i) is int for i in p)
                and 0 <= p[0] < p[1] <= n for p in pairs), "interval")
    require(len(set(pairs)) == len(pairs), "duplicate")
    if hard:
        require([i for a, b in pairs for i in range(a, b)] == list(range(n)), "partition")
    return set(pairs)


def frames(runs, pair):
    a, b = pair
    segment = runs[a:b]
    w = segment[-1][2] - segment[0][0]
    h = max(r[3] for r in segment) - min(r[1] for r in segment)
    return (8*w + h - 1)//h


def stats(runs, words, goal, code, ids, pairs, cache):
    for p in pairs:
        if p not in cache:
            cache[p] = frames(runs, p)
    times = [cache[p] for p in pairs]
    hit = int(goal in pairs)
    return Counter(fields=hit, repeated=hit if ids[code] > 1 else 0,
                   words=len(words & pairs), candidates=len(pairs), other=len(pairs - words),
                   nonorder=0 if code else len(pairs), whole=int(words == pairs),
                   frames=sum(times), overflow=sum(t > 1024 for t in times),
                   max_line_frames=sum(times), max_line_candidates=len(pairs))


def tests():
    line = [1, 1, 8, [[0,0,2,8],[4,0,6,8],[10,2,13,5],[16,0,18,8]], [2,3,4], "000"]
    runs, h, words, g = transform(line, "original")
    require(g == (2,3) and frames(runs,g) == 8 and words == {(0,2),(2,3),(3,4)}, "geometry")
    require(transform(line, "move")[3] == (3,4), "moved ID")
    new = transform(line, "both")[0]
    require([r[0] for r in new] == [0,5,9,13], "counterfactual")
    require(fixed(runs,h,True) == [(0,2),(2,3),(3,4)], "relative control")
    for bad in ([(0,1),(0,1)], [(0,5)], [(3,2)], [(0,1),(2,4)], [(0,2),(1,4)]):
        try:
            validated(bad, 4, True)
        except ValueError:
            continue
        raise AssertionError("invalid partition passed")
    require(stats(runs, words, g, "000", Counter({"000":2}), set(), {})["fields"] == 0, "miss")
    both = stats(runs, words, g, "000", Counter({"000":2}), {g, (1,3)}, {})
    require(both["fields"] == both["repeated"] == both["other"] == 1, "alternatives")


def proposals(runs, h):
    import local132, lattice132
    from original import local132 as old_local, lattice132 as old_lattice
    n = len(runs)

    def hard(fn):
        return validated(fn(runs, h), n, True)

    p = {"fixed": hard(fixed), "relative": hard(lambda r, y: fixed(r, y, True)),
         "first_local": hard(old_local.propose), "local": hard(local132.propose),
         "primary": hard(lattice132.partition),
         "first_pool": validated(old_lattice.propose(runs, h), n, False),
         "pool": validated(lattice132.propose(runs, h), n, False)}
    require(p["primary"] <= p["pool"] and p["primary"] <= p["first_pool"], "missing primary")
    extras = [frames(runs, pair) for pair in p["pool"] - p["primary"]]
    credit = 2*sum(min(1024, frames(runs, pair)) for pair in p["primary"])
    require(sum(extras) <= credit and all(t <= 1024 for t in extras), "extra frame budget")
    p["union"] = p["local"] | p["pool"]
    return p


def jointly_attainable(pairs, runs, h, words):
    """Minimize retained complete path cost at each possible hit count."""
    n = len(runs)
    states = [{} for _ in range(n+1)]
    states[0][0] = 0
    for i, j in sorted(pairs):
        gap_cost = 0
        if j < n:
            gap = runs[j][0] - runs[j-1][2]
            gap_cost = max(-3*h, min(3*h, 3*h - 12*gap))
        width = runs[j-1][2] - runs[i][0]
        cost = gap_cost + 2*max(0, h - 2*width)
        for hits, value in states[i].items():
            new = hits + int((i, j) in words)
            states[j][new] = min(states[j].get(new, float("inf")), value + cost)
    opt = min(states[n].values())
    return max(k for k, c in states[n].items() if 2*(c-opt) <= 3*h)


def add(total, row):
    for key, x in row.items():
        if key.startswith("max_"):
            total[key] = max(total[key], x)
        else:
            total[key] += x


def measure():
    lines, ids = load()
    saved = {}
    originals = {}
    for kind in VARIANTS:
        result = {}
        for line in lines:
            p, j, _, _, _, code = line
            runs, h, words, goal = transform(line, kind)
            choices = proposals(runs, h)
            if kind == "original":
                originals[p,j] = choices
            cache = {}
            for key, pairs in choices.items():
                m = stats(runs, words, goal, code, ids, pairs, cache)
                if key in ("pool", "first_pool"):
                    joint = jointly_attainable(pairs, runs, h, words)
                    require(len(words & choices["primary"]) <= joint <= m["words"], "joint bound")
                    m["joint_words"] = joint
                if kind == "double":
                    m["scale_changes"] = int(pairs != originals[p,j][key])
                if key in ("local", "pool"):
                    prev = choices["first_"+key]
                    m.update(id_gains=int(goal in pairs-prev), id_losses=int(goal in prev-pairs),
                             word_gains=len(words & (pairs-prev)), word_losses=len(words & (prev-pairs)))
                add(result.setdefault(key, Counter()), m)
        saved[kind] = result
    return saved


def controls():
    tests()
    tie = tuple((38*i + 2*int(i>1), 0, 38*i+24+2*int(i>1), 40) for i in range(4))
    require(jointly_attainable({(0,1),(1,2),(2,3),(3,4),(0,2),(2,4)},
                               tie, 40, {(0,2),(2,4)}) == 1, "joint control")
    for name, expected in (("local132.py", "d3048e014049f243989a3e02e8a13e1779622c9bd113c07edb8b34eee775cd14"),
                           ("lattice132.py", "45148bd0ec72a5050a80f970624201e9673bfdb0ed1f23fbc6bb5c524faba856")):
        require(sha256((HERE/"original"/name).read_bytes()).hexdigest() == expected, "archive")


if __name__ == "__main__":
    controls()
    mode, = sys.argv[1:]
    require(mode in ("capture", "check", "test"), "mode")
    if mode == "test":
        print("geometry, transforms, invalid paths, overlap, archive pins and joint bound passed")
        raise SystemExit(0)
    data = measure()
    body = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if mode == "capture":
        sys.stdout.write(body)
    else:
        require((HERE / "results.json").read_bytes() == body.encode(), "measurement mismatch")
        for kind, result in data.items():
            print(kind, "ID/word/frames", {k: (r["fields"], r["words"], r["frames"])
                                           for k, r in result.items()})
