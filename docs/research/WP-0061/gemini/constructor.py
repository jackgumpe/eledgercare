"""WP-0061 independent base-IP phase/class constructor and paired bounds (Eq. 1-4)."""
from collections import Counter
from fractions import Fraction
import argparse, gzip, json
from pathlib import Path

CLASSES = ("C", "H", "K")
ALL_C, USER_C = frozenset(CLASSES), frozenset(("C", "H"))
NULL_FLAGS = ("null_pointer", "pointer_null", "is_null", "zero_pointer", "missing_pointer", "missing_payload")
NULL_REASONS = {"null", "null_pointer", "zero_pointer", "null_ip", "zero_ip", "missing_pointer", "missing_payload", "no_pointer", "unmapped_null"}
AMBIG_TOKENS = ("ambiguous", "overlap", "image_conflict", "lifetime_conflict")
PDB_TOKENS = ("missing_pdb", "unqualified_pdb", "no_pdb", "pdb_mismatch", "build_mismatch", "build_unknown")
BAD_MODS = ("unknown", "ambiguous", "unmapped", "missing", "none")
WINS, MODES = ("phase1", "phase2", "union"), ("robust", "common_offset")

def _is_int(v): return isinstance(v, int) and not isinstance(v, bool)
def _guid(g): return g.strip().strip("{}").lower() if isinstance(g, str) and g.strip() else ""
def _fstr(n, d): f = Fraction(n, d); return f"{f.numerator}/{f.denominator}"

def _norm_ranges(raw):
    out = []
    for x in raw or ():
        lo, hi = (x.get("lo", x.get("start")), x.get("hi", x.get("end"))) if isinstance(x, dict) else x
        if not (_is_int(lo) and _is_int(hi) and 0 <= lo < hi): raise ValueError(f"invalid range: {x!r}")
        out.append((lo, hi))
    return tuple(out)

def _norm_phases(raw):
    items = []
    for p in raw or ():
        name, a, b = (p["name"], p["start"], p["end"]) if isinstance(p, dict) else p
        if not (isinstance(name, str) and name and _is_int(a) and _is_int(b) and a < b): raise ValueError(f"invalid phase: {p!r}")
        items.append((name, a, b))
    if len(items) > 2: items = [p for p in items if p[0].lower().startswith("compute")]
    if len(items) != 2: raise ValueError(f"expected 2 compute phases, got {len(items)}")
    items.sort(key=lambda x: x[1])
    if items[0][2] >= items[1][1]: raise ValueError("compute phases must be disjoint with a positive gap")
    return tuple(items)

def recompute_offset(worker_marks, trace_marks):
    """Recompute integer clock offset bracket [v, w] from four paired markers."""
    wm, tm = {}, {}
    for m in worker_marks or ():
        i, lo, hi = (m.get("i", m.get("index")), m.get("lo", m.get("start")), m.get("hi", m.get("end"))) if isinstance(m, dict) else m
        if not (_is_int(i) and _is_int(lo) and _is_int(hi)) or i in wm or lo > hi: raise ValueError(f"invalid worker marker: {m!r}")
        wm[i] = (lo, hi)
    for m in trace_marks or ():
        i, t = (m.get("i", m.get("index")), m.get("t", m.get("q"))) if isinstance(m, dict) else m
        if not (_is_int(i) and _is_int(t)) or i in tm: raise ValueError(f"invalid trace marker: {m!r}")
        tm[i] = t
    if sorted(wm) != [0, 1, 2, 3] or sorted(tm) != [0, 1, 2, 3]: raise ValueError("expected markers 0..3")
    v, w = max(wm[i][0] - tm[i] for i in range(4)), min(wm[i][1] - tm[i] for i in range(4))
    if v > w: raise ValueError(f"contradictory clock bracket: [{v}, {w}]")
    return v, w

