"""Reconstruct observed issuer intervals and readiness without importing the worker or report."""
import hashlib
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "docs/research/WP-0098/evidence"
PLAN = ROOT / "docs/coordination/WP-0098"


def load(name):
    return json.loads((EVIDENCE / (name + ".json")).read_bytes())


def require(value):
    if not value:
        raise ValueError("reconstruction disagrees with evidence")


def main():
    claim = json.loads((PLAN / "summary.json").read_bytes())
    terminal = load("terminal")
    require(terminal["status"] == "complete" and terminal["valid"] == list(range(11)))
    reference = ROOT / "docs/research/WP-0086/evidence"
    used = 0
    children = []
    print("Issuer and poll values below are post-prefill totals in milliseconds")
    for block, (case, order, n) in enumerate([("w09", "RIHCN", 210), ("w02", "NCHIR", 2878)]):
        clock = {}
        stock = (reference / ("output-" + str(int(case[1:])) + ".json")).read_bytes()
        print(case, "expected", n, "of which", n - 34, "have a possible 35-ID match")
        for slot, arm in enumerate(order, 1 + 5 * block):
            raw = (EVIDENCE / f"output-{slot}.json").read_bytes()
            require(raw == stock and hashlib.sha256(raw).hexdigest() == load(f"valid-{slot}")["sha256"])
            times = load(f"time-{slot}")["phase_ns"]
            clock[arm] = times[-1] - times[0]
            h = load(f"history-{slot}")
            choices = load(f"trace-{slot}")["choices"]
            ids = json.loads(stock)["token_ids"]
            require(h["arm"] == arm and len(h["releases"]) == len(choices) == n+1)
            require([r[1] for r in choices] == ids+[1])
            used += len(choices)
            records = h["records"]
            if arm == "N":
                require(records == [] and h["lifecycle"] is None)
                continue
            require(len(records) == n+1)
            if arm in "HC":
                children.append(h["lifecycle"]["pid"])
            for i, r in enumerate(records):
                require((r["offset"], r["slot"], r["token"], r["arm"]) ==
                        (i, slot, ids[i-1] if i else None, arm))
                require(r["ids"] == [])
                require(h["releases"][i][-1] < r["guard"] <= r["received"] <= choices[i][0])
                if arm in "HC":
                    require(r["ready"] == (r["available"] == r["polled"]))
            agg = claim["pages"][slot]["host"]
            for cohort, group in (("post_prefill", records[1:]), ("eligible", records[35:])):
                a = agg[cohort]
                ready = len([x for x in group if x["ready"]])
                finish = len([x for x in group if x["guard"] >= x["end"]])
                gap = median(x["guard"]-x["end"] for x in group)
                require((ready, finish, len(group), gap) ==
                        (a["ready"], a["finished"], a["n"], a["lead_median_ns"]))
                issuer = wait = 0
                for row in group:
                    issuer += row["received"]-row["guard"]
                    if arm == "H":
                        issuer += row["sent"]-row["send"]
                    wait += row["available"]-row["polled"]
                require(issuer == a["guard_ns"]+(a["send_ns"] if arm == "H" else 0))
                require(wait == a["blocked_ns"])
                if cohort == "post_prefill":
                    print(arm, "issuer", round(issuer/1e6, 4), "poll wait", round(wait/1e6, 4))
                if arm == "H":
                    print(" ", cohort, "finished", finish, "first poll", ready,
                          "of", len(group), "median compute lead ms", round(gap/1e6, 4))
        b = claim["blocks"][block]
        require(b["case"] == case and b["elapsed_ns"] == clock)
        require(clock["I"]-clock["H"] == b["inline_minus_early_ns"] ==
                b["advance_ns"]-b["late_premium_ns"])
    require(used == 15450 and sorted(children) == sorted(load("return")["helpers"]))
    print("Checked", used, "choices and", len(children), "helper exits")


if __name__ == "__main__":
    main()
