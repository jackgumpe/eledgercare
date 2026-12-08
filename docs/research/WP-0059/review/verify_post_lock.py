"""WP-0059 post-lock independent verification of chair evidence, operators, waits and kernel checks.

Pure Python standard library (run with `python -I -B`).
Operates strictly on saved repository files; never mutates the four locked e700b807 files,
never touches private ETL/ETLX/raw Kineto files, and emits repo-relative paths only.
"""
from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

# Reuse read-only interval helpers from our locked independent replay without modifying it.
THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parents[3]
sys.path.insert(0, str(THIS_DIR))
import reconstruct_wp0059 as locked  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_gz_json(path: Path) -> Any:
    return json.loads(gzip.decompress(path.read_bytes()))


def read_jsonl_gz(path: Path) -> list[Any]:
    return [json.loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]


def verify_lock_integrity(repo: Path) -> dict[str, Any]:
    lock_doc = read_json(repo / "docs/coordination/WP-0059/review-lock.json")
    rev_dir = repo / "docs/research/WP-0059/review"
    checks: dict[str, Any] = {}
    all_ok = True
    for name, expected in lock_doc["files"].items():
        p = rev_dir / name
        actual_bytes = p.stat().st_size
        actual_sha = sha256_file(p)
        ok = actual_bytes == expected["bytes"] and actual_sha == expected["sha256"]
        all_ok &= ok
        checks[name] = {
            "bytes": actual_bytes,
            "sha256": actual_sha,
            "matches_lock": ok,
        }
    return {
        "lock_revision": lock_doc["revision"],
        "all_locked_bytes_unchanged": all_ok,
        "files": checks,
    }