def _parse_ranges(raw):
    s = raw or {}
    leaf, helper = _norm_ranges(s.get("leaf")), _norm_ranges(s.get("helper"))
    guid = _guid(s.get("pdb_guid") if "pdb_guid" in s else s.get("guid"))
    return dict(leaf=leaf, helper=helper, guid=guid, age=s.get("pdb_age", s.get("age")),
                size=s.get("image_size", s.get("size")), qualified=bool(leaf and guid and s.get("qualified", True)))

def classify_event(ev, rspec, use_helper=False):
    """Return (candidate_set, reason_tag, is_conflict, in_helper)."""
    mode, ident = str(ev.get("mode") or "unknown").strip().lower(), str(ev.get("identity") or "missing").strip().lower()
    reason = str(ev.get("reason") or "").strip()
    rl, rva, mod = reason.lower(), ev.get("rva"), ev.get("module")
    if any(ev.get(k) for k in NULL_FLAGS) or rl in NULL_REASONS or rl.startswith(("null_", "zero_ip", "missing_payload")):
        return ALL_C, reason or "null_pointer", (mode != "unknown" or ident != "missing"), False
    if rva is not None and (not _is_int(rva) or rva < 0): return ALL_C, reason or "invalid_rva", True, False
    if any(ev.get(k) for k in ("conflict", "identity_conflict", "mode_conflict")) or "identity_conflict" in rl or "mode_conflict" in rl:
        return ALL_C, reason or "identity_conflict", True, False
    mod_l = mod.strip().lower() if isinstance(mod, str) else ""
    is_ntdll = mod_l in ("ntdll", "ntdll.dll")
    if mode == "kernel" and ident == "kernel_image":
        if any(ev.get(k) for k in ("ambiguous", "ambiguous_image")) or is_ntdll or isinstance(mod, list) or mod_l in BAD_MODS or any(t in rl for t in AMBIG_TOKENS):
            return ALL_C, reason or "kernel_identity_conflict", True, False
        return frozenset(("K",)), reason or "kernel_image", False, False
    if mode == "user" and ident == "user_only": return USER_C, reason or "user_only", False, False
    if mode == "user" and ident == "exact":
        if (any(ev.get(k) for k in ("ambiguous", "ambiguous_image", "image_conflict", "lifetime_conflict"))
                or not isinstance(mod, str) or not mod_l or mod_l in BAD_MODS or any(t in rl for t in AMBIG_TOKENS)):
            return USER_C, reason or "ambiguous_image", True, False
        if is_ntdll:
            has_g = ("pdb_guid" in ev) or ("guid" in ev)
            eg = _guid(ev.get("pdb_guid") if "pdb_guid" in ev else ev.get("guid"))
            ea, es = ev.get("pdb_age", ev.get("age")), ev.get("image_size", ev.get("size"))
            ev_ok = (rva is not None and not any(ev.get(k) for k in ("missing_pdb", "pdb_mismatch", "build_mismatch"))
                     and not any(t in rl for t in PDB_TOKENS) and (not has_g or (bool(eg) and eg == rspec["guid"]))
                     and (ea is None or rspec["age"] is None or ea == rspec["age"])
                     and (es is None or rspec["size"] is None or es == rspec["size"]))
            if not (rspec["qualified"] and ev_ok):
                return USER_C, reason or ("pdb_mismatch" if rspec["qualified"] and rva is not None else "missing_pdb"), False, False
            in_leaf = any(lo <= rva < hi for lo, hi in rspec["leaf"])
            in_help = any(lo <= rva < hi for lo, hi in rspec["helper"])
            if in_leaf or (use_helper and in_help):
                return frozenset(("C",)), reason or ("ntdll_leaf" if in_leaf else "ntdll_helper"), False, in_help
            return frozenset(("H",)), reason or ("ntdll_helper" if in_help else "ntdll_other"), False, in_help
        return frozenset(("H",)), reason or "other_user_image", False, False
    if ident == "missing":
        return ALL_C, reason or {"kernel": "unmapped_kernel", "user": "missing_user_image"}.get(mode, "missing_image"), False, False
    return ALL_C, reason or "identity_conflict", True, False

