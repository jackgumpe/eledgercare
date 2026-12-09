"""Independent verification suite for WP-0061 base-IP constructor."""
from fractions import Fraction
from itertools import product
import argparse, gzip, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import constructor as C  # noqa: E402

GUID = "44294cbd-55e8-cd67-b3d5-6b689f03152d"
RANGES = {"leaf": [[1000, 1050], [1100, 1120]], "helper": [[1050, 1080]], "pdb_guid": GUID, "pdb_age": 1}

def _marks(v, w, base=0):
    wm = [[0, base + v - 3, base + w + 4], [1, base + v, base + w + 2], [2, base + v - 1, base + w], [3, base + v - 2, base + w + 5]]
    return wm, [[i, base] for i in range(4)]

def _ev(ordinal, q, **kw):
    d = {"ordinal": ordinal, "q": q, "cpu": kw.pop("cpu", 0), "version": 2, "rva": None,
         "module": None, "mode": "unknown", "identity": "missing", "reason": ""}
    d.update(kw); return d

def _run(rid, arm, pair, period, v, w, events, phases=None, qual=False, base=0, **extra):
    wm, tm = _marks(v, w, base)
    return {"id": rid, "arm": arm, "pair": pair, "period": period, "qualification": qual, "trace_sha256": f"sha-{rid}",
            "freq": 10_000_000, "worker_marks": wm, "trace_marks": tm,
            "phases": phases or [["compute1", base + 100, base + 110], ["compute2", base + 120, base + 130]], "events": events, **extra}

def test_handoff_and_oracle():
    """Handoff p.4 worked example + brute-force Eq. (1)-(3) & common-offset oracle + wide-gap/large-bracket checks."""
    c_ev = lambda o, q: _ev(o, q, mode="user", identity="exact", module="ntdll", rva=1010)
    k_ev = lambda o, q: _ev(o, q, mode="kernel", identity="kernel_image", module="ntoskrnl", rva=4096)
    u_ev = lambda o, q: _ev(o, q, mode="user", identity="user_only")
    on_evs = [c_ev(1, 102), k_ev(2, 108), c_ev(3, 109), k_ev(4, 111), u_ev(5, 121), u_ev(6, 125), c_ev(7, 132)]
    pkg = {"ranges": RANGES, "runs": [_run("on1", "ON", 1, 1, -2, 1, on_evs), _run("off1", "OFF", 1, 2, -2, 1, [c_ev(1, 103), c_ev(2, 104), c_ev(3, 109)])]}
    out = C.analyze(pkg)["primary"]
    u = out["scored_runs"][0]["windows"]["union"]
    assert (u["certain"], u["edge"], u["outside"], u["closure_ok"], u["certain_unresolved"]) == (3, 3, 1, True, 1)
    assert u["robust"] == {"C": [1, 4], "H": [0, 2], "K": [1, 2]} and out["pairs"][0]["contrasts"]["union"]["robust"]["C"] == [-2, 2]
    assert u["certain_fractions"] == {"defined": True, "denominator": 3, "C": "1/3", "H": "0/1", "K": "1/3", "unresolved": "1/3"}
    # Event-order invariance check.
    pkg_rev = {"ranges": RANGES, "runs": [_run("on1", "ON", 1, 1, -2, 1, list(reversed(on_evs))), pkg["runs"][1]]}
    assert C.analyze(pkg_rev) == C.analyze(pkg)
    # Brute-force oracle across wide brackets spanning a 3-tick gap (union no-double-count + strict common-offset tightening).
    wins = ((100, 110), (113, 122))
    cl = [(98, frozenset(("C",)), False), (99, frozenset(("C",)), False), (108, frozenset(("C",)), False), (109, frozenset(("C",)), False),
          (110, frozenset(("C", "H")), False), (120, frozenset(("K",)), False), (121, frozenset(("C", "H", "K")), False)]
    saw_lo = saw_hi = saw_gap = False
    for v, w in product(range(-4, 5), repeat=2):
        if v > w: continue
        res = C.score_windows(cl, wins, v, w)
        assert res["closure_ok"]
        saw_gap |= res["possible"] < C.score_windows(cl, (wins[0],), v, w)["possible"] + C.score_windows(cl, (wins[1],), v, w)["possible"]
        for c in C.CLASSES:
            dlo = [sum(1 for q, cs, _ in cl if cs == {c} and any(a <= q + d < b for a, b in wins)) for d in range(v, w + 1)]
            dhi = [sum(1 for q, cs, _ in cl if c in cs and any(a <= q + d < b for a, b in wins)) for d in range(v, w + 1)]
            assert res["common_offset"][c] == [min(dlo), max(dhi)] and res["robust"][c][0] <= min(dlo) <= max(dhi) <= res["robust"][c][1]
            saw_lo |= min(dlo) > res["robust"][c][0]; saw_hi |= max(dhi) < res["robust"][c][1]
    assert saw_lo and saw_hi and saw_gap
    # Large-bracket efficiency check (2e9 tick width, evaluated via endpoints + change/preceding ticks only).
    big = C.score_windows([(100, frozenset(("C",)), False), (109, frozenset(("C",)), False)], ((100, 110),), -10**9, 10**9)
    assert big["common_offset"]["C"] == [0, 2] and big["offsets_checked"] <= 10
    return {"handoff_union_robust": u["robust"], "handoff_contrast_C": [-2, 2], "oracle_tightening_verified": True}

