"""Exact shortest partitions and bounded, jointly feasible alternative intervals."""
from heapq import nsmallest


def _check(runs, height):
    if type(height) is not int or height <= 0 or type(runs) is not tuple:
        raise ValueError("expected a positive height and a tuple of runs")
    previous = -1
    for box in runs:
        if type(box) is not tuple or len(box) != 4 or any(type(x) is not int for x in box):
            raise ValueError("expected integer rectangles")
        l, t, r, b = box
        if not (previous < l < r and 0 <= t < b <= height):
            raise ValueError("expected separated, nonempty runs inside the line")
        previous = r


def _cost(runs, height, i, j):
    """Integer numerator of normalized span cost. Pay for the right cut once."""
    width = runs[j-1][2] - runs[i][0]
    penalty = 2 * max(0, height - 2*width)
    if j == len(runs):
        return penalty
    gap = runs[j][0] - runs[j-1][2]
    return penalty + max(-3*height, min(3*height, 3*height - 12*gap))


def _solve(runs, height):
    _check(runs, height)
    n = len(runs)
    left, right, pred, succ = ([0]*(n+1) for _ in range(4))
    for j in range(1, n+1):
        left[j], pred[j] = min((left[i] + _cost(runs, height, i, j), i) for i in range(j))
    for i in reversed(range(n)):
        right[i], succ[i] = min((_cost(runs, height, i, j) + right[j], j) for j in range(i+1, n+1))
    primary = []
    j = n
    while j:
        primary.append((pred[j], j))
        j = pred[j]
    primary.reverse()
    return primary, left, right, pred, succ


def partition(runs, height):
    """Priority-one, nonoverlapping result. Never union competing transcripts."""
    return _solve(runs, height)[0]


def propose(runs, height):
    """Primary partition first. Every extra interval has a retained full-path witness."""
    primary, left, right, pred, succ = _solve(runs, height)
    n = len(runs)

    def rank(edge):
        i, j = edge
        regret = left[i] + _cost(runs, height, i, j) + right[j] - left[n]
        return regret, j-i, i, j

    # Keep both shortest-path forests inside the margin. They certify every
    # additional edge with at most 2n distinct intervals between them.
    forest = {(pred[j], j) for j in range(1, n+1)} | {(i, succ[i]) for i in range(n)}
    keep = {e for e in forest if 2*rank(e)[0] <= 3*height}

    def other_edges():
        for i in range(n):
            for j in range(i+1, n+1):
                if (i, j) not in forest:
                    key = rank((i, j))
                    if 2*key[0] <= 3*height:
                        yield key

    for _, _, i, j in nsmallest(3*n - len(keep), other_edges()):
        keep.add((i, j))
    return primary + sorted(keep.difference(primary), key=rank)


def _tests():
    from itertools import product

    def line(widths, gaps):
        runs = []
        x = 0
        for width, gap in zip(widths, (*gaps, 0), strict=True):
            runs.append((x, 0, x+width, 40))
            x += width + gap
        return tuple(runs)

    def exhaustive(runs):
        n = len(runs)
        paths = []
        for bits in product((0, 1), repeat=n-1):
            cuts = [0] + [i for i, bit in enumerate(bits, 1) if bit] + [n]
            path = list(zip(cuts, cuts[1:]))
            paths.append((sum(_cost(runs, 40, *e) for e in path), path))
        return paths

    def audit(runs):
        paths = exhaustive(runs)
        optimum = min(c for c, _ in paths)
        primary, got = partition(runs, 40), propose(runs, 40)
        assert (optimum, primary) in paths and got[:len(primary)] == primary
        assert len(got) == len(set(got)) <= 3*len(runs)
        near = [set(path) for cost, path in paths if cost-optimum <= 60]
        all_edges = set.union(*near)
        assert set(got) <= all_edges and len(got) == min(len(all_edges), 3*len(runs))
        assert set(got) == set.union(*(path for path in near if path <= set(got)))
        assert propose(tuple(tuple(7*x for x in run) for run in runs), 280) == got
        return optimum, primary, got

    assert propose((), 40) == []
    for runs, h in (((), 0), ((), True), ([], 40), (((0, 0, 1, 41),), 40),
                    (((0, 0, 1, 1), (1, 0, 2, 1)), 40), (((0, 0, True, 1),), 40)):
        try:
            propose(runs, h)
        except ValueError:
            continue
        raise AssertionError("malformed input accepted")
    sample = line((22, 10, 24, 26), (12, 11, 16))
    optimum, primary, proposals = audit(sample)
    assert optimum == -96 and primary == [(0, 1), (1, 3), (3, 4)]
    assert (0, 2) in proposals and (2, 3) in proposals
    print("Worked example", optimum, primary, proposals)
    tied = line((24,)*6, (10,)*5)
    _, _, proposals = audit(tied)
    missing = [(i, j) for i in range(6) for j in range(i+1, 7) if (i, j) not in proposals]
    assert len(missing) == 3
    print("Tied admissible edges 21 retained 18 missing", missing)
    count = 0
    for n in range(1, 6):
        for gaps in product((2, 8, 10, 13, 21), repeat=n-1):
            audit(line((24, 8, 22, 12, 25)[:n], gaps))
            count += 1
    print("Brute force, bound, witnesses and scale checks", count)


if __name__ == "__main__":
    _tests()