def _fracs(lo, cert_unres, certain):
    if certain == 0: return {"defined": False, "denominator": 0, "C": None, "H": None, "K": None, "unresolved": None}
    return {"defined": True, "denominator": certain, **{c: _fstr(lo[c], certain) for c in CLASSES}, "unresolved": _fstr(cert_unres, certain)}

def score_windows(classified, windows, v, w):
    """Evaluate Eq. (1)-(3), certain-denominator closure, and common-offset tightening."""
    lo, hi, base_hi = dict.fromkeys(CLASSES, 0), dict.fromkeys(CLASSES, 0), dict.fromkeys(CLASSES, 0)
    certain = edge = outside = cert_unres = poss_unres = h_cert = h_poss = 0
    edge_ev, unres_sets = [], Counter()
    for q, cands, in_h in classified:
        g = any(a <= q + v and q + w < b for a, b in windows)
        p = g or any(q + w >= a and q + v < b for a, b in windows)
        if g:
            certain += 1; h_cert += int(in_h)
            for c in cands: base_hi[c] += 1
            if len(cands) == 1: lo[next(iter(cands))] += 1
            else: cert_unres += 1; unres_sets["".join(c for c in CLASSES if c in cands)] += 1
        elif p: edge += 1; edge_ev.append((q, cands))
        else: outside += 1
        if p:
            h_poss += int(in_h); poss_unres += int(len(cands) > 1)
            for c in cands: hi[c] += 1
    offsets = {v, w}
    for q, _ in edge_ev:
        for a, b in windows:
            for d in (a - q, b - q):
                if v <= d <= w: offsets.add(d)
                if v <= d - 1 <= w: offsets.add(d - 1)
    clo, chi = dict.fromkeys(CLASSES), dict.fromkeys(CLASSES)
    for d in sorted(offsets):
        dlo, dhi = dict(lo), dict(base_hi)
        for q, cands in edge_ev:
            if any(a <= q + d < b for a, b in windows):
                if len(cands) == 1: dlo[next(iter(cands))] += 1
                for c in cands: dhi[c] += 1
        for c in CLASSES:
            clo[c] = dlo[c] if clo[c] is None else min(clo[c], dlo[c])
            chi[c] = dhi[c] if chi[c] is None else max(chi[c], dhi[c])
    raw = len(classified)
    return {"raw_total": raw, "certain": certain, "edge": edge, "outside": outside, "possible": certain + edge,
            "certain_unresolved": cert_unres, "possible_unresolved": poss_unres, "certain_unresolved_sets": dict(sorted(unres_sets.items())),
            "robust": {c: [lo[c], hi[c]] for c in CLASSES}, "common_offset": {c: [clo[c], chi[c]] for c in CLASSES},
            "offsets_checked": len(offsets), "certain_fractions": _fracs(lo, cert_unres, certain),
            "helper_hits": {"certain": h_cert, "possible": h_poss},
            "closure_ok": (certain + edge + outside == raw) and (sum(lo.values()) + cert_unres == certain)}

