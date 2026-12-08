"""eld-owner-probe offline recount for WP-0060 /001 (no trace capture, no workers).

Independent re-implementation from the handoff text and schema, not importing score.py.
Usage: python -I check.py [private_folder]   (paths resolved relative to this file)
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import gzip, hashlib, json, random, statistics, sys, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent
EV = RES / "evidence"
CO = RES.parents[1] / "coordination" / "WP-0060"

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load(p):
    b = Path(p).read_bytes()
    return json.loads(gzip.decompress(b) if str(p).endswith(".gz") else b)

KIND = {"in": "running", "wait": "blocked", "ready": "ready", "out_ready": "ready", "other": "other"}

def segments(events):
    """Return [(a, b, state, typ)] between consecutive distinct event ticks.
    typ distinguishes unknown sources: other, wait_no_ready, tie."""
    by = defaultdict(set)
    for q, k in events:
        by[int(q)].add(KIND[k])
    ticks = sorted(by)
    out = []
    for i in range(len(ticks) - 1):
        a, b = ticks[i], ticks[i + 1]
        st = by[a]
        if len(st) > 1:
            out.append((a, b, "unknown", "tie")); continue
        s = next(iter(st))
        nxt = by[b]
        if s == "blocked" and nxt != {"ready"}:
            out.append((a, b, "unknown", "wait_no_ready"))
        elif s == "other":
            out.append((a, b, "unknown", "other"))
        else:
            if out and out[-1][1] == a and out[-1][2] == s:
                out[-1] = (out[-1][0], b, s, s)  # same known state across an event: no boundary
            else:
                out.append((a, b, s, s))
    return out

def account(events, lo, hi, v, w):
    """Credit [a+w, b+v) inside [lo,hi); classify every uncredited tick by the
    states it could hold: any shifted span [a+v, b+w) overlapping it."""
    segs = segments(events)
    cuts = {lo, hi}
    for a, b, s, t in segs:
        for x in (a + v, a + w, b + v, b + w):
            if lo < x < hi:
                cuts.add(x)
    cuts = sorted(cuts)
    tot = Counter(); typed = Counter()
    # sweep (O(n*m) is fine at these sizes)
    for x, y in zip(cuts, cuts[1:]):
        L = y - x
        credited = [s for a, b, s, t in segs if a + w <= x and y <= b + v and s != "unknown"]
        if credited:
            tot[credited[0]] += L; continue
        poss = {(s, t) for a, b, s, t in segs if a + v < y and x < b + w}
        tot["unknown"] += L
        if not poss:
            typed["uncovered"] += L
        elif all(s in ("running", "ready") for s, t in poss):
            typed["sliver_nonblockable"] += L
        elif any(t in ("other", "wait_no_ready", "tie") for s, t in poss) and not any(s == "blocked" for s, t in poss):
            typed["typed_" + "/".join(sorted({t for s, t in poss if s == "unknown"}))] += L
        else:
            typed["sliver_blockable"] += L
    assert sum(tot.values()) == hi - lo
    return dict(tot), dict(typed)

def bounds_test(pairs):
    """pairs: [(sign, (l1,u1), (l2,u2))] chronological; sign=+1 if ON second."""
    pats = [tuple(1 if i in c else -1 for i in range(8)) for c in combinations(range(8), 4)]
    worst = []; best = []; s = []
    for sg, (l1, u1), (l2, u2) in pairs:
        a, b = l2 - u1, u2 - l1
        worst.append(a if sg == 1 else b); best.append(b if sg == 1 else a); s.append(sg)
    T = sum(x * y for x, y in zip(s, worst))
    tail = sum(sum(x * y for x, y in zip(p, worst)) >= T for p in pats)
    return Fraction(T, 8), Fraction(sum(x * y for x, y in zip(s, best)), 8), tail

def main():
    priv = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    out = {}
    if priv:
        out["private_hashes"] = {n: sha(priv / n) for n in ("initial.md", "source-review.md", "qualification.md")}
    out["evidence_hashes"] = {p.name: sha(p) for p in sorted(EV.glob("*")) if p.is_file()}
    sched = load(CO / "schedule.json")
    combos = list(combinations(range(1, 9), 4))
    draw = random.Random(int(sched["seed_hex"], 16)).randrange(70)
    out["schedule"] = dict(draw=draw, rank=sched["rank"], combo=combos[draw], on_second=sched["on_second"],
                           consistent=(draw == sched["rank"] and list(combos[draw]) == sched["on_second"]),
                           balanced=len(sched["on_second"]) == 4)
    c = zlib.crc32(b"F" * 2**22)
    out["crc"] = dict(reference=c, per_block=(256 * c) % 2**32, two_blocks=(512 * c) % 2**32)
    obs = {r["id"]: r for r in load(EV / "observations.json.gz")}
    ends = {r["unit"]: r for r in load(EV / "endpoints.json.gz")}
    res = {r["id"]: r for r in load(EV / "results.json")["scored"]}
    rows = {}
    for slot in sched["scored"]:
        i = slot["id"]; o = obs.get(i); e = ends.get(i)
        row = dict(slot)
        if o is None:
            row["missing"] = True; rows[i] = row; continue
        ph = {p["name"]: p for p in o["phases"]}
        work = o.get("work") or {}
        row["equal_work"] = (all((ph[k]["calls"], ph[k]["sum"]) == (256, out["crc"]["per_block"]) for k in ("compute1", "compute2"))
                             and all((ph[k]["calls"], ph[k]["sum"]) == (0, 0) for k in ("sleep1", "sleep2"))
                             and work.get("warm") == [c] * 8 and work.get("input_bytes") == 2**22)
        row["elapsed"] = o["phases"][-1]["end"] - o["phases"][0]["start"]
        row["compute_elapsed"] = sum(ph[k]["end"] - ph[k]["start"] for k in ("compute1", "compute2"))
        if not o["events"] or o["map_lo"] is None:
            lo_c = 0; hi_c = row["compute_elapsed"]
            row.update(blocked=(0, hi_c), scheduler=False)
        else:
            v, w = o["map_lo"], o["map_hi"]
            T = Counter(); Ty = Counter(); per = {}
            for k in ("compute1", "compute2", "sleep1", "sleep2"):
                t, ty = account(o["events"], ph[k]["start"], ph[k]["end"], v, w)
                per[k] = t
                if k.startswith("compute"):
                    T.update(t); Ty.update(ty)
            row.update(scheduler=True, compute_states=dict(T), unknown_types=dict(Ty), map=[v, w],
                       blocked=(T["blocked"], T["blocked"] + T["unknown"]),
                       blocked_typed_hi=T["blocked"] + T["unknown"] - Ty.get("sliver_nonblockable", 0),
                       sleep_blocked=[per["sleep1"].get("blocked", 0), per["sleep2"].get("blocked", 0)])
            if e:
                s = e["summary"]
                mine = {k: per[k] for k in per}
                theirs = {k: s["phases"][k]["ticks"] for k in per}
                row["matches_frozen_scorer"] = all({x: mine[k].get(x, 0) for x in ("running", "ready", "blocked", "unknown")} == theirs[k] for k in per) \
                    and list(s["blocked"]) == list(row["blocked"]) and s["elapsed"][0] == row["elapsed"]
        if e:
            row["scored_valid"] = e["scored_valid"]
            row["failed_checks"] = [k for k, ok in e["checks"].items() if not ok]
        row["results_elapsed_ms"] = res[i].get("elapsed_ms")
        rows[i] = row
    out["rows"] = rows
    # paired endpoints
    tests = {}
    for ep in ("elapsed", "blocked", "blocked_typed"):
        P = []; D = []
        for pr in range(1, 9):
            f, s2 = [rows[x["id"]] for x in sched["scored"] if x["pair"] == pr]
            sg = 1 if s2["arm"] == "ON" else -1
            def b(r):
                if ep == "elapsed": return (r["elapsed"], r["elapsed"])
                if ep == "blocked": return tuple(r["blocked"])
                return (r["blocked"][0], r.get("blocked_typed_hi", r["blocked"][1]))
            P.append((sg, b(f), b(s2)))
            on, off = (b(s2), b(f)) if sg == 1 else (b(f), b(s2))
            D.append([Fraction(on[0] - off[1], 10000), Fraction(on[1] - off[0], 10000)])
        lo, hi, tail = bounds_test(P)
        tests[ep] = dict(pair_ms=[[float(x) for x in d] for d in D], mean_ms=[float(lo / 10000), float(hi / 10000)],
                         tail_over_70=tail, rank_rule="reject iff tail==1")
    out["tests"] = tests
    # order / carryover descriptives (ms)
    ms = lambda t: t / 10000
    seq = [rows[x["id"]] for x in sched["scored"]]
    prev = {}
    for k in range(1, len(seq)):
        prev[seq[k]["id"]] = seq[k - 1]["arm"]
    desc = defaultdict(list)
    for r in seq:
        desc[(r["arm"], "after_" + str(prev.get(r["id"], "qual_or_none")))].append(ms(r["elapsed"]))
        desc[(r["arm"], "compute")].append(ms(r["compute_elapsed"]))
        if r.get("scheduler"):
            desc[(r["arm"], "running")].append(ms(r["compute_states"].get("running", 0)))
            desc[(r["arm"], "ready")].append(ms(r["compute_states"].get("ready", 0)))
            desc[(r["arm"], "U")].append(ms(r["compute_states"].get("unknown", 0)))
            desc[(r["arm"], "nonblockable_sliver")].append(ms(r["unknown_types"].get("sliver_nonblockable", 0)))
    out["descriptives_ms"] = {f"{a}|{b}": dict(n=len(v), mean=statistics.mean(v), min=min(v), max=max(v)) for (a, b), v in desc.items()}
    man = load(EV / "run-manifest.json")
    rec = []
    for r in man:
        cl = r.get("collector") or {}
        rec.append(dict(id=r["id"], arm=r["arm"], stop_s=None if cl.get("stop_duration_ns") is None else cl["stop_duration_ns"] / 1e9,
                        etl=(r.get("files") or {}).get("capture.etl", {}).get("bytes"), returned=cl.get("returned"),
                        unrelated_changed=cl.get("unrelated_sessions_changed"), start=cl.get("start_utc_ns"), end=cl.get("end_utc_ns"),
                        others=len(cl.get("other_session_keys") or []), failure=cl.get("failure")))
    for a, b in zip(rec, rec[1:]):
        if a["end"] and b["start"]:
            b["pause_s"] = (b["start"] - a["end"]) / 1e9
    out["recorder"] = rec
    keys = {r["id"]: tuple((r.get("collector") or {}).get("other_session_keys") or []) for r in man}
    base = keys["p01-2"]
    out["other_sessions_vs_p01-2"] = {i: dict(n=len(k), added=len(set(k) - set(base)), removed=len(set(base) - set(k))) for i, k in keys.items() if k}
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__":
    main()
