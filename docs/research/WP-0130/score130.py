"""Replay with the standard library. Pixel contacts themselves require the render run."""
from bisect import bisect_left
from collections import Counter
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ("page", "saved", "pad1")


def require(x):
    if not x:
        raise ValueError("invalid experiment record")


def ordered(ids):
    tails = []
    for i in ids:
        j = bisect_left(tails, i)
        if j == len(tails):
            tails.append(i)
        else:
            tails[j] = i
    return len(tails)


def evaluate(refs, outputs):
    counts = Counter(proposals=len(outputs), mixed=0, clipped=0, complete=0,
                     same_pixels=0, clean_short=0, duplicates=0, missed=0, extra=0,
                     untouched=0, reordered=0, ordered=0, exact_pages=0)
    ids, touched = [], set()
    for box, t, contacts in outputs:
        require(contacts and [i for i, _ in contacts] == sorted(set(i for i, _ in contacts)))
        for i, amount in contacts:
            require(0 <= i < len(refs) and 0 < amount <= refs[i][1])
            r = refs[i][0]
            require(min(r[2], box[2]) > max(r[0], box[0]) and
                    min(r[3], box[3]) > max(r[1], box[1]))
            contains = all(box[j] <= r[j] and r[j+2] <= box[j+2] for j in (0, 1))
            require((amount == refs[i][1]) == contains)
            touched.add(i)
        if len(contacts) > 1:
            counts["mixed"] += 1
        elif amount < refs[i][1]:
            counts["clipped"] += 1
        else:
            ids.append(i)
            counts["complete"] += 1
            counts["same_pixels"] += int(box == r)
            counts["clean_short"] += int(t < refs[i][3])
    k = ordered(ids)
    counts.update(duplicates=len(ids) - len(set(ids)), reordered=len(set(ids)) - k,
                  ordered=k, missed=len(refs) - k, extra=len(outputs) - k,
                  untouched=len(refs) - len(touched), exact_pages=int(len(refs) == k == len(outputs)))
    return counts


def check(box, frames, size):
    x, y, u, v = box
    require(all(type(n) is int for n in (*box, frames)) and 0 <= x < u <= size[0]
            and 0 <= y < v <= size[1] and 1 <= frames <= 1024
            and frames == (8 * (u - x) + v - y - 1) // (v - y))


def summary(pages):
    truth = (HERE.parent / "WP-0113" / "truth.json").read_bytes()
    from hashlib import sha256
    require(sha256(truth).hexdigest() == "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae")
    totals = {arm: Counter() for arm in ARMS}
    orders, frames, need, slack, regions = [], [], [], [], 0
    for p, src in zip(pages, json.loads(truth), strict=True):
        require(p["number"] == src["page"])
        regions += p["regions"]
        for (s, *_), (box, n, t, m) in zip(src["lines"], p["refs"], strict=True):
            check(box, t, p["size"])
            require(n > 0 and m == len(s) + sum(a == b for a, b in zip(s, s[1:])))
            frames.append(t)
            need.append(m)
            slack.append(t - m)
            if s.startswith("Order "):
                orders.append(s.split()[1])
        for arm in ARMS:
            for b, t, _ in p[arm]:
                check(b, t, p["size"])
            totals[arm].update(evaluate(p["refs"], p[arm]))
    require((len(pages), regions, len(frames), len(orders)) == (192, 828, 1116, 444))
    totals["reference"] = dict(pages=len(pages), regions=regions, lines=len(frames),
                               orders=len(orders), repeated_occurrences=sum(n for n in
                               Counter(orders).values() if n > 1), frames=[min(frames), max(frames)],
                               minimum=[min(need), max(need)], slack=min(slack),
                               short=sum(n < 0 for n in slack),
                               short64=sum(n > 64 for n in need), short128=sum(n > 128 for n in need))
    return totals


def tests():
    require(ordered([1, 0, 0, 3, 2]) == 2 and ordered([]) == 0)
    a, b, c = [0, 0, 3, 1], [0, 2, 3, 3], [0, 4, 3, 5]
    refs = [[x, 3, 24, 3] for x in [a, b, c]]
    x, y, z = [[r, 24, [[i, 3]]] for i, r in enumerate((a, b, c))]
    require(evaluate(refs, [x, y, z])["exact_pages"] == 1)
    fail = evaluate(refs, [y, y, x, [[0, 0, 3, 3], 8, [[0, 3], [1, 3]]],
                           [[0, 0, 1, 1], 8, [[0, 1]]]])
    for key in ("duplicates", "mixed", "clipped", "untouched", "reordered", "ordered"):
        require(fail[key] == 1)
    require(fail["missed"] == 2 and fail["extra"] == 4)
    require(evaluate(refs, [])["missed"] == 3)
    for bad in ([[a, 24, []]], [[a, 24, [[0, 2]]]], [[a, 24, [[1, 3]]]]):
        try:
            evaluate(refs, bad)
        except ValueError:
            continue
        raise AssertionError("invalid contacts passed")


if __name__ == "__main__":
    tests()
    doc = json.loads((HERE / "evidence.json").read_bytes())
    totals = summary(doc["records"])
    require(totals == doc["totals"])
    print(json.dumps(totals, indent=2))
