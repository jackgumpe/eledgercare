"""LLA profile. Distinguish the actual observation from the stronger claim."""
from core import count, fields, need, text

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
    if mode == "exact":
        fields(observed, "planned matched mismatched failed controls_stable")
        planned = count(observed["planned"], 1)
        matched, changed, failed = (count(observed[k]) for k in ("matched", "mismatched", "failed"))
        need(matched + changed + failed <= planned, "overlapping case counts")
        need(type(observed["controls_stable"]) is bool, "invalid control")
        if not observed["controls_stable"]:
            return "inconclusive", ["stabilize the repeated reference"], PANEL
        if changed:
            return "counterexample", ["retain first divergence and replay from clean state"], PANEL
        if matched < planned:
            return "incomplete", ["account for all failed and missing cases"], PANEL
        return "finite agreement", ["look for an untested transition or a surviving defect"], PANEL
    if mode == "redesign":
        # Strict exploratory rule. Different labels, failures and abstentions never become exact.
        fields(observed, "target both gain loss neither")
        text(observed["target"])
        both, gain, loss, neither = (count(observed[k]) for k in ("both", "gain", "loss", "neither"))
        total = both + gain + loss + neither
        need(total > 0, "no scored events")
        advance = gain > 0 and loss == 0
        return ({"events": total, "baseline_correct": both + loss, "proposed_correct": both + gain,
                 "new_errors": loss, "screen": "promising" if advance else "park"},
                ["independent target and fresh held-out evaluation" if advance
                 else "seek an observation that separates the conflicting cases"], PANEL)
    raise ValueError("unknown LLA mode")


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
        chosen = []
    elif first:
        chosen = [first][:remaining]
    else:
        chosen = pending[:remaining]
    return dict(reserved_reviews=PANEL, suggestions=[SPECIALTIES[g] for g in chosen],
                deferred=[g for g in pending if g not in chosen],
                remaining_if_started=remaining - len(chosen), effects=[])
