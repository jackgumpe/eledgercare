"""Finite checks for spatial.md. No image decoding, model imports or timings."""
from collections import Counter
from hashlib import sha256
from itertools import groupby, permutations, product
import json
from math import ceil
from pathlib import Path


def minimum(s):
    return len(s) + sum(a == b for a, b in zip(s, s[1:]))


def collapse(path):
    return "".join(k for k, _ in groupby(path) if k != "_")


def check_ctc():
    # Enumerate each path in increasing length. Five identical letters need nine frames.
    first = {}
    for t in range(10):
        for path in product("01_", repeat=t):
            first.setdefault(collapse(path), t)
    for n in range(6):
        for letters in product("01", repeat=n):
            s = "".join(letters)
            assert first[s] == minimum(s)
    assert collapse("44") == "4" and collapse("4_4") == "44"
    # Two simultaneous copy-the-other-position refinements undo one another.
    a = "01"
    assert a[::-1] == "10" and a[::-1][::-1] == a
    return dict(targets=63, paths=sum(3**t for t in range(10)), copy_cycle=["01", "10", "01"])


def coverage():
    # Label each of the four arms by its outer endpoint. A path joins two via the center.
    arms = "NESW"
    pairings = {tuple(sorted((tuple(sorted(p[:2])), tuple(sorted(p[2:])))))
                for p in permutations(arms)}
    assert len(pairings) == 3
    for paths in pairings:
        assert Counter(x for pair in paths for x in pair) == Counter(arms)
    # A candidate can cover every *detected* atom yet miss an absent or merged region.
    truth = Counter([("left", "44"), ("right", "44")])
    misses = []
    for predicted in (truth, Counter([("left", "44")]), Counter([("both", "4444")]),
                      Counter([("left", "44"), ("left", "44")])):
        misses.append((truth - predicted).total())
    assert misses == [0, 1, 2, 1]
    return dict(pairings=sorted(["-".join(map("".join, paths)) for paths in pairings]),
                unmatched=misses)


def orders():
    # Independent exhaustive oracle for the order test in the memo.
    def extensions(edges):
        return sorted("".join(p) for p in permutations("ABCD")
                      if all(p.index(a) < p.index(b) for a, b in edges))
    diamond = ["AB", "AC", "BD", "CD"]
    counts = [len(extensions(edges)) for edges in
              (diamond, diamond + ["BC"], diamond + ["CB"], diamond + ["DA"])]
    assert counts == [2, 1, 1, 0]
    assert extensions(diamond + ["CB"]) == ["ACBD"]  # unique yet wrong for row-major
    return dict(diamond=extensions(diamond), extension_counts=counts)


def register():
    raw = (Path(__file__).resolve().parents[1] / "WP-0113/truth.json").read_bytes()
    assert sha256(raw).hexdigest() == "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae"
    pages = json.loads(raw)
    items = [(p["page"], s) for p in pages for s, *_ in p["lines"]]
    assert all(s.isascii() and s.isprintable() for _, s in items)
    losses = [sum(minimum(s) > t for _, s in items) for t in (32, 48, 64, 128)]
    assert losses == [732, 685, 1, 0]
    [(page, line)] = [(p, s) for p, s in items if minimum(s) > 64]
    assert (page, len(line), minimum(line)) == (5, 62, 65)
    local = sum(ceil(len(p["lines"]) / 16) for p in pages)
    pooled = ceil(len(items) / 16)
    assert (len(pages), len(items), local, pooled) == (192, 1116, 216, 70)
    return dict(lines=len(items), too_short=losses, page=page, text=line, min_frames=minimum(line),
                batches=[local, pooled], padded_utilization=len(items)/(16*local))


def memory():
    h, w, b, t = 2048, 1536, 16, 128
    pyramid = sum((h // s) * (w // s) * d for s, d in ((4, 128), (8, 192), (16, 256), (32, 384)))
    n = (h // 4) * (w // 4)
    sizes = dict(weights=2*100_000_000, rgb=2*h*w*3, stem=2*2*(h//2)*(w//2)*64,
                 pyramid=2*pyramid, maps=2*h*w*6, crops=2*b*32*512*3,
                 early=2*2*b*32*512*64, late=2*2*b*8*t*256, logits=4*b*t*96,
                 order=4*256*256)
    total = sum(sizes.values()) / 2**20
    dense = 2*8*n*n / 2**30
    assert round(total, 2) == 593.48 and dense == 576
    return dict(MiB={k: v/2**20 for k, v in sizes.items()}, sum_MiB=total,
                dense_scores_GiB=dense, optimizer_and_train_state_GiB=16*100_000_000/2**30)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    print(json.dumps(dict(ctc=check_ctc(), coverage=coverage(), order=orders(),
                          register=register(), memory=memory()), indent=2, sort_keys=True))