def test_edge_cases():
    """Duplicate timestamps, symbol-end, ambiguous/conflict, null, missing PDB, OFF no-stack, high-bit, no-sample."""
    rs = C._parse_ranges(RANGES)
    for rva, ep, eh in [(999, {"H"}, {"H"}), (1000, {"C"}, {"C"}), (1049, {"C"}, {"C"}), (1050, {"H"}, {"C"}), (1079, {"H"}, {"C"}),
                        (1080, {"H"}, {"H"}), (1100, {"C"}, {"C"}), (1119, {"C"}, {"C"}), (1120, {"H"}, {"H"}), (0, {"H"}, {"H"})]:
        ev = _ev(1, 105, mode="user", identity="exact", module="ntdll", rva=rva, pdb_guid="{" + GUID.upper() + "}")
        assert set(C.classify_event(ev, rs, False)[0]) == ep and set(C.classify_event(ev, rs, True)[0]) == eh
    assert set(C.classify_event(_ev(1, 105, mode="user", identity="exact", module="python312", rva=50, pdb_guid="other", reason="missing_pdb"), rs)[0]) == {"H"}
    assert set(C.classify_event(_ev(1, 105, mode="user", identity="user_only"), rs)[0]) == {"C", "H"}
    assert set(C.classify_event(_ev(1, 105, mode="kernel", identity="kernel_image", module="ntoskrnl", rva=4096), rs)[0]) == {"K"}
    for amb in [_ev(1, 105, mode="user", identity="exact", module="ambiguous", rva=10),
                _ev(1, 105, mode="user", identity="exact", module=["ntdll", "other"], rva=1010),
                _ev(1, 105, mode="user", identity="exact", module="ntdll", rva=1010, reason="ambiguous_image")]:
        assert set(C.classify_event(amb, rs)[0]) == {"C", "H"}
    for all3 in [_ev(1, 105, mode="kernel", identity="missing"), _ev(1, 105, mode="unknown", identity="missing"),
                 _ev(1, 105, mode="user", identity="exact", module="ntdll", rva=1010, null_pointer=True),
                 _ev(1, 105, mode="unknown", identity="missing", reason="null_pointer"), _ev(1, 105, mode="kernel", identity="user_only"),
                 _ev(1, 105, mode="user", identity="kernel_image", module="ntoskrnl"), _ev(1, 105, mode="kernel", identity="exact", module="ntdll", rva=1010),
                 _ev(1, 105, mode="unknown", identity="exact", module="python312", rva=10), _ev(1, 105, mode="unknown", identity="user_only"),
                 _ev(1, 105, mode="kernel", identity="kernel_image", module="ntdll"), _ev(1, 105, mode="kernel", identity="kernel_image", module="ambiguous")]:
        assert set(C.classify_event(all3, rs)[0]) == {"C", "H", "K"}
    for rs_bad in (C._parse_ranges({"leaf": [[1000, 1050]], "pdb_guid": None}), C._parse_ranges({"leaf": [], "pdb_guid": GUID})):
        assert set(C.classify_event(_ev(1, 105, mode="user", identity="exact", module="ntdll", rva=1010), rs_bad)[0]) == {"C", "H"}
        assert set(C.classify_event(_ev(1, 105, mode="user", identity="exact", module="python312", rva=50), rs_bad)[0]) == {"H"}
        assert set(C.classify_event(_ev(1, 105, mode="kernel", identity="kernel_image", module="ntoskrnl", rva=10), rs_bad)[0]) == {"K"}
    assert set(C.classify_event(_ev(1, 105, mode="user", identity="exact", module="ntdll", rva=1010, pdb_guid="deadbeef"), rs)[0]) == {"C", "H"}
    assert set(C.classify_event(_ev(1, 105, mode="user", identity="exact", module="ntdll", rva=1010, pdb_guid=None), rs)[0]) == {"C", "H"}
    dup = C.evaluate_run(_run("off-dup", "OFF", 1, 1, 0, 0, [_ev(10, 105, cpu=3, mode="user", identity="exact", module="ntdll", rva=1010, has_stack=False),
                                                             _ev(11, 105, cpu=3, mode="user", identity="exact", module="ntdll", rva=1050, has_stack=False)]), rs)
    assert (dup["distinct_event_keys"], dup["duplicate_q_cpu_events"], dup["events_with_stack"]) == (2, 2, 0)
    assert dup["windows"]["union"]["robust"] == {"C": [1, 1], "H": [1, 1], "K": [0, 0]}
    for fn in (lambda: C.evaluate_run(_run("bd", "ON", 1, 1, 0, 0, [_ev(7, 105), _ev(7, 106)]), rs),
               lambda: C._norm_phases([["compute1", 100, 110], ["compute2", 110, 120]]),
               lambda: C.recompute_offset([[0, 10, 11], [1, 20, 21], [2, 10, 11], [3, 10, 11]], [[0, 0], [1, 0], [2, 0], [3, 0]])):
        try: fn(); raise AssertionError("expected ValueError")
        except ValueError: pass
    assert C.evaluate_run(_run("empty", "OFF", 1, 2, -1, 1, []), rs)["windows"]["union"]["certain_fractions"]["defined"] is False
    out_only = C.evaluate_run(_run("out", "OFF", 1, 2, 0, 0, [_ev(1, 110, mode="user", identity="exact", module="ntdll", rva=1010)]), rs)
    assert out_only["windows"]["union"]["outside"] == 1 and out_only["windows"]["union"]["certain_fractions"]["defined"] is False
    bad_m = _run("bad-mark", "ON", 2, 1, 0, 0, [_ev(1, 105)]); bad_m["worker_marks"][0] = [0, 50, 51]
    assert (C.evaluate_run(bad_m, rs)["bounded"], C.evaluate_run(bad_m, rs)["windows"]) == (False, None)
    return {"edge_cases_passed": True, "dup_run_union": dup["windows"]["union"]["robust"]}

