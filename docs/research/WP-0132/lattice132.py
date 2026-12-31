"""Exact shortest partitions and bounded alternatives with per-interval path witnesses."""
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


def _frames(runs, edge):
    i, j = edge
    width = runs[j-1][2] - runs[i][0]
    crop = runs[i:j]
    h = max(box[3] for box in crop) - min(box[1] for box in crop)
    return (8*width + h-1)//h


def _budget(runs, primary):
    # Charge overflow against a slot, never resize or truncate a failed crop.
    return 2*sum(min(1024, _frames(runs, e)) for e in primary)


def _bounded(runs, height, solution):
    primary, left, right, pred, succ = solution
    n = len(runs)

    def rank(edge):
        i, j = edge
        regret = left[i] + _cost(runs, height, i, j) + right[j] - left[n]
        return regret, j-i, i, j

    def eligible():
        for i in range(n):
            for j in range(i+1, n+1):
                key = rank((i, j))
                if 2*key[0] <= 3*height:
                    yield key

    def bundle(i, j):
        yield (i, j)
        while i:
            yield (pred[i], i)
            i = pred[i]
        while j < n:
            yield (j, succ[j])
            j = succ[j]

    keep = set(primary)
    remaining = _budget(runs, primary)
    frames = {}
    for _, _, i, j in nsmallest(3*n, eligible()):
        if (i, j) in keep:
            continue
        extra = set(bundle(i, j)) - keep
        if len(keep) + len(extra) > 3*n:
            continue
        for e in extra:
            if e not in frames:
                frames[e] = _frames(runs, e)
        cost = sum(frames[e] for e in extra)
        if cost <= remaining and all(frames[e] <= 1024 for e in extra):
            keep.update(extra)
            remaining -= cost
    return primary + sorted(keep.difference(primary), key=rank)


def propose(runs, height):
    """Primary first. Admit a whole path witness or none of its new edges."""
    return _bounded(runs, height, _solve(runs, height))


def max_hits(runs, height, targets):
    """Offline oracle only. Targets are exact run-index pairs, never model inputs."""
    solution = _solve(runs, height)
    edges = _bounded(runs, height, solution)
    wanted = set(targets).intersection(edges)
    costs = [{} for _ in range(len(runs)+1)]
    costs[0][0] = 0
    for i, j in sorted(edges):
        step = _cost(runs, height, i, j)
        for hits, prefix in costs[i].items():
            count = hits + int((i, j) in wanted)
            value = prefix + step
            if count not in costs[j] or value < costs[j][count]:
                costs[j][count] = value
    optimum = solution[1][-1]
    return max(k for k, cost in costs[-1].items() if 2*(cost-optimum) <= 3*height)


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
        assert set(got) <= all_edges
        assert sum(_frames(runs, e) for e in got[len(primary):]) <= _budget(runs, primary)
        targets = set(paths[len(paths)//3][1])
        brute = max(len(targets & path) for path in near if path <= set(got))
        assert max_hits(runs, 40, targets) == brute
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
    assert len(missing) >= 3
    print("Tied admissible edges 21 retained", len(proposals), "missing", missing)
    # Layout objection. Both desired edges fit individually but not jointly.
    conflict = line((24,)*4, (14, 16, 14))
    wanted = {(0, 2), (2, 4)}
    optimum, _, got = audit(conflict)
    assert wanted <= set(got) and optimum == -168
    assert sum(_cost(conflict, 40, *e) for e in wanted)-optimum == 96
    assert max_hits(conflict, 40, wanted) == 1
    print("Joint control: two candidate hits, one compatible hit")
    # Fields objection. Prefixes have quadratic total extent under the first design.
    for n in (10, 20, 40, 80, 160):
        tied = line((24,)*n, (10,)*(n-1))
        old = sum(_frames(tied, (0, j)) for j in range(1, n+1))
        base, got = partition(tied, 40), propose(tied, 40)
        assert base == [(0, n)] and len(got) <= 3*n
        main = _frames(tied, base[0])
        added = sum(_frames(tied, e) for e in got[len(base):])
        assert added <= 2*min(main, 1024)
        assert all(_frames(tied, e) <= 1024 for e in got[len(base):])
        print("Tied n, old prefixes, primary frames, added frames, crops", n, old, main, added, len(got))
    count = 0
    for n in range(1, 6):
        for gaps in product((2, 8, 10, 13, 21), repeat=n-1):
            audit(line((24, 8, 22, 12, 25)[:n], gaps))
            count += 1
    print("Brute force, bound, witnesses and scale checks", count)


if __name__ == "__main__":
    _tests()
