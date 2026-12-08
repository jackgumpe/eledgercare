"""eld-owner-probe offline recheck of the recovered p05-1 row (no capture, no workers).

Usage: python -I recheck.py <private provider folder>
Reuses this folder's own check.py accounting (independent of score.py).
"""
import gzip, hashlib, json, sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import account, bounds_test, segments  # noqa: E402

RES = HERE.parent
EV = RES / "evidence"
CO = RES.parents[1] / "coordination" / "WP-0060"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):
    b = Path(p).read_bytes()
    return json.loads(gzip.decompress(b) if str(p).endswith(".gz") else b)

def main():
    priv = Path(sys.argv[1])
    out = {}
    pres = load(priv / "initial-final-hashes.json")
    out["preserved_first_outputs"] = {k: dict(recorded=v, now=sha(RES.parents[2] / k), equal=sha(RES.parents[2] / k) == v)
                                      for k, v in pres.items()}
    out["hashes"] = {**{f"evidence/{p.name}": sha(p) for p in sorted(EV.glob("*")) if p.is_file()},
                     "merge-retained.ps1": sha(RES / "merge-retained.ps1"),
                     **{f"private/{n}": sha(priv / n) for n in ("recovered-observations.json", "recovered-row.json",
                        "recovered-receipt.json", "observations.json", "results.json", "run-manifest.json", "coverage.json",
                        "initial.md", "source-review.md", "qualification.md")}}
    rec_obs = {r["id"]: r for r in load(priv / "recovered-observations.json")}
    ev_obs = {r["id"]: r for r in load(EV / "observations.json.gz")}
    old_priv = {r["id"]: r for r in load(priv / "observations.json")}
    row = load(priv / "recovered-row.json")
    out["row_equals_recovered_observation"] = row == rec_obs["p05-1"]
    out["unchanged_other_rows_vs_evidence"] = all(rec_obs[i] == ev_obs[i] for i in rec_obs if i != "p05-1")
    out["evidence_p05_1_is"] = "recovered" if ev_obs["p05-1"] == rec_obs["p05-1"] else "fragment-only"
    out["private_first_observations_p05_1_is"] = "recovered" if old_priv.get("p05-1") == rec_obs["p05-1"] else "fragment-only"
    out["private_first_other_rows_equal"] = all(old_priv.get(i) == rec_obs[i] for i in rec_obs if i != "p05-1")
    # raw recheck of p05-1
    r = row
    ph = {p["name"]: p for p in r["phases"]}
    marks = dict((i, q) for i, q in r["trace_marks"])
    v = max(a - marks[i] for i, a, b in r["worker_marks"]); w = min(b - marks[i] for i, a, b in r["worker_marks"])
    segs = segments(r["events"])
    in_run = [any(a <= q < b and s == "running" for a, b, s, t in segs) for _, q in r["trace_marks"]]
    life = {(k, o): t for k, o, t in r["life"]}
    cov = [[int(x) for x in s.split(",")] for s in r["core_coverage"]]
    t0, t1 = r["phases"][0]["start"], r["phases"][-1]["end"]
    per = {k: account(r["events"], ph[k]["start"], ph[k]["end"], v, w) for k in ph}
    comp = {s: sum(per[k][0].get(s, 0) for k in ("compute1", "compute2")) for s in ("running", "ready", "blocked", "unknown")}
    typed = {}
    for k in ("compute1", "compute2"):
        for kk, vv in per[k][1].items(): typed[kk] = typed.get(kk, 0) + vv
    import zlib
    c = zlib.crc32(b"F" * 2**22)
    gates = dict(
        clock_bracket=[v, w], clock_matches_row=[v, w] == [r["map_lo"], r["map_hi"]],
        header_clock=all(h["flags"] == 1 and h["freq"] == r["freq"] for h in r["raw_headers"]) and v <= 0 <= w,
        markers_in_running=all(in_run), raw_header_loss=all(h["lost"] == h["buffers_lost"] == 0 for h in r["raw_headers"]),
        sample_interval=[(e["payload"]["NewInterval"], e["payload"]["OldInterval"], e["n"]) for e in r["interval_events"]],
        no_wrap=all(lo <= life[("process", 1)] for _, lo, _ in cov), cpus=len(cov),
        earliest_retained_before_process_start_s=(life[("process", 1)] - max(lo for _, lo, _ in cov)) / 1e7,
        bound_lifetime=life[("process", 1)] + w <= t0 and life[("thread", 1)] + w <= t0 and life[("thread", 2)] + v >= t1 and life[("process", 2)] + v >= t1,
        raw_stacks=sum(r["raw_stack_counts"].values()),
        stack_delivery={k: (x["attached"], x["base"]) for k, x in r["attachments"].items()},
        work=all((ph[k]["calls"], ph[k]["sum"]) == (256, (256 * c) % 2**32) for k in ("compute1", "compute2")) and r["work"]["warm"] == [c] * 8,
        sleep_blocked_ms=[per[k][0].get("blocked", 0) / 1e4 for k in ("sleep1", "sleep2")],
        compute_waits=sum(1 for a, b, s, t in segs if s == "blocked" and a < t1 and b > t0 and any(ph[k]["start"] - w < b and a < ph[k]["end"] - v for k in ("compute1", "compute2"))),
        closure=all(sum(per[k][0].values()) == ph[k]["end"] - ph[k]["start"] for k in ph),
        elapsed=t1 - t0, crc_leaf_witness=r["crc"]["optimized_crc_leaf_count"])
    out["p05_1"] = dict(gates=gates, compute_states_ticks=comp, unknown_types=typed,
                        blocked=[comp["blocked"], comp["blocked"] + comp["unknown"]],
                        blocked_typed_hi=comp["blocked"] + comp["unknown"] - typed.get("sliver_nonblockable", 0))
    # rebuild pair tests using recovered p05-1, other rows from the first recount
    first = load(HERE / "check-output.json")["rows"]
    sched = load(CO / "schedule.json")["scored"]
    rows = {i: dict(x) for i, x in first.items()}
    rows["p05-1"].update(blocked=out["p05_1"]["blocked"], blocked_typed_hi=out["p05_1"]["blocked_typed_hi"], elapsed=gates["elapsed"])
    tests = {}
    for ep in ("elapsed", "blocked", "blocked_typed"):
        P = []; D = []
        for pr in range(1, 9):
            f, s2 = [rows[x["id"]] for x in sched if x["pair"] == pr]
            sg = 1 if s2["arm"] == "ON" else -1
            def b(x):
                if ep == "elapsed": return (x["elapsed"], x["elapsed"])
                if ep == "blocked": return tuple(x["blocked"])
                return (x["blocked"][0], x.get("blocked_typed_hi", x["blocked"][1]))
            P.append((sg, b(f), b(s2)))
            on, off = (b(s2), b(f)) if sg == 1 else (b(f), b(s2))
            D.append([on[0] - off[1], on[1] - off[0]])
        lo, hi, tail = bounds_test(P)
        tests[ep] = dict(pair_ms=[[x / 1e4 for x in d] for d in D], mean_ms=[float(lo / 10000), float(hi / 10000)],
                         mean_exact_ms=[str(lo / 10000), str(hi / 10000)], tail_over_70=tail,
                         upper_reaches_1ms=float(hi / 10000) >= 1)
    out["tests"] = tests
    res = load(EV / "results.json")
    out["results_json_endpoints"] = {k: dict(mean=v.get("mean_interval_ms"), tail=v.get("upper_tail"), confirmatory=v.get("confirmatory"),
                                             valid_runs=v.get("valid_runs"), pair5=v["pairs"][4]) for k, v in res["endpoints"].items()}
    out["results_json_p05_1"] = [x for x in res["scored"] if x["id"] == "p05-1"][0]
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__":
    main()