def test_full_18_run_cli(seal_dir=None):
    """End-to-end 18-run package (2 qual + 8 pairs matching WP-0060 schedule, p05-1 incomplete) via CLI."""
    sched = [(1, 1, 2), (2, 1, 2), (3, 2, 1), (4, 2, 1), (5, 1, 2), (6, 2, 1), (7, 1, 2), (8, 2, 1)]
    b0 = 975_722_000_000
    mk_ph = lambda b: [["compute1", b + 100, b + 200], ["sleep1", b + 200, b + 400], ["compute2", b + 400, b + 500], ["sleep2", b + 500, b + 700]]
    runs = [_run("qv2-on", "ON", None, None, -2, 1, [_ev(1, b0 + 120, mode="user", identity="exact", module="ntdll", rva=1010, has_stack=True)], mk_ph(b0), qual=True, base=b0),
            _run("qv2-off", "OFF", None, None, -2, 1, [_ev(1, b0 + 120, mode="user", identity="exact", module="ntdll", rva=1010, has_stack=False)], mk_ph(b0), qual=True, base=b0)]
    for pair, on_p, off_p in sched:
        b = b0 + pair * 10_000
        on_evs = [_ev(1, b + 120, cpu=1, mode="user", identity="exact", module="ntdll", rva=1010, has_stack=True),
                  _ev(2, b + 120, cpu=1, mode="user", identity="exact", module="ntdll", rva=1050, has_stack=True),
                  _ev(3, b + 199, cpu=2, mode="user", identity="exact", module="ntdll", rva=1105, has_stack=True),
                  _ev(4, b + 420, cpu=2, mode="kernel", identity="kernel_image", module="ntoskrnl", rva=8192, has_stack=True),
                  _ev(5, b + 450, cpu=3, mode="user", identity="user_only", has_stack=True),
                  _ev(6, b + 460, cpu=3, mode="unknown", identity="missing", reason="null_pointer", has_stack=False)]
        if pair in (3, 4, 6, 8): on_evs.append(_ev(7, b + 430, cpu=0, mode="user", identity="exact", module="ntdll", rva=1020, has_stack=True))
        if pair == 1: on_evs.append(_ev(8, b + 101, cpu=2, mode="user", identity="exact", module="ntdll", rva=1105, has_stack=True))  # pairs w/ b+199 to tighten common_offset L_C
        off_evs = [] if pair == 7 else [_ev(1, b + 130, cpu=0, mode="user", identity="exact", module="ntdll", rva=1015, has_stack=False),
                                        _ev(2, b + 440, cpu=0, mode="user", identity="exact", module="python312", rva=300, has_stack=False)]
        runs.append(_run(f"p0{pair}-{on_p}", "ON", pair, on_p, -2, 1, on_evs, mk_ph(b), base=b, valid=(pair != 5)))
        runs.append(_run(f"p0{pair}-{off_p}", "OFF", pair, off_p, -2, 1, off_evs, mk_ph(b), base=b))
    pkg = {"ranges": RANGES, "runs": runs}
    with tempfile.TemporaryDirectory() as td:
        in_p, gz_p, out_p, out_gz = Path(td) / "pkg.json", Path(td) / "pkg.json.gz", Path(td) / "out.json", Path(td) / "out_gz.json"
        raw_j = json.dumps(pkg, sort_keys=True)
        in_p.write_text(raw_j, encoding="utf-8"); gz_p.write_bytes(gzip.compress(raw_j.encode("utf-8")))
        subprocess.run([sys.executable, "-I", "-B", str(HERE / "constructor.py"), str(in_p), "-o", str(out_p)], check=True)
        subprocess.run([sys.executable, "-I", "-B", str(HERE / "constructor.py"), str(gz_p), "-o", str(out_gz)], check=True)
        assert out_p.read_bytes() == out_gz.read_bytes()
        res = json.loads(out_p.read_text(encoding="utf-8"))
    pr = res["primary"]
    assert len(pr["qualification"]) == 2 and len(pr["scored_runs"]) == 16 and len(pr["pairs"]) == 8
    assert pr["all_pairs"]["ON-first"]["pair_ids"] == [1, 2, 5, 7] and pr["all_pairs"]["OFF-first"]["pair_ids"] == [3, 4, 6, 8]
    assert pr["full_pairs_drop_p5"]["dropped_pairs"] == [5] and pr["full_pairs_drop_p5"]["ON-first"]["pair_ids"] == [1, 2, 7]
    for r in pr["qualification"] + pr["scored_runs"]:
        for wn in C.WINS:
            w = r["windows"][wn]; assert w["closure_ok"]
            if w["certain"] > 0: assert sum(Fraction(w["certain_fractions"][k]) for k in ("C", "H", "K", "unresolved")) == 1
    assert res["helper_sensitivity"]["all_pairs"]["overall"]["union"]["robust"]["C"]["sum"][0] > pr["all_pairs"]["overall"]["union"]["robust"]["C"]["sum"][0]
    p1_u = pr["pairs"][0]["contrasts"]["union"]
    assert p1_u["common_offset"]["C"][0] > p1_u["robust"]["C"][0]
    if seal_dir:
        sd = Path(seal_dir); sd.mkdir(parents=True, exist_ok=True)
        (sd / "sealed-synthetic-package.json").write_text(json.dumps(pkg, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        (sd / "sealed-expected-output.json").write_text(json.dumps(res, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return res

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seal-dir")
    s1, s2 = test_handoff_and_oracle(), test_edge_cases()
    res = test_full_18_run_cli(ap.parse_args(argv).seal_dir)
    print(json.dumps({"status": "ok", "handoff_oracle": s1, "edge_cases": s2,
                      "all8_union_robust_C": res["primary"]["all_pairs"]["overall"]["union"]["robust"]["C"],
                      "drop5_union_robust_C": res["primary"]["full_pairs_drop_p5"]["overall"]["union"]["robust"]["C"],
                      "helper_all8_union_robust_C": res["helper_sensitivity"]["all_pairs"]["overall"]["union"]["robust"]["C"]}, sort_keys=True))

if __name__ == "__main__":
    main()
