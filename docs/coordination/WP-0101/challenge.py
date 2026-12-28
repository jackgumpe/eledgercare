"""Challenge the scorer on in-memory copies of dense live evidence. No inference."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "research/WP-0101"
sys.path.insert(0, str(ROOT))
from design import check, reference, SCHEDULE
from judgment import judge, status


def read(slot):
    return json.loads((ROOT / f"evidence/trial-{slot}.json").read_bytes())


def run():
    reference_output = reference("w02")
    control = read(4)["retained"]
    observed = read(6)
    check(judge(6, observed, control, reference_output) is None, "dense baseline")
    states = observed["retained"]["rows"]
    previous = states["1919"]["state"]
    current = states["1920"]["state"]
    check(observed["retained"]["streamed"][1919] == 128827, "page change")
    by_start = {r[0]: v for r, v in zip(observed["rounds"], observed["verdicts"], strict=True)}
    check(by_start[1919] == "miss" and by_start[1920] == "hit", "recovery example")
    for layer in range(12):
        digest = current[layer]["rotary"]
        stale = previous[layer]["rotary"]
        check(stale != digest, "need a different previous coordinate")
        current[layer]["rotary"] = stale
        check(judge(6, observed, control, reference_output) == "retained rows 1920", "undetected stale state")
        current[layer]["rotary"] = digest
    check(observed["retained"] == control, "restore")
    check(observed["staged"]["1920"] != observed["staged"]["1921"], "need two different digests")
    observed["staged"]["1921"] = observed["staged"]["1920"]
    check(judge(6, observed, control, reference_output) == "commit 1921", "stale branch")
    observed = read(6)
    check(observed["verdicts"][-1] == "first-stop", "terminal")
    observed["verdicts"][-1] = "miss"
    check(judge(6, observed, control, reference_output) == "causal rounds", "miss instead of stop")
    check(observed["retained"] == control, "retained output untouched")
    print("Rejected 12 stale layer digests, a wrong staged digest and a mislabeled stop")
    for slot in (16, 17):
        observed = read(slot)
        check(judge(slot, observed, control, reference_output) is None, "timed control")
        observed["retained"]["scores"][1920]["guard"]["marker_cum"] -= 1
        issue = judge(slot, observed, control, reference_output)
        check(issue == "page guard 1920" and status(slot, issue) == "difference", "timed guard")
        label = "inconclusive control" if not SCHEDULE[slot][1] else "candidate difference"
        print("Rejected simulated timing discrepancy", slot, label, "(generic machine label difference)")


if __name__ == "__main__":
    run()