def evaluate_run(run, rspec, use_helper=False):
    """Evaluate one run across its two compute phases and their disjoint union."""
    arm = str(run.get("arm") or "").strip().upper()
    if arm not in ("ON", "OFF"): raise ValueError(f"invalid arm {run.get('arm')!r}")
    base = {"id": run["id"], "arm": arm, "pair": run.get("pair"), "period": run.get("period"),
            "qualification": bool(run.get("qualification", False)), "trace_sha256": run.get("trace_sha256", ""), "freq": run.get("freq")}
    if run.get("unextractable") or run.get("unbounded") or run.get("events") is None:
        return {**base, "bounded": False, "full_contract": False, "incomplete_reason": run.get("incomplete_reason") or "unextractable_or_unbounded", "windows": None}
    phases = _norm_phases(run.get("phases"))
    try: v, w = recompute_offset(run.get("worker_marks"), run.get("trace_marks"))
    except ValueError as exc: return {**base, "bounded": False, "full_contract": False, "incomplete_reason": str(exc), "windows": None}
    tsha = base["trace_sha256"]
    if not isinstance(tsha, str) or not tsha: raise ValueError(f"run {base['id']!r} missing trace_sha256")
    seen, qc, qcc, reasons, classified, conflicts, stacked = set(), Counter(), Counter(), Counter(), [], 0, 0
    for ev in run["events"]:
        o, q = ev.get("ordinal"), ev.get("q")
        if not (_is_int(o) and _is_int(q)): raise ValueError(f"invalid ordinal/q in {base['id']!r}")
        if (tsha, o) in seen: raise ValueError(f"duplicate event key {(tsha, o)!r}")
        seen.add((tsha, o)); qc[q] += 1; qcc[(q, ev.get("cpu"))] += 1
        stacked += int(bool(ev.get("has_stack") or ev.get("attached_stack")))
        cands, rtag, conf, in_h = classify_event(ev, rspec, use_helper=use_helper)
        reasons[rtag] += 1; conflicts += int(conf); classified.append((q, cands, in_h))
    full = not (run.get("valid") is False or run.get("scored_valid") is False or run.get("complete_counters") is False
                or run.get("protocol_complete") is False or run.get("incomplete_counters") is True
                or run.get("incomplete") is True or bool(run.get("gates_failed")))
    p0, p1 = (phases[0][1], phases[0][2]), (phases[1][1], phases[1][2])
    wins = {"phase1": score_windows(classified, (p0,), v, w), "phase2": score_windows(classified, (p1,), v, w),
            "union": score_windows(classified, (p0, p1), v, w)}
    return {**base, "bounded": True, "full_contract": full, "offset": [v, w], "phase_names": [phases[0][0], phases[1][0]],
            "distinct_event_keys": len(seen), "duplicate_q_events": sum(n for n in qc.values() if n > 1),
            "duplicate_q_cpu_events": sum(n for n in qcc.values() if n > 1), "events_with_stack": stacked,
            "identity_conflicts": conflicts, "reasons": dict(sorted(reasons.items())), "windows": wins}

def _sum_arm(runs):
    b = [r for r in runs if r["bounded"]]
    out = {"n_runs": len(runs), "n_bounded": len(b)}
    for wn in WINS:
        lo = {c: sum(r["windows"][wn]["robust"][c][0] for r in b) for c in CLASSES}
        raw, cert, ed, os_, cu, pu = (sum(r["windows"][wn][k] for r in b) for k in ("raw_total", "certain", "edge", "outside", "certain_unresolved", "possible_unresolved"))
        out[wn] = {"raw_total": raw, "certain": cert, "edge": ed, "outside": os_, "certain_unresolved": cu, "possible_unresolved": pu,
                   "robust": {c: [lo[c], sum(r["windows"][wn]["robust"][c][1] for r in b)] for c in CLASSES},
                   "common_offset": {c: [sum(r["windows"][wn]["common_offset"][c][k] for r in b) for k in (0, 1)] for c in CLASSES},
                   "certain_fractions": _fracs(lo, cu, cert), "closure_ok": (cert + ed + os_ == raw) and (sum(lo.values()) + cu == cert)}
    return out

def _sum_pairs(pairs):
    b = [p for p in pairs if p["bounded"]]
    n = len(b)
    out = {"n_pairs": len(pairs), "n_bounded": n, "pair_ids": [p["pair"] for p in pairs]}
    for wn in WINS:
        out[wn] = {m: {c: ({"defined": False, "sum": None, "mean_exact": None, "mean": None, "wholly_positive": False} if n == 0 else
                           (lambda s0, s1: {"defined": True, "sum": [s0, s1], "mean_exact": [_fstr(s0, n), _fstr(s1, n)],
                                            "mean": [round(s0 / n, 6), round(s1 / n, 6)], "wholly_positive": s0 > 0})(
                               sum(p["contrasts"][wn][m][c][0] for p in b), sum(p["contrasts"][wn][m][c][1] for p in b)))
                       for c in CLASSES} for m in MODES}
    return out