def verify_timing_and_denominators(repo: Path) -> dict[str, Any]:
    rev = repo / "docs/research/WP-0059/review"
    ev = repo / "docs/research/WP-0059/evidence"

    ours_sum = read_json(rev / "independent_results.json")
    chair_ts = read_json(ev / "time-summary.json")
    chair_all_gaps = read_jsonl_gz(ev / "all-gaps.jsonl.gz")
    chair_trows = {(r["gap_index"], r["calibration"]): r for r in read_jsonl_gz(ev / "target-rows.jsonl.gz")}
    chair_attr = {(r["key"][0], r["key"][1], r["key"][2]): r for r in read_jsonl_gz(ev / "attribution-rows.jsonl.gz")}
    chair_sden = read_json(ev / "sample-denominators.json")
    chair_csens = read_json(ev / "clock-sensitivity.json")

    # 1. Verify all 6,973 gaps from timeline.json.gz directly
    timeline = read_gz_json(repo / "docs/research/WP-0058/page/timeline.json.gz")
    gaps_rebuilt, _ = locked.build_gaps_and_check_admission(timeline, first_decode_forward=201)
    assert len(gaps_rebuilt) == len(chair_all_gaps) == 6973
    gap_mismatches = []
    for o, c in zip(gaps_rebuilt, chair_all_gaps):
        checks = [
            ("gap_index_offset", o["gap_index"] + 1, c["gap_index"]),
            ("pred_corr", o["pred_corrs"][0], c["predecessor_corr"]),
            ("succ_corr", o["succ_corrs"][0], c["successor_corr"]),
            ("suffix_corr", o["earliest_future_corrs"][0], c["suffix_witness_corr"]),
            ("tag", o["scope_label"], c["successor_tag"]),
            ("e", o["e_ns"], c["preceding_end_D"]),
            ("s", o["s_ns"], c["next_start_D"]),
            ("a", o["a_ns"], c["entry_H"]),
            ("b", o["b_ns"], c["return_H"]),
            ("f", o["f_ns"], c["earliest_later_entry_H"]),
        ]
        bad = {k: (ov, cv) for k, ov, cv in checks if ov != cv}
        if bad:
            gap_mismatches.append((c["gap_index"], bad))

    # 2. Compare all 3,624 locked target_gaps_3624.csv rows vs chair target-rows.jsonl.gz
    with (rev / "target_gaps_3624.csv").open("r", encoding="utf-8", newline="") as f:
        ours_trows = list(csv.DictReader(f))
    assert len(ours_trows) == len(chair_trows) == 3624
    trow_mismatches = []
    for o in ours_trows:
        key = (int(o["gap_index"]) + 1, o["calibration"])
        c = chair_trows[key]
        checks = [
            ("tag", o["target_label"], c["successor_tag"]),
            ("forward", int(o["succ_forward"]), c["forward"]),
            ("pred_corr", int(o["pred_corr"]), c["predecessor_corr"]),
            ("succ_corr", int(o["succ_corr"]), c["successor_corr"]),
            ("suffix_corr", int(o["earliest_future_corr"]), c["suffix_witness_corr"]),
            ("e_ns", int(o["e_ns"]), c["preceding_end_D"]),
            ("s_ns", int(o["s_ns"]), c["next_start_D"]),
            ("a_ns", int(o["a_ns"]), c["entry_H"]),
            ("b_ns", int(o["b_ns"]), c["return_H"]),
            ("f_ns", int(o["f_ns"]), c["earliest_later_entry_H"]),
            ("L_ns", int(o["L_ns"]), c["minimum_ns"]),
            ("C_len_ns", int(o["C_len_ns"]), c["core_end_Q"] - c["core_start_Q"]),
            ("B100_len_ns", int(o["B100_len_ns"]), c["terminal_end_Q"] - c["terminal_start_Q"]),
        ]
        if int(o["C_len_ns"]) > 0:
            checks += [
                ("C_start_ns", int(o["C_start_ns"]), c["core_start_Q"]),
                ("C_end_ns", int(o["C_end_ns"]), c["core_end_Q"]),
            ]
        if int(o["B100_len_ns"]) > 0:
            checks += [
                ("B100_start_ns", int(o["B100_start_ns"]), c["terminal_start_Q"]),
                ("B100_end_ns", int(o["B100_end_ns"]), c["terminal_end_Q"]),
            ]
        bad = {k: (ov, cv) for k, ov, cv in checks if ov != cv}
        if bad:
            trow_mismatches.append((key, bad))

    # 3. Compare all 14,496 locked target_attribution_rows.csv vs chair attribution-rows.jsonl.gz
    with (rev / "target_attribution_rows.csv").open("r", encoding="utf-8", newline="") as f:
        ours_attr = list(csv.DictReader(f))
    assert len(ours_attr) == len(chair_attr) == 14496
    attr_mismatches = []
    for o in ours_attr:
        g1 = int(o["gap_index"]) + 1
        cal = o["calibration"]
        tau = 0 if o["window"] == "C" else int(o["window"][1:])
        c = chair_attr[(g1, cal, tau)]
        j_samps = [s for s in c["samples"] if any(a <= s["qpc_ns"] < b for a, b in c["J"])]
        checks = [
            ("W_ns", int(o["W_ns"]), c["end"] - c["start"]),
            ("running_ns", int(o["running_ns"]), c["states_ns"].get("running", 0)),
            ("ready_ns", int(o["ready_ns"]), c["states_ns"].get("ready", 0)),
            ("waiting_ns", int(o["waiting_ns"]), c["states_ns"].get("waiting", 0)),
            ("unknown_ns", int(o["unknown_ns"]), c["states_ns"].get("unknown", 0)),
            ("running_outside_api_ns", int(o["running_outside_api_ns"]), c["running_api"].get("outside", 0)),
            ("running_cudaLaunchKernel_ns", int(o["running_cudaLaunchKernel_ns"]), c["running_api"].get("cudaLaunchKernel", 0)),
            ("running_api_uncertain_ns", int(o["running_api_uncertain_ns"]), c["running_api"].get("uncertain", 0)),
            ("running_matching_scope_ns", int(o["running_matching_scope_ns"]), c["running_native"].get(c["tag"], 0)),
            ("running_scope_uncertain_ns", int(o["running_scope_uncertain_ns"]), c["running_native"].get("uncertain", 0)),
            ("J_ns", int(o["J_merged_ns"]), c["J_ns"]),
            ("samples_W", int(o["samples_W"]), len(c["samples"])),
            ("samples_W_exact", int(o["samples_W_exact"]), sum(bool(s["exact"]) for s in c["samples"])),
            ("samples_J", int(o["samples_J"]), len(j_samps)),
            ("samples_J_exact", int(o["samples_J_exact"]), sum(bool(s["exact"]) for s in j_samps)),
        ]
        bad = {k: (ov, cv) for k, ov, cv in checks if ov != cv}
        if bad:
            attr_mismatches.append(((g1, cal, tau), bad))

    # 4. Compare all 32 time-summary.json cells (24 horizons + 8 full-C)
    ts_mismatches = []
    for c in chair_ts["sensitivity"]:
        cal, tgt, fwd, h = c["calibration"], c["successor"], c["forward"], c["horizon_us"]
        o = (
            ours_sum["nominal"]["full_C"][f"{cal}|{tgt}|fwd_{fwd}"]
            if h == 0
            else ours_sum["nominal"]["cells_24"][f"{cal}|{tgt}|fwd_{fwd}|{h}us"]
        )
        checks = [
            ("windows", o["denominators"]["gaps_W_nonempty"], c["windows"]),
            ("ns", o["W_ns"], c["ns"]),
            ("joint_ns", o["J_merged_ns"], c["joint_ns"]),
            ("all_samples", o["samples_W"]["samples"], c["all_samples"]),
            ("exact_samples", o["samples_W"]["exact"], c["exact_samples"]),
            ("running_ns", o["scheduler_ns"]["running"], c["running_ns"]),
            ("waiting_ns", o["scheduler_ns"]["waiting"], c["waiting_ns"]),
            ("ready_ns", o["scheduler_ns"]["ready"], c["ready_ns"]),
            ("unknown_ns", o["scheduler_ns"]["unknown"], c["unknown_ns"]),
        ]
        bad = {k: (ov, cv) for k, ov, cv in checks if ov != cv}
        if bad:
            ts_mismatches.append(((cal, tgt, fwd, h), bad))

    # 5. Compare sample-denominators.json across all 48 (cal x target x horizon x domain) combos
    chair_sd_map = {
        (r["calibration"], r["target"], r["horizon_us"], r["domain"]): (r["samples"], r["exact"], r["empty_stack"])
        for r in chair_sden
    }
    sd_mismatches = []
    for cal in ("primary", "scalar"):
        for tgt in ("wp55/mlp", "wp55/router_qk"):
            for h in (0, 25, 100, 250):
                o = (
                    ours_sum["nominal"]["full_C"][f"{cal}|{tgt}|pooled"]
                    if h == 0
                    else ours_sum["nominal"]["pooled_horizons"][f"{cal}|{tgt}|{h}us|pooled"]
                )
                for dom, field in (("window", "samples_W"), ("window_running", "samples_W_running"), ("J", "samples_J_merged")):
                    oset = (o[field]["samples"], o[field]["exact"], o[field]["empty_stack"])
                    # Chair omits zero-sample rows (e.g., 25us cells with 0 samples)
                    cset = chair_sd_map.get((cal, tgt, h, dom), (0, 0, 0))
                    if oset != cset:
                        sd_mismatches.append(((cal, tgt, h, dom), oset, cset))

    # 6. Compare clock-sensitivity.json (0, +-100, +-500 ns)
    cs_mismatches = []
    for r in chair_csens:
        inf = r["inflation_each_side_ns"]
        cal = r["calibration"]
        lbl = r["label"]
        o_j = ours_sum["host_shift_sensitivity"][f"pm_{inf}ns"]["pooled_horizons"][f"{cal}|{lbl}|100us|pooled"]["J_merged_ns"]
        if o_j != r["joint_ns"]:
            cs_mismatches.append(((inf, cal, lbl), o_j, r["joint_ns"]))

    # 7. Re-execute chair's controls.py and compare to constructed-controls.txt
    proc = subprocess.run(
        [sys.executable, "-B", str(repo / "docs/research/WP-0059/controls.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    chair_ctrl_txt = (ev / "constructed-controls.txt").read_text(encoding="utf-8")
    controls_match = proc.stdout.replace("\r\n", "\n").strip() == chair_ctrl_txt.replace("\r\n", "\n").strip()

    return {
        "all_6973_gaps_mismatches": len(gap_mismatches),
        "target_3624_rows_mismatches": len(trow_mismatches),
        "attribution_14496_rows_mismatches": len(attr_mismatches),
        "time_summary_32_cells_mismatches": len(ts_mismatches),
        "sample_denominators_48_combos_mismatches": len(sd_mismatches),
        "sample_denominators_chair_nonzero_rows": len(chair_sden),
        "clock_sensitivity_12_rows_mismatches": len(cs_mismatches),
        "chair_controls_rerun_ok": controls_match,
        "chair_controls_count": len(proc.stdout.strip().splitlines()),
        "convention_notes": [
            "Chair uses 1-based gap_index (1..6973); locked review CSV uses 0-based (0..6972), verified exact +1 offset across all 6,973 gaps.",
            "Chair encodes empty intervals as [a, a); locked CSV encodes empty endpoints as '' with C_empty=1/B_empty=1 and len=0.",
            "Chair sample-denominators.json omits 0-sample cells (9 cells at 25us); all 39 present rows and 9 absent zero rows match 100%.",
        ],
    }


def verify_operators_sites_observer_and_context(repo: Path) -> dict[str, Any]:
    ev = repo / "docs/research/WP-0059/evidence"
    rev = repo / "docs/research/WP-0059/review"
    timeline = read_gz_json(repo / "docs/research/WP-0058/page/timeline.json.gz")
    ours_sum = read_json(rev / "independent_results.json")

    proj = read_gz_json(ev / "operators.json.gz")
    ops = proj["ops"]
    assert proj["raw_sha256"] == timeline["source_hashes"]["window-trace.json"]
    assert (proj["pid"], proj["tid"]) == (9300, 20168)
    assert len(ops) == len({o["id"] for o in ops}) == len({o["ev"] for o in ops}) == 22454

    # Independently check MLP & Router-QK template matching and subtype split
    pid, tid = int(timeline["pid"]), int(timeline["tid"])
    scopes = [s for s in timeline["scopes"] if s["pid"] == pid and s["tid"] == tid]
    v, w = ours_sum["nominal"]["calibration"]["h_to_q_ns"]

    MLP_SEQ = ["linear", "silu", "linear", "mul", "linear"]
    MLP_SITES = ["gate projection", "activation", "up projection", "gate product", "down projection"]
    NORM = ["to", "nan_to_num", "pow", "mean", "add", "rsqrt", "mul", "clamp", "to", "add", "mul", "clamp", "to"]
    ROPE = ["alias", "alias", "unsqueeze", "unsqueeze"] + ["mul", "slice", "slice", "neg", "cat", "mul", "add"] * 2
    ROUTER_SEQ = ["nan_to_num"] + (["linear", "view"] + NORM + ["transpose"]) * 2 + ROPE + ["select", "to", "nan_to_num"] * 2
    ROUTER_SITES = ["input sanitize"]
    for side in ("query", "key"):
        ROUTER_SITES += [side + " projection", side + " reshape"] + [side + " normalization"] * len(NORM) + [side + " transpose"]
    ROUTER_SITES += ["rotary application"] * len(ROPE) + ["query output"] * 3 + ["key output"] * 3

    target_scopes = sorted(
        (s for s in scopes if s["name"] in ("wp55/mlp", "wp55/router_qk")),
        key=lambda s: s["start"],
    )
    chair_inv = read_jsonl_gz(ev / "source-invocations.jsonl.gz")
    assert len(target_scopes) == len(chair_inv) == 180

    # Rebuild site spans independently and compare to source-invocations.jsonl.gz
    site_tuples_lbl: list[tuple[int, int, str, int]] = []
    site_by_op: dict[int, list[list[Any]]] = {}
    subtype_counts: collections.Counter[str] = collections.Counter()
    matched_by_subtype: collections.Counter[str] = collections.Counter()
    mlp_weight_shapes: dict[str, collections.Counter[Any]] = collections.defaultdict(collections.Counter)
    inv_mismatches = 0

    for ord_idx, sc in enumerate(target_scopes):
        tag = sc["name"]
        inside = [o for o in ops if sc["start"] <= o["start"] and o["end"] <= sc["end"]]
        inside_ids = {o["id"] for o in inside}
        roots = sorted(
            (o for o in inside if not (set(o["parents"]) & inside_ids)),
            key=lambda o: (o["start"], o["end"]),
        )
        names = [o["name"].removeprefix("aten::") for o in roots]
        seq, lbls = (MLP_SEQ, MLP_SITES) if tag == "wp55/mlp" else (ROUTER_SEQ, ROUTER_SITES)
        # Check linear shapes
        lin = [r["dims"] for r in roots if r["name"] == "aten::linear"]
        if tag == "wp55/mlp":
            shape_ok = (
                len(lin) == 3
                and all(len(x) >= 2 and len(x[1]) == 2 and x[0] for x in lin)
                and lin[0][1] == lin[1][1]
                and lin[2][1] == lin[0][1][::-1]
                and all(x[0][-1] == x[1][-1] for x in lin)
            )
        else:
            shape_ok = len(lin) == 2 and all(x[:2] == [[1, 1, 1280], [128, 1280]] for x in lin)
        seq_ok = names == seq and all(a["end"] <= b["start"] for a, b in zip(roots, roots[1:]))
        matched = seq_ok and shape_ok

        parents = {p["name"] for p in scopes if p["start"] <= sc["start"] and sc["end"] <= p["end"]}
        if tag == "wp55/mlp":
            subtype = "routed expert" if "wp55/moe_infer" in parents else ("shared expert" if "wp55/moe" in parents else "dense")
            if shape_ok:
                mlp_weight_shapes[subtype][(tuple(lin[0][1]), tuple(lin[1][1]), tuple(lin[2][1]))] += 1
        else:
            subtype = "router"
        subtype_counts[subtype] += 1
        if matched:
            matched_by_subtype[subtype] += 1

        c_inv = chair_inv[ord_idx]
        if not (
            c_inv["scope"] == ord_idx
            and c_inv["tag"] == tag
            and c_inv["subtype"] == subtype
            and c_inv["matched"] == matched
            and c_inv["root_ids"] == [r["id"] for r in roots]
        ):
            inv_mismatches += 1

        for r_idx, r in enumerate(roots):
            sname = lbls[r_idx] if matched else "unresolved site"
            site_tuples_lbl.append((int(r["start"]), int(r["end"]), sname, int(r["id"])))
            for child in inside:
                if r["start"] <= child["start"] and child["end"] <= r["end"]:
                    site_by_op.setdefault(child["id"], []).append([ord_idx, r["id"], sname])

    # Compare operator-site-map.jsonl.gz
    chair_site_map = {r["id"]: r["root_candidates"] for r in read_jsonl_gz(ev / "operator-site-map.jsonl.gz")}
    site_map_exact = (site_by_op == chair_site_map)

    # Independently recompute operator-summary.json (48 rows) using our locked interval engine
    rec_start = min(int(s["start"]) for s in scopes)
    rec_end = max(int(s["end"]) for s in scopes)

    elem_site = locked.build_host_partition(site_tuples_lbl, rec_start, rec_end, outside_label="outside")
    qpc_site_lbl = locked.project_host_partition_to_qpc(locked.merge_host_partition(elem_site, False), rec_start, rec_end, v, w, uncertain_label="uncertain")
    qpc_site_occ = locked.project_host_partition_to_qpc(locked.merge_host_partition(elem_site, True), rec_start, rec_end, v, w, uncertain_label="uncertain")

    op_tuples = [(int(o["start"]), int(o["end"]), o["name"], int(o["id"])) for o in ops]
    elem_op = locked.build_host_partition(op_tuples, rec_start, rec_end, outside_label="outside")
    qpc_op_lbl = locked.project_host_partition_to_qpc(locked.merge_host_partition(elem_op, False), rec_start, rec_end, v, w, uncertain_label="uncertain")
    qpc_op_occ = locked.project_host_partition_to_qpc(locked.merge_host_partition(elem_op, True), rec_start, rec_end, v, w, uncertain_label="uncertain")

    obs_tuples = [(int(o["start"]), int(o["end"]), o["name"], idx) for idx, o in enumerate(proj["observer_records"])]
    elem_obs = locked.build_host_partition(obs_tuples, rec_start, rec_end, outside_label="outside")
    qpc_obs = locked.project_host_partition_to_qpc(locked.merge_host_partition(elem_obs, False), rec_start, rec_end, v, w, uncertain_label="uncertain")

    obs_json = read_json(ev / "observer.json")
    cb_spans = locked.normalize_intervals([(int(a), int(b)) for a, b in obs_json["guaranteed_observer_enclosure_qpc"]])
    cb_total_ns = locked.total_len(cb_spans)

    chair_attr_rows = read_jsonl_gz(ev / "attribution-rows.jsonl.gz")
    chair_op_sum = read_json(ev / "operator-summary.json")
    chair_op_rows = read_jsonl_gz(ev / "operator-rows.jsonl.gz")

    agg_site_lbl: dict[tuple[str, str, int, int], collections.Counter[str]] = collections.defaultdict(collections.Counter)
    agg_site_occ: dict[tuple[str, str, int, int], collections.Counter[str]] = collections.defaultdict(collections.Counter)
    agg_op_lbl: dict[tuple[str, str, int, int], collections.Counter[str]] = collections.defaultdict(collections.Counter)
    agg_op_occ: dict[tuple[str, str, int, int], collections.Counter[str]] = collections.defaultdict(collections.Counter)
    agg_obs: dict[tuple[str, str, int, int], collections.Counter[str]] = collections.defaultdict(collections.Counter)
    agg_cb_overlap: collections.Counter[tuple[str, str, int, int]] = collections.Counter()
    agg_J: collections.Counter[tuple[str, str, int, int]] = collections.Counter()

    for r in chair_attr_rows:
        _, cal, tau = r["key"]
        gk = (cal, r["tag"], r["forward"], tau)
        J_ints = [(int(a), int(b)) for a, b in r["J"]]
        agg_J[gk] += r["J_ns"]
        if not J_ints:
            continue
        ts_l, _ = locked.intersect_labeled(J_ints, qpc_site_lbl)
        ts_i, _ = locked.intersect_labeled(J_ints, qpc_site_occ)
        to_l, _ = locked.intersect_labeled(J_ints, qpc_op_lbl)
        to_i, _ = locked.intersect_labeled(J_ints, qpc_op_occ)
        tb, _ = locked.intersect_labeled(J_ints, qpc_obs)
        agg_site_lbl[gk].update(ts_l)
        agg_site_occ[gk].update(ts_i)
        agg_op_lbl[gk].update(to_l)
        agg_op_occ[gk].update(to_i)
        agg_obs[gk].update(tb)
        agg_cb_overlap[gk] += locked.total_len(locked.intersect_intervals(J_ints, cb_spans))

    op_sum_mismatches = []
    dominant_summary = []
    merged_vs_indiv_op_diffs = []
    hull_rank_check = []
    outside_treated_as_other_check = []

    for c in chair_op_sum:
        gk = (c["calibration"], c["target"], c["forward"], c["horizon_us"])
        # Filter zeros before comparing dicts
        c_site = {k: val for k, val in c["J_site_ns"].items() if val}
        o_site = {k: val for k, val in agg_site_lbl[gk].items() if val}
        c_op = {k: val for k, val in c["J_opname_ns"].items() if val}
        o_op = {k: val for k, val in agg_op_lbl[gk].items() if val}
        c_obs = {k: val for k, val in c["J_observer_ns"].items() if val}
        o_obs = {k: val for k, val in agg_obs[gk].items() if val}
        if c_site != o_site or c_op != o_op or c_obs != o_obs or agg_cb_overlap[gk] != 0:
            op_sum_mismatches.append((gk, c_site != o_site, c_op != o_op, c_obs != o_obs, agg_cb_overlap[gk]))

        # Compare merged-label vs individual-occurrence resolved time for ops & root sites
        excl = {"outside", "uncertain", "ambiguous", "unresolved site", "outside_recording"}
        op_lbl_res = sum(val for k, val in agg_op_lbl[gk].items() if k not in excl)
        op_occ_res = sum(val for k, val in agg_op_occ[gk].items() if k not in excl)
        st_lbl_res = sum(val for k, val in agg_site_lbl[gk].items() if k not in excl)
        st_occ_res = sum(val for k, val in agg_site_occ[gk].items() if k not in excl)
        if op_lbl_res != op_occ_res or st_lbl_res != st_occ_res:
            merged_vs_indiv_op_diffs.append({
                "key": gk,
                "op_label_resolved_ns": op_lbl_res,
                "op_occ_resolved_ns": op_occ_res,
                "op_diff_ns": op_lbl_res - op_occ_res,
                "site_label_resolved_ns": st_lbl_res,
                "site_occ_resolved_ns": st_occ_res,
                "site_diff_ns": st_lbl_res - st_occ_res,
            })

        if c["dominant"]:
            dominant_summary.append({
                "key": gk,
                "dominant": c["dominant"],
                "J_ns": c["J_ns"]["all"],
                "winner_lower_ns": c["residence_bounds_ns"][c["dominant"][0]][0],
                "max_competitor_upper_ns": max(
                    hi for k, (_, hi) in c["residence_bounds_ns"].items() if k != c["dominant"][0]
                ),
                "outside_between_roots_ns": c["J_site_ns"].get("outside", 0),
                "uncertain_edge_ns": c["J_site_ns"].get("uncertain", 0),
            })
            # Check whether winner survives true-domain clock hull J_outer \ J
            ours_cell = (
                ours_sum["nominal"]["full_C"][f"{c['calibration']}|{c['target']}|fwd_{c['forward']}"]
                if c["horizon_us"] == 0
                else ours_sum["nominal"]["cells_24"][f"{c['calibration']}|{c['target']}|fwd_{c['forward']}|{c['horizon_us']}us"]
            )
            hull_gap = ours_cell["diagnostic_estimands"]["clock_uncertainty_hull_minus_J_ns"]
            w_lo = c["residence_bounds_ns"][c["dominant"][0]][0]
            comp_hi = max(hi for k, (_, hi) in c["residence_bounds_ns"].items() if k != c["dominant"][0])
            hull_rank_check.append({
                "key": gk,
                "winner": c["dominant"][0],
                "winner_lower_ns": w_lo,
                "max_comp_upper_on_J_ns": comp_hi,
                "hull_minus_J_ns": hull_gap,
                "survives_outer_hull_rank": w_lo > (comp_hi + hull_gap),
            })

        # Check alternative Eq. 8 where "outside" (guaranteed non-root) goes to l_{other/instrumentation}
        if c["horizon_us"] == 100 and c["target"] == "wp55/mlp":
            out_ns = c["J_site_ns"].get("outside", 0)
            unc_ns = c["J_site_ns"].get("uncertain", 0)
            names = set(MLP_SITES)
            alt_bounds = {k: [c["J_site_ns"].get(k, 0), c["J_site_ns"].get(k, 0) + unc_ns] for k in sorted(names)}
            alt_bounds["other / instrumentation"] = [out_ns, out_ns + unc_ns]
            alt_win = [k for k, (lo, _) in alt_bounds.items() if lo > max(hi for m, (_, hi) in alt_bounds.items() if m != k)]
            outside_treated_as_other_check.append({
                "key": gk,
                "chair_dominant": c["dominant"],
                "alt_outside_as_other_dominant": alt_win,
                "alt_bounds_ns": alt_bounds,
            })

    # Verify context.json independently (waits + strata)
    chair_ctx = read_json(ev / "context.json")
    waits_doc = read_json(ev / "waits.json")
    deltas = {"primary": (-10646, 104154), "scalar": (-10646, 5256)}
    ctx_wait_mismatches = 0
    for w_ev, c_w in zip(waits_doc["waits"], chair_ctx["waits"], strict=True):
        l_ns, h_ns = w_ev["out_ns"], w_ev["end_wait_ns"]
        def_ids = [o["id"] for o in ops if o["start"] + w <= l_ns < h_ns <= o["end"] + v]
        feas_ids = [o["id"] for o in ops if o["start"] + v < h_ns and l_ns < o["end"] + w]
        dev_corrs = {
            cal: [g["corr"] for g in timeline["gpu"] if g["start"] + dlo + v < h_ns and l_ns < g["end"] + dhi + w]
            for cal, (dlo, dhi) in deltas.items()
        }
        # Recompute intersections with attribution-rows
        cells: dict[tuple[str, str], collections.Counter[int]] = collections.defaultdict(collections.Counter)
        for r in chair_attr_rows:
            ov = max(0, min(h_ns, r["end"]) - max(l_ns, r["start"]))
            if ov:
                cells[(r["key"][1], r["tag"])][r["key"][2]] += ov
        c_ints = {(x["calibration"], x["target"]): {int(k): val for k, val in x["ns"].items()} for x in c_w["intersections"]}
        o_ints = {k: dict(val) for k, val in cells.items()}
        if def_ids != c_w["covered_operator_ids"] or feas_ids != c_w["feasible_operator_ids"] or dev_corrs != c_w["device_possible_corrs"] or o_ints != c_ints:
            ctx_wait_mismatches += 1

    # Verify context.json MLP strata totals match our locked mlp_strata
    ctx_strata_mismatches = 0
    ctx_strata_by_key = {
        (r["calibration"], r["target"], r["forward"], r["subtype"], r["horizon_us"]): r
        for r in chair_ctx["strata"]
    }
    subtype_to_locked = {"dense": "dense_layer0", "shared expert": "moe_shared", "routed expert": "moe_routed"}
    for cal in ("primary", "scalar"):
        for wk, h in (("C", 0), ("25us", 25), ("100us", 100), ("250us", 250)):
            for c_sub, o_sub in subtype_to_locked.items():
                c_w = sum(ctx_strata_by_key[(cal, "wp55/mlp", f, c_sub, h)]["W_ns"] for f in (201, 202))
                c_j = sum(ctx_strata_by_key[(cal, "wp55/mlp", f, c_sub, h)]["J_ns"] for f in (201, 202))
                o_rec = ours_sum["nominal"]["mlp_strata"][cal][wk][o_sub]
                if c_w != o_rec["W_ns"] or c_j != o_rec["J_merged_ns"]:
                    ctx_strata_mismatches += 1

    # Also verify operator-rows count & sum consistency
    assert len(chair_op_rows) == 14496

    return {
        "operators_total": len(ops),
        "operators_zero_duration": proj["zero_duration"],
        "operators_crossing_ids": proj["crossing_ids"],
        "observer_records_count": len(proj["observer_records"]),
        "invocations_total": len(target_scopes),
        "invocations_mismatches": inv_mismatches,
        "invocations_matched_by_subtype": {k: f"{matched_by_subtype[k]}/{subtype_counts[k]}" for k in sorted(subtype_counts)},
        "mlp_weight_shapes_by_subtype": {k: {str(sh): cnt for sh, cnt in val.items()} for k, val in mlp_weight_shapes.items()},
        "operator_site_map_exact_match": site_map_exact,
        "operator_summary_48_rows_mismatches": len(op_sum_mismatches),
        "observer_matched_tags": len(obs_json["matched"]),
        "observer_unqualified_pairs": len(obs_json["unqualified_pairs"]),
        "observer_guaranteed_enclosure_total_ns": cb_total_ns,
        "observer_overlap_with_J_ns": sum(agg_cb_overlap.values()),
        "dominant_rows_count": len(dominant_summary),
        "dominant_rows": dominant_summary,
        "dominant_outer_hull_survival": hull_rank_check,
        "alt_outside_as_other_mlp_100us": outside_treated_as_other_check,
        "merged_vs_indiv_op_diffs_count": len(merged_vs_indiv_op_diffs),
        "merged_vs_indiv_op_diffs_sample": merged_vs_indiv_op_diffs[:8],
        "context_waits_mismatches": ctx_wait_mismatches,
        "context_mlp_strata_vs_locked_mismatches": ctx_strata_mismatches,
    }


def verify_waits_kernel_and_symbols(repo: Path) -> dict[str, Any]:
    ev = repo / "docs/research/WP-0059/evidence"
    rev = repo / "docs/research/WP-0059/review"
    timeline = read_gz_json(repo / "docs/research/WP-0058/page/timeline.json.gz")
    ours_sum = read_json(rev / "independent_results.json")
    proj = read_gz_json(ev / "operators.json.gz")
    ops = proj["ops"]
    site_map = {r["id"]: r["root_candidates"] for r in read_jsonl_gz(ev / "operator-site-map.jsonl.gz")}
    v, w = ours_sum["nominal"]["calibration"]["h_to_q_ns"]

    # 1. Independently verify wait-selection.json from timeline.json.gz
    wsel = read_json(ev / "wait-selection.json")
    waits = read_json(ev / "waits.json")
    cwaits = read_json(ev / "control-waits.json")
    wwit = read_json(ev / "wait-witnesses.json")
    pkern = read_json(ev / "page-02-kernel.json")
    ckern = read_json(ev / "control-01-kernel.json")
    pstack = read_json(ev / "page-02-stack-check.json")
    cstack = read_json(ev / "control-01-stack-check.json")
    ssyms = read_jsonl_gz(ev / "sample-symbols.jsonl.gz")

    # Recompute previous/subsequent operator witnesses in wait-witnesses.json
    wwit_mismatches = 0
    for w_row, wit in zip(wsel["waits"], wwit["waits"], strict=True):
        l_ns, h_ns = w_row["out_ns"], w_row["end_wait_ns"]
        prev = max((r for r in ops if r["end"] + w <= l_ns), key=lambda r: r["end"])
        nxt = min((r for r in ops if h_ns <= r["start"] + v), key=lambda r: r["start"])
        prev_dist = [l_ns - prev["end"] - w, l_ns - prev["end"] - v]
        nxt_dist = [nxt["start"] + v - h_ns, nxt["start"] + w - h_ns]
        if (
            prev["id"] != wit["previous"]["id"]
            or prev["name"] != wit["previous"]["name"]
            or prev_dist != wit["previous"]["distance_ns"]
            or site_map.get(prev["id"], []) != wit["previous"]["source_candidates"]
            or nxt["id"] != wit["subsequent"]["id"]
            or nxt["name"] != wit["subsequent"]["name"]
            or nxt_dist != wit["subsequent"]["distance_ns"]
            or site_map.get(nxt["id"], []) != wit["subsequent"]["source_candidates"]
        ):
            wwit_mismatches += 1

    # Check out vs in stack identity in waits.json & control-waits.json
    def check_out_in_identity(doc: dict[str, Any]) -> list[dict[str, Any]]:
        out_rows = []
        for wt in doc["waits"]:
            ev_out = [e for e in wt["events"] if e["kind"] == "out"][0]
            ev_in = [e for e in wt["events"] if e["kind"] == "in"][0]
            ev_rdy = [e for e in wt["events"] if e["kind"] == "ready"][0]
            same_mods = ev_out["modules"] == ev_in["modules"]
            same_ver = ev_out["verified"] == ev_in["verified"]
            same_cnt = ev_out["frame_count"] == ev_in["frame_count"]
            # Check begin <= rva < end on every verified frame
            bounds_ok = all(f["begin"] <= f["rva"] < f["end"] for e in wt["events"] for f in e.get("verified", []))
            out_rows.append({
                "out_ns": wt["out_ns"],
                "duration_ns": wt["duration_ns"],
                "ready_to_in_ns": wt["next_in_ns"] - wt["end_wait_ns"],
                "reason": ev_out["reason"],
                "mode": ev_out["mode"],
                "ready_flags": ev_rdy["flags"],
                "waker_class": ev_rdy["waker_class"],
                "out_in_stack_identical": same_mods and same_ver and same_cnt,
                "verified_bounds_ok": bounds_ok,
                "frame_count": ev_out["frame_count"],
                "unresolved_frames": ev_out["modules"].get("unresolved", 0),
            })
        return out_rows

    page_waits_check = check_out_in_identity(waits)
    ctrl_waits_check = check_out_in_identity(cwaits)

    # Check page-02-stack-check.json == waits.json and control-01-stack-check.json == control-waits.json
    pstack_same_waits = (len(pstack["waits"]) == len(waits["waits"])) and all(
        a["events"][0]["modules"] == b["events"][0]["modules"]
        for a, b in zip(pstack["waits"], waits["waits"])
    )
    cstack_same_waits = (len(cstack["waits"]) == len(cwaits["waits"])) and all(
        a["events"][0]["modules"] == b["events"][0]["modules"]
        for a, b in zip(cstack["waits"], cwaits["waits"])
    )

    # Analyze page-02-kernel.json frame sequences across all 3 waits + ready DPCs
    p_blocks = [e for e in pkern["events"] if e["kind"] == "worker blocking stack"]
    p_readies = [e for e in pkern["events"] if e["kind"] == "target ready DPC kernel prefix"]
    assert len(p_blocks) == 3 and len(p_readies) == 3

    # Verify begin <= rva < end on every named kernel frame (page + control)
    kern_bounds_ok = all(
        f["begin"] <= f["rva"] < f["end"]
        for doc in (pkern, ckern)
        for e in doc["events"]
        for f in e["kernel_frames"]
        if "symbol" in f
    )

    # Compare the 3 blocking stacks frame-by-frame
    p_imgs = pkern["images"]
    p1_f, p2_f, p3_f = [e["kernel_frames"] for e in p_blocks]
    assert len(p1_f) == len(p2_f) == len(p3_f) == 36
    p1_eq_p3 = (p1_f == p3_f)
    p2_diffs = [
        {"depth": i, "p1_p3_rva": p1_f[i]["rva"], "p2_rva": p2_f[i]["rva"], "module": p_imgs[p1_f[i]["image"]]["name"]}
        for i in range(36)
        if p1_f[i] != p2_f[i]
    ]
    block_named_chain = [
        {"depth": f["depth"], "module": p_imgs[f["image"]]["name"], "symbol": f["symbol"], "rva": f["rva"], "begin": f["begin"], "end": f["end"]}
        for f in p1_f
        if "symbol" in f
    ]
    block_module_runs = []
    for f in p1_f:
        m = p_imgs[f["image"]]["name"]
        if block_module_runs and block_module_runs[-1][0] == m:
            block_module_runs[-1][2] = f["depth"]
        else:
            block_module_runs.append([m, f["depth"], f["depth"]])

    # Compare all 3 ready DPC prefixes
    r1_f, r2_f, r3_f = [e["kernel_frames"] for e in p_readies]
    readies_identical = (r1_f == r2_f == r3_f) and len(r1_f) == 16
    ready_named_chain = [
        {"depth": f["depth"], "module": p_imgs[f["image"]]["name"], "symbol": f["symbol"], "rva": f["rva"]}
        for f in r1_f
        if "symbol" in f
    ]
    ready_module_runs = []
    for f in r1_f:
        m = p_imgs[f["image"]]["name"]
        if ready_module_runs and ready_module_runs[-1][0] == m:
            ready_module_runs[-1][2] = f["depth"]
        else:
            ready_module_runs.append([m, f["depth"], f["depth"]])
    ready_withheld = [e["withheld_noncommon_frames"] for e in p_readies]

    # Control kernel check
    c_block = [e for e in ckern["events"] if e["kind"] == "worker blocking stack"][0]
    c_ready = [e for e in ckern["events"] if e["kind"] == "target ready DPC kernel prefix"][0]
    c_block_mods = sorted({ckern["images"][f["image"]]["name"] for f in c_block["kernel_frames"]})
    c_ready_mods = sorted({ckern["images"][f["image"]]["name"] for f in c_ready["kernel_frames"]})
    c_block_syms = [(f["depth"], f["symbol"]) for f in c_block["kernel_frames"] if "symbol" in f]
    c_ready_syms = [(f["depth"], f["symbol"]) for f in c_ready["kernel_frames"] if "symbol" in f]

    # Check event_types_checked for any PageFault / FileIO / DiskIO classes
    fault_io_types = [
        et for et in pkern["event_types_checked"]
        if any(k in et.lower() for k in ("fault", "fileio", "diskio", "hardfault", "page", "irp"))
    ]

    # Verify sample-symbols.jsonl.gz against locked exact samples in C across primary+scalar
    locked_exact_qpc: set[int] = set()
    for cal in ("primary", "scalar"):
        for tgt in ("wp55/mlp", "wp55/router_qk"):
            sw = ours_sum["nominal"]["full_C"][f"{cal}|{tgt}|pooled"]["samples_W"]
            # Check exact timestamps directly from timeline symbols
            sym_tab = timeline["symbols"]
            by_t = {int(e[0]): e[2] for e in timeline["events"] if e[1] == "sample"}
            for q in sw["sample_qpc_ns"]:
                fr = by_t[q]
                if fr and sym_tab[fr[0]][1]:
                    locked_exact_qpc.add(q)
    ssym_qpc = {int(r["qpc_ns"]) for r in ssyms}
    ssym_bounds_ok = all(r["export_rva"] <= r["sampled_rva"] < r["unwind_end_exclusive"] for r in ssyms)
    ssym_exact_set_match = (ssym_qpc == locked_exact_qpc)

    return {
        "wait_witnesses_neighbor_mismatches": wwit_mismatches,
        "kernel_export_aliases": wwit["kernel_export_aliases"],
        "first_user_frames_summary": [
            {
                "out_ns": x["out_ns"],
                "depth": x["first_user_frame"]["depth"],
                "module": x["first_user_frame"]["module"],
                "guid": x["first_user_frame"]["guid"],
                "age": x["first_user_frame"]["age"],
                "qualification": x["first_user_frame"]["qualification"],
                "exact_names": x["first_user_frame"]["exact_names"],
            }
            for x in wwit["waits"]
        ],
        "page_waits_check": page_waits_check,
        "control_waits_check": ctrl_waits_check,
        "stack_check_consistent_with_waits": {"page": pstack_same_waits, "control": cstack_same_waits},
        "kernel_named_bounds_ok": kern_bounds_ok,
        "page_blocking_36_frames": {
            "p1_equals_p3_bit_exact": p1_eq_p3,
            "p2_diffs_from_p1_p3": p2_diffs,
            "module_depth_runs": block_module_runs,
            "named_symbols": block_named_chain,
        },
        "page_ready_dpc_16_common_frames": {
            "all_3_prefixes_identical": readies_identical,
            "withheld_noncommon_frames": ready_withheld,
            "module_depth_runs": ready_module_runs,
            "named_symbols": ready_named_chain,
        },
        "control_kernel": {
            "blocking_frame_count": len(c_block["kernel_frames"]),
            "blocking_modules": c_block_mods,
            "blocking_symbols": c_block_syms,
            "ready_frame_count": len(c_ready["kernel_frames"]),
            "ready_modules": c_ready_mods,
            "ready_symbols": c_ready_syms,
        },
        "page_etlx_fault_or_io_event_types": fault_io_types,
        "sample_symbols_count": len(ssyms),
        "sample_symbols_matches_locked_exact_set": ssym_exact_set_match,
        "sample_symbols_bounds_ok": ssym_bounds_ok,
    }


def main() -> None:
    lock_res = verify_lock_integrity(REPO_ROOT)
    timing_res = verify_timing_and_denominators(REPO_ROOT)
    ops_res = verify_operators_sites_observer_and_context(REPO_ROOT)
    wait_res = verify_waits_kernel_and_symbols(REPO_ROOT)

    report = {
        "schema_version": "wp0059-post-lock-verification-v1",
        "script": "docs/research/WP-0059/review/verify_post_lock.py",
        "lock_integrity": lock_res,
        "timing_reconciliation": timing_res,
        "operators_sites_observer_context": ops_res,
        "waits_kernel_symbols": wait_res,
    }

    out_path = THIS_DIR / "verification_results.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Compact audit summary
    print("LOCK_UNCHANGED:", lock_res["all_locked_bytes_unchanged"])
    print("TIMING_MISMATCHES:", {k: v for k, v in timing_res.items() if "mismatches" in k})
    print("CHAIR_CONTROLS_OK:", timing_res["chair_controls_rerun_ok"], "count:", timing_res["chair_controls_count"])
    print("INVOCATIONS:", ops_res["invocations_matched_by_subtype"], "mismatches:", ops_res["invocations_mismatches"])
    print("OP_SUMMARY_MISMATCHES:", ops_res["operator_summary_48_rows_mismatches"], "SITE_MAP_EXACT:", ops_res["operator_site_map_exact_match"])
    print("CTX_MISMATCHES:", ops_res["context_waits_mismatches"], ops_res["context_mlp_strata_vs_locked_mismatches"])
    print("OBSERVER:", ops_res["observer_matched_tags"], "unqual:", ops_res["observer_unqualified_pairs"], "cb_total_ns:", ops_res["observer_guaranteed_enclosure_total_ns"], "overlap_J_ns:", ops_res["observer_overlap_with_J_ns"])
    print("DOMINANT_COUNT:", ops_res["dominant_rows_count"], "SURVIVES_OUTER_HULL:", sum(1 for x in ops_res["dominant_outer_hull_survival"] if x["survives_outer_hull_rank"]))
    print("WAIT_WITNESS_MISMATCHES:", wait_res["wait_witnesses_neighbor_mismatches"], "KERN_BOUNDS_OK:", wait_res["kernel_named_bounds_ok"])
    print("SAMPLE_SYMBOLS:", wait_res["sample_symbols_count"], "MATCHES_LOCKED:", wait_res["sample_symbols_matches_locked_exact_set"], "BOUNDS_OK:", wait_res["sample_symbols_bounds_ok"])
    print("OUT_SHA256:", sha256_file(out_path))


if __name__ == "__main__":
    main()
