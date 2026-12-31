"""Exploratory after the primary measurements. Compare two complete paths, no OCR."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compare132 import load, VARIANTS, validated, transform, stats, require, add
import lattice132
import local132
from collections import Counter


def blocks(left, right):
    """Yield two exclusive alternatives between consecutive shared boundaries."""
    stop = 0
    a, b = [], []
    i = j = 0
    while i < len(left) or j < len(right):
        if not a or a[-1][1] < b[-1][1]:
            a.append(left[i])
            i += 1
        if not b or b[-1][1] < a[-1][1]:
            b.append(right[j])
            j += 1
        if a[-1][1] == b[-1][1]:
            require(a[0][0] == b[0][0] == stop, "bad block")
            stop = a[-1][1]
            yield set(a), set(b)
            a, b = [], []
    require(not a and not b, "incomplete")


def reconcile(a, b, truth):
    joint = 0
    disagreement = 0
    for first, second in blocks(a, b):
        joint += max(len(first & truth), len(second & truth))
        disagreement += int(first != second)
    return joint, disagreement


def run():
    # Both endpoint words are available, but neither path recovers both.
    require(reconcile([(0,1),(1,4)], [(0,3),(3,4)], {(0,1),(1,3),(3,4)}) == (1,1),
            "incompatible matches")
    require(reconcile([(0,1),(1,3),(3,4)], [(0,3),(3,4)], {(0,3),(3,4)}) == (2,1),
            "common boundary")
    lines, ids = load()
    totals = {}
    for kind in VARIANTS:
        total = Counter()
        for line in lines:
            r, h, words, goal = transform(line, kind)
            a, b = local132.propose(r, h), lattice132.partition(r, h)
            aa, bb = [validated(path, len(r), True) for path in (a, b)]
            row = stats(r, words, goal, line[-1], ids, aa | bb, {})
            best, diff = reconcile(a, b, words)
            require(max(len(aa & words), len(bb & words)) <= best <= row["words"], "joint")
            row.update(joint=best, disagree_blocks=diff, disagree_lines=int(aa != bb),
                       agree_but_wrong=int(aa == bb and aa != words),
                       agree_field_miss=int(aa == bb and goal is not None and goal not in aa))
            add(total, row)
        totals[kind] = total
    return totals


if __name__ == "__main__":
    mode, = sys.argv[1:]
    data = run()
    body = json.dumps(data, indent=2) + "\n"
    if mode == "capture":
        sys.stdout.write(body)
    elif mode == "check":
        require(body.encode() == (HERE/"disagreement.json").read_bytes(), "exploratory mismatch")
        for k, r in data.items():
            print(k, r["fields"], r["words"], r["joint"], r["frames"], r["agree_but_wrong"])
    else:
        raise ValueError("mode")
