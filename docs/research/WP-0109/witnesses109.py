"""Exact WP-0107 gate and up regression targets for joint WP-0109 replays.

The denominator is 275 selected (case, stage) coordinates, not 275 distinct
cases. Each has a single-projection arm and a both arm, hence 550 readings.
The seven-stage and split-replay comparisons are separate checks.
"""

from hashlib import sha256
import json
from pathlib import Path


_ARCHIVE = Path(__file__).resolve().parents[1] / "WP-0107/evidence/trial-10.json"
_SHA256 = "3f631e1cbf8c1dcfa8662165e645b5bf62a0b3a7c21438442b308149176117aa"
_FIELDS = {"case", "stage", "arm", "coordinate", "expert", "native", "candidate", "previous_grid"}


def _uint(value, limit):
    return type(value) is int and 0 <= value < limit


def _location(row):
    pos = row["coordinate"]
    return (type(pos) is list and len(pos) == 3 and _uint(pos[0], 2)
            and _uint(pos[1], 6) and _uint(pos[2], 896) and _uint(row["expert"], 64))


def targets():
    """Read fresh original row dictionaries, keyed by (case, stage).

    Pin the whole archive, including route identities and predictions. A caller
    mutating a returned row cannot change a subsequent verifier's ground truth.
    """
    raw = _ARCHIVE.read_bytes()
    if sha256(raw).hexdigest() != _SHA256:
        raise ValueError("WP-0107 trial-10 archive differs from the reviewed bytes")
    groups = json.loads(raw)["predictions"]
    result = {}
    for stage, forced in (("gate", 11), ("up", 8)):
        for group, size in (("forced", forced), ("w09", 64), ("w02", 64)):
            rows = groups[group + "-" + stage]
            if len(rows) != size:
                raise ValueError("wrong historical witness count")
            for row in rows:
                case = row["case"]
                key = case, stage
                actual = row["actual"]
                if (not case.startswith(group + "-") or key in result or not _location(row)
                        or len(actual) != 2 or not all(_uint(v, 65536) for v in actual)
                        or actual[0] == actual[1]
                        or row["predicted"] != {"native": actual[0], "grid": actual[1]}):
                    raise ValueError(f"invalid historical witness {key}")
                result[key] = row
    return result


def verify(records):
    """Reject invalid evidence with ValueError. Preserve every valid differing word."""
    if type(records) is not list:
        raise ValueError("expected a witness list")
    history = targets()
    pending = {(case, stage, arm): target for (case, stage), target in history.items()
               for arm in (stage, "both")}
    counts = {arm: dict(checked=0, matched=0) for arm in ("gate", "up", "both")}
    differences = []
    for i, row in enumerate(records):
        if (type(row) is not dict or row.keys() != _FIELDS or any(type(k) is not str for k in row)
                or any(type(row[k]) is not str for k in ("case", "stage", "arm"))
                or not _location(row)
                or not all(_uint(row[k], 65536) for k in ("native", "candidate", "previous_grid"))):
            raise ValueError(f"malformed witness at index {i}")
        key = row["case"], row["stage"], row["arm"]
        target = pending.pop(key, None)
        if target is None:
            raise ValueError(f"unexpected or duplicate witness {key}")
        if (row["coordinate"] != target["coordinate"] or row["expert"] != target["expert"]
                or [row["native"], row["previous_grid"]] != target["actual"]):
            raise ValueError(f"historical witness mismatch {key}")
        arm = counts[row["arm"]]
        arm["checked"] += 1
        if row["candidate"] == row["native"]:
            arm["matched"] += 1
        else:
            differences.append(dict(row, coordinate=row["coordinate"].copy()))
    if pending:
        raise ValueError(f"missing {len(pending)} witnesses including {next(iter(pending))}")
    selected = {stage: counts[stage]["checked"] for stage in ("gate", "up")}
    return dict(passed=not differences, targets=selected, checked=len(records),
                matched=len(records)-len(differences), by_arm=counts, differences=differences)
