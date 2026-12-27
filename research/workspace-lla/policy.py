"""LLA profile. Distinguish the actual observation from the stronger claim."""
from core import count, fields, label, need, pin, text

MODULE = "workspace-2.0.lla-v1"
CAP = 6
PANEL = ("runtime", "math")


def evaluate(study):
    mode, observed = study["mode"], study["observation"]
    if mode == "conjecture":
        fields(observed, "assumptions counterexample")
        text(observed["assumptions"])
        counter = observed["counterexample"]
        if counter is None:
            return "open conjecture", ["try to disprove the weakest assumption"], ()
        text(counter)
        return "reported counterexample", ["replay it under the stated assumptions"], PANEL
    if mode == "work":
        fields(observed, "decisions attempts hits")
        decisions, attempts, hits = (count(observed[k]) for k in ("decisions", "attempts", "hits"))
        need(decisions > 0 and hits <= attempts and attempts + hits <= decisions,
             "inconsistent two-position accounting")
        return ({"simulated_calls": decisions - hits, "evaluated_rows": decisions + attempts - hits,
                 "latency": "unmeasured"}, ["test faithful recovery before timing"], PANEL)
    if mode == "readiness":
        fields(observed, "due ready failed")
        due = count(observed["due"], 1)
        ready, failed = count(observed["ready"]), count(observed["failed"])
        need(ready + failed <= due, "inconsistent denominator")
        return ({"ready": ready, "due": due, "late": due - ready - failed, "failed": failed,
                 "speed": "unresolved"}, ["separate matched whole-request measurements"], PANEL)
    if mode in ("exact", "redesign"):
        return paired(mode, observed)
    raise ValueError("unknown LLA mode")


def paired(mode, data):
    exact = mode == "exact"
    fields(data, "planned rows controls_stable" if exact else "planned rows target")
    planned, rows = data["planned"], data["rows"]
    need(type(planned) is dict and planned and type(rows) is dict, "expected case maps")
    need(rows.keys() <= planned.keys(), "unplanned case")
    for name, expected in planned.items():
        label(name)
        pin(expected)
    missing = sorted(planned.keys() - rows.keys())
    totals = dict(planned=len(planned), observed=len(rows), missing=missing)
    wrong, failed, gains, losses = [], [], [], []
    abstained, base_failed, base_abstained = [], [], []
    correct = 0
    for name, row in sorted(rows.items()):
        fields(row, "proposed" if exact else "baseline proposed")
        for value in row.values():
            if value is not None and value != "abstain":
                pin(value)
        if row["proposed"] is None:
            failed.append(name)
        elif row["proposed"] == "abstain":
            abstained.append(name)
        hit = row["proposed"] == planned[name]
        if not hit and row["proposed"] not in (None, "abstain"):
            wrong.append(name)
        correct += hit
        if not exact:
            if row["baseline"] is None:
                base_failed.append(name)
            elif row["baseline"] == "abstain":
                base_abstained.append(name)
            reference = row["baseline"] == planned[name]
            if reference and not hit:
                losses.append(name)
            if hit and not reference:
                gains.append(name)
    totals.update(proposed_correct=correct, proposed_failures=failed,
                  proposed_abstentions=abstained)
    if exact:
        stable = data["controls_stable"]
        need(type(stable) is bool, "invalid control")
        if not stable:
            result, action = "inconclusive", "stabilize the repeated reference"
        elif wrong:
            result, action = "counterexample", "replay the first divergence from clean state"
        elif missing or failed or abstained:
            result, action = "incomplete", "account for failed and missing cases"
        else:
            result, action = "finite agreement", "look for a surviving defect"
        totals.update(result=result, mismatched=wrong)
    else:
        text(data["target"])
        result = "promising" if gains and not losses else "park"
        action = ("independent target and fresh held-out evaluation" if result == "promising"
                  else "seek a distinguishing observation")
        if missing:
            result, action = "incomplete", "account for all planned events"
        totals.update(screen=result, gains=gains, losses=losses,
                      baseline_failures=base_failed, baseline_abstentions=base_abstained,
                      baseline_correct=correct - len(gains) + len(losses))
    return totals, [action], PANEL


# The chair supplies disjoint questions in priority order. A bottleneck takes priority.
SPECIALTIES = {
    "ownership": "systems specialist to reproduce a resource conflict",
    "impossibility": "theorist to test a premise that could end the study",
    "transition": "witness builder to expose a missing state transition",
    "work": "cost analyst to account for added rows and communication",
    "target": "independent curator to challenge the quality target",
    "alternative": "second designer to separate surviving explanations",
}


def plan(data):
    fields(data, "spent gaps covered")
    remaining = CAP - count(data["spent"], 1) - len(PANEL)
    need(remaining >= 0, "review capacity exceeded")
    for key in ("gaps", "covered"):
        group = data[key]
        need(type(group) is list and all(type(g) is str and
             (g in SPECIALTIES or g == "measurement") for g in group), "unknown gap")
        need(len(group) == len(set(group)), "duplicate gap")
    need(set(data["covered"]) <= set(data["gaps"]), "unlisted coverage")
    pending = [g for g in data["gaps"] if g not in data["covered"]]
    first = next((g for g in ("ownership", "impossibility", "measurement") if g in pending), None)
    if first == "measurement":
        chosen = ["transition"][:remaining] if "transition" in pending else []
    elif first:
        chosen = [first][:remaining]
    else:
        chosen = pending[:remaining]
    return dict(reserved_reviews=PANEL, suggestions=[SPECIALTIES[g] for g in chosen],
                deferred=[g for g in pending if g not in chosen],
                remaining_if_started=remaining - len(chosen), effects=[])