def _run_pass(runs, rspec, use_helper=False):
    ev = [evaluate_run(r, rspec, use_helper=use_helper) for r in runs]
    qual, scored, by_p = [r for r in ev if r["qualification"]], [r for r in ev if not r["qualification"]], {}
    for r in scored:
        if not _is_int(r["pair"]): raise ValueError(f"scored run {r['id']!r} missing integer pair")
        arms = by_p.setdefault(r["pair"], {})
        if r["arm"] in arms: raise ValueError(f"duplicate arm {r['arm']!r} in pair {r['pair']!r}")
        arms[r["arm"]] = r
    pairs = []
    for pid in sorted(by_p):
        on, off = by_p[pid].get("ON"), by_p[pid].get("OFF")
        order = ("ON-first" if on and off and on["period"] == 1 and off["period"] == 2 else
                 "OFF-first" if on and off and off["period"] == 1 and on["period"] == 2 else "unknown")
        bd = bool(on and off and on["bounded"] and off["bounded"])
        ct = None if not bd else {wn: {m: {c: [on["windows"][wn][m][c][0] - off["windows"][wn][m][c][1],
                                               on["windows"][wn][m][c][1] - off["windows"][wn][m][c][0]]
                                           for c in CLASSES} for m in MODES} for wn in WINS}
        pairs.append({"pair": pid, "order": order, "on_id": on["id"] if on else None, "off_id": off["id"] if off else None,
                      "bounded": bd, "full_contract": bool(bd and on["full_contract"] and off["full_contract"]), "contrasts": ct})
    drop5 = [p for p in pairs if p["pair"] != 5 and p["full_contract"]]
    keep_ids = {p["pair"] for p in drop5}
    pack = lambda pl: {"overall": _sum_pairs(pl), "ON-first": _sum_pairs([p for p in pl if p["order"] == "ON-first"]),
                       "OFF-first": _sum_pairs([p for p in pl if p["order"] == "OFF-first"])}
    return {"qualification": qual, "scored_runs": scored, "pairs": pairs,
            "all_pairs": {**pack(pairs), "arm_totals": {a: _sum_arm([r for r in scored if r["arm"] == a]) for a in ("ON", "OFF")}},
            "full_pairs_drop_p5": {**pack(drop5), "dropped_pairs": [p["pair"] for p in pairs if p not in drop5],
                                   "arm_totals": {a: _sum_arm([r for r in scored if r["arm"] == a and r["pair"] in keep_ids]) for a in ("ON", "OFF")}}}

def analyze(package):
    """Analyze a privacy-filtered WP-0061 stream package."""
    rspec = _parse_ranges(package.get("ranges"))
    res = {"schema": "wp-0061-gemini-v1", "ranges_qualified": rspec["qualified"], "leaf_range_count": len(rspec["leaf"]),
           "helper_range_count": len(rspec["helper"]), "primary": _run_pass(package.get("runs") or [], rspec, False)}
    if rspec["helper"]: res["helper_sensitivity"] = _run_pass(package.get("runs") or [], rspec, True)
    return res

def main(argv=None):
    ap = argparse.ArgumentParser(description="WP-0061 independent base-IP count constructor.")
    ap.add_argument("input_path"); ap.add_argument("-o", "--output")
    args = ap.parse_args(argv); p = Path(args.input_path)
    raw = gzip.decompress(p.read_bytes()).decode("utf-8") if p.suffix == ".gz" else p.read_text(encoding="utf-8")
    text = json.dumps(analyze(json.loads(raw)), sort_keys=True, indent=2) + "\n"
    Path(args.output).write_text(text, encoding="utf-8") if args.output else print(text, end="")

if __name__ == "__main__":
    main()
