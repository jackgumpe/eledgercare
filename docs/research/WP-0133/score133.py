"""WP-0133 occurrence and page scoring. No knowledge of the reader or its inputs."""


def _identifier(value):
    return type(value) is str and len(value) == 3 and value.isascii() and value.isdigit()


def _validate(rows):
    if type(rows) is not list or not rows:
        raise ValueError("expected a nonempty list")
    arms = None
    page = line = 0
    for i, row in enumerate(rows):
        if type(row) is not dict or row.keys() != {"page", "line", "target", "pred"}:
            raise ValueError(f"row {i}: invalid fields")
        p, l = row["page"], row["line"]
        if (type(p) is not int or type(l) is not int or p < 1 or l < 1
                or (p, l) not in ((page, line + 1), (page + 1, 1))):
            raise ValueError(f"row {i}: invalid page or line sequence")
        page, line = p, l
        if row["target"] is not None and not _identifier(row["target"]):
            raise ValueError(f"row {i}: invalid target")
        pred = row["pred"]
        if type(pred) is not dict or not pred or any(type(k) is not str for k in pred):
            raise ValueError(f"row {i}: expected named arms")
        if arms is None:
            arms = pred.keys()
        elif pred.keys() != arms:
            raise ValueError(f"row {i}: arm set changed")
        for value in pred.values():
            if value is not None and not _identifier(value) and not (type(value) is str and value == "?"):
                raise ValueError(f"row {i}: invalid prediction")
    return arms


def summarize(rows):
    """Count each occurrence in source order, including repeated identifiers."""
    arms = _validate(rows)
    ids = sum(row["target"] is not None for row in rows)
    pages = rows[-1]["page"]
    result = {}
    for arm in arms:
        out = dict(lines=len(rows), pages=pages, ids=ids, correct=0, missed=0,
                   wrong=0, false=0, abstained=0, exact_pages=pages,
                   negatives=len(rows) - ids, correct_negative=0)
        last_failed = 0
        for row in rows:
            target, value = row["target"], row["pred"][arm]
            if value == "?":
                out["abstained"] += 1
            if target == value:
                out["correct_negative" if target is None else "correct"] += 1
                continue
            if last_failed != row["page"]:
                last_failed = row["page"]
                out["exact_pages"] -= 1
            if target is None:
                if value != "?":
                    out["false"] += 1
            elif value is None or value == "?":
                out["missed"] += 1
            else:
                out["wrong"] += 1
        result[arm] = out
    return result


def paired(rows, a, b):
    """Return correctness changes from a to b on true ID occurrences only."""
    arms = _validate(rows)
    if any(type(k) is not str or k not in arms for k in (a, b)):
        raise ValueError("unknown arm")
    out = dict(gained=0, lost=0, both=0, neither=0)
    for row in rows:
        target, pred = row["target"], row["pred"]
        if target is not None:
            if pred[a] == target:
                out["both" if pred[b] == target else "lost"] += 1
            else:
                out["gained" if pred[b] == target else "neither"] += 1
    return out


def _checks():
    from copy import deepcopy
    from itertools import product
    import json

    def case(p, l, target, a, b):
        return dict(page=p, line=l, target=target, pred={"A": a, "B": b})

    rows = [case(1, 1, "007", "007", "007"), case(1, 2, None, None, "?"),
            case(2, 1, "007", "008", "007"), case(2, 2, "008", "007", "008"),
            case(2, 3, None, "995", None), case(3, 1, "099", "099", None),
            case(3, 2, "999", "?", "123"), case(3, 3, None, "?", "001"),
            case(4, 1, "101", None, "?"), case(4, 2, None, None, None),
            case(5, 1, None, None, None)]
    rows[1]["pred"] = {"B": "?", "A": None}
    saved = deepcopy(rows)
    common = dict(lines=11, pages=5, ids=6, missed=2, false=1, abstained=2,
                  exact_pages=2, negatives=5, correct_negative=3)
    assert summarize(rows) == dict(A=dict(common, correct=2, wrong=2),
                                   B=dict(common, correct=3, wrong=1))
    assert paired(rows, "A", "B") == dict(gained=2, lost=1, both=1, neither=2)
    assert paired(rows, "B", "A") == dict(gained=1, lost=2, both=1, neither=2)
    assert paired(rows, "A", "A") == dict(gained=0, lost=0, both=2, neither=4)
    assert rows == saved
    arbitrary = [dict(page=1, line=1, target=None, pred={"": None, "ids": "?"})]
    assert summarize(arbitrary)[""]["exact_pages"] == 1
    assert summarize(arbitrary)["ids"]["exact_pages"] == 0
    assert not any(paired(arbitrary, "", "ids").values())

    # Independent set counts on every two-line case, within and across pages.
    values = (None, "?", "007", "701")
    states = list(product((None, "007"), values, values))
    checked = 0
    for first, second, split in product(states, states, (False, True)):
        test = [case(1, 1, *first), case(2 if split else 1, 1 if split else 2, *second)]
        scores = summarize(test)
        positives = {i for i, row in enumerate(test) if row["target"] is not None}
        hits = {}
        for arm, counts in scores.items():
            exact = {i for i, row in enumerate(test) if row["pred"][arm] == row["target"]}
            emitted = {i for i, row in enumerate(test) if row["pred"][arm] in ("007", "701")}
            failed_pages = {row["page"] for i, row in enumerate(test) if i not in exact}
            hits[arm] = exact & positives
            assert all(type(n) is int for n in counts.values())
            assert counts == dict(lines=2, pages=1+split, ids=len(positives),
                                  correct=len(hits[arm]), missed=len(positives - emitted),
                                  wrong=len((positives & emitted) - exact),
                                  false=len(emitted - positives),
                                  abstained=sum(r["pred"][arm] == "?" for r in test),
                                  exact_pages=1+split-len(failed_pages),
                                  negatives=2-len(positives), correct_negative=len(exact - positives))
        a, b = hits["A"], hits["B"]
        assert paired(test, "A", "B") == dict(gained=len(b-a), lost=len(a-b),
                                              both=len(a & b), neither=len(positives-a-b))
        checked += 1

    def reject(fn, *args):
        try:
            fn(*args)
        except ValueError:
            return
        raise AssertionError("malformed input accepted")

    r = rows[0]
    bad = [[], (r,), [None], [dict(r, extra=0)], [{k: v for k, v in r.items() if k != "target"}],
           [r, r], [r, dict(r, line=3)], [r, dict(r, page=3)], [r, dict(r, page=2, line=2)],
           [r, dict(r, page=2), dict(r, line=2)], [r, dict(r, line=2, pred={"A": None})]]
    for field in ("page", "line"):
        bad.extend([dict(r, **{field: v})] for v in (0, -1, 2, True, 1.0, "1"))
    for v in (0, True, "", "7", "0000", "１２３", "٠٠٧", "00x", "007\n", " ? ", []):
        bad.extend(([dict(r, target=v)], [dict(r, pred={"A": v})]))
    bad.append([dict(r, target="?")])
    bad.extend([dict(r, pred=v)] for v in ({}, {1: None}, [], None))
    for invalid in bad:
        reject(summarize, invalid)
        reject(paired, invalid, "A", "B")
    reject(paired, rows, "A", "unknown")
    reject(paired, rows, [], "A")
    print(json.dumps(dict(two_line_cases=checked, invalid_inputs=len(bad), mixed=summarize(rows),
                          paired=paired(rows, "A", "B")), sort_keys=True))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    _checks()
