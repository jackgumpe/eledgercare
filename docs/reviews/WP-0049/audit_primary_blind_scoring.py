"""Offline post-freeze primary blind evaluation & redacted SAFE aggregate generator for WP-0049.

Owner: eld-rd-reviewer (independent non-author and held-out custodian).
CPU-only (CUDA_VISIBLE_DEVICES=-1, -B -s); stdlib only.
Reads frozen private inputs and frozen score outputs locally, runs author's frozen `r4-author`
scorer locally under reviewer custody for side-by-side comparison, verifies strict redaction
against the full protected literal set (truth values, private family names, extracted literals),
and writes ONLY SAFE aggregate statistics/digests/codes to `primary-blind-score-safe.json`.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
from typing import Any

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402
import score_heldout_path as prev_wrap  # noqa: E402
import score_heldout_path_r4 as r4_wrap  # noqa: E402
import score_heldout_path_multiseg as ms_wrap  # noqa: E402

SPEED_ROOT = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049")
INP = SPEED_ROOT / "review" / "inputs"
BPC = INP / "blind-primary-complete"
SEAL = SPEED_ROOT / "sealed"
PRIV = SPEED_ROOT / "review" / "private-scores"
RECHECK_DIR = INP / "blind-recheck"

OUT_SAFE_JSON = HERE / "primary-blind-score-safe.json"
OUT_AUTHOR_PRIV = PRIV / "primary-author-cli-score.json"

GIB = 1 << 30
OUTCOMES = ("C", "X", "A", "Fl")
FIELDS = ("Reference", "Amount")
REAL_PAGES = [
    "hp_33b72c98812c",
    "hp_4a960e5b7a45",
    "hp_6f1914d59449",
    "hp_752e3ad81e68",
    "hp_d411b32e79d9",
    "hp_f3d196a16e28",
]
OPAQUE_FAMILY_ORDINAL = {pid: f"F{i}" for i, pid in enumerate(REAL_PAGES, start=1)}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def git_show_json(commit_spec: str) -> Any:
    raw = subprocess.check_output(["git", "-C", str(REPO_ROOT), "show", commit_spec], text=True)
    return json.loads(raw)


def _exact_mcnemar_two_sided(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def _exact_sign_flip_two_sided(diffs: list[float]) -> dict[str, Any]:
    """Exact 2^m sign-flip randomization test on m family differences (m=6 -> 64 sign assignments)."""
    m = len(diffs)
    obs = abs(sum(diffs))
    extreme = 0
    total = 1 << m
    for mask in range(total):
        s = 0.0
        for i, d in enumerate(diffs):
            s += d if (mask & (1 << i)) else -d
        if abs(s) >= obs - 1e-12:
            extreme += 1
    return {
        "m_families": m,
        "total_sign_assignments": total,
        "min_attainable_two_sided_p": 2.0 / total if m > 0 else 1.0,
        "exact_two_sided_p": extreme / total,
    }


def _lofo_stats(diffs: list[float], page_ids: list[str]) -> dict[str, Any]:
    m = len(diffs)
    mean_d = sum(diffs) / m if m else 0.0
    lofo_map: dict[str, float] = {}
    lofo_vals: list[float] = []
    for i, pid in enumerate(page_ids):
        rem = [diffs[j] for j in range(m) if j != i]
        v = sum(rem) / len(rem) if rem else 0.0
        lofo_map[pid] = round(v, 6)
        lofo_vals.append(v)
    jack_mean = sum(lofo_vals) / m if m else 0.0
    jack_var = ((m - 1) / m) * sum((v - jack_mean) ** 2 for v in lofo_vals) if m > 1 else 0.0
    return {
        "family_diffs": {pid: round(d, 6) for pid, d in zip(page_ids, diffs)},
        "family_diffs_by_ordinal": {OPAQUE_FAMILY_ORDINAL[pid]: round(d, 6) for pid, d in zip(page_ids, diffs)},
        "mean_family_diff": round(mean_d, 6),
        "lofo_means_leaving_out_page": lofo_map,
        "lofo_min": round(min(lofo_vals), 6) if lofo_vals else None,
        "lofo_max": round(max(lofo_vals), 6) if lofo_vals else None,
        "lofo_range": round(max(lofo_vals) - min(lofo_vals), 6) if lofo_vals else None,
        "jackknife_se": round(math.sqrt(jack_var), 6),
    }


def compute_detailed_reviewer_field_outcomes(
    truth_doc: dict[str, Any],
    projected_rows: list[dict[str, Any]],
) -> dict[tuple[str, str, str], dict[str, dict[str, Any]]]:
    """Run immutable v1.1 extraction + v1.0 classification locally (private dict includes normalized values for internal diffing only)."""
    out: dict[tuple[str, str, str], dict[str, dict[str, Any]]] = {}
    tpages = truth_doc["pages"]
    for idx, raw_rec in enumerate(projected_rows, start=1):
        pid = raw_rec["page_id"]
        bridged, _ = r4_wrap.normalize_raw_record_for_v1_1(raw_rec, idx)
        rec, errs = v1_1.adapt_or_validate_record(bridged, idx, cold_load_s=None)
        if errs:
            raise ValueError(f"v1.1 adapt error on {pid}: {errs}")
        extracted = None
        if (
            rec["status"] == "ok"
            and rec["finish_reason"] == "stop"
            and isinstance(rec.get("raw_text"), str)
            and rec["raw_text"].strip()
        ):
            extracted = v1_1.extract_fields_v1_1(rec["raw_text"])
        per_f: dict[str, dict[str, Any]] = {}
        for fld in FIELDS:
            tval = tpages[pid]["fields"][fld]
            if isinstance(tval, dict):
                tval = tval.get("value", tval.get("literal"))
            ext_cand = extracted[fld] if extracted else None
            cls = v1_0.classify_field_outcome(rec, ext_cand, tval)
            # Capture candidate value privately ONLY for wrong-to-wrong change boolean check & redaction audit; NEVER emitted!
            cand_val = None
            cand_reason = None
            cand_mechs: list[str] = []
            if ext_cand is not None:
                if isinstance(ext_cand, dict):
                    cand_val = ext_cand.get("extracted") if "extracted" in ext_cand else ext_cand.get("value")
                    cand_reason = ext_cand.get("reason")
                    cand_mechs = list(ext_cand.get("mechanisms") or [])
                else:
                    cand_val = getattr(ext_cand, "extracted", getattr(ext_cand, "value", None))
                    cand_reason = getattr(ext_cand, "reason", None)
            per_f[fld] = {
                "outcome": str(cls["outcome"]),
                "exact": int(cls["exact"]),
                "reason": str(cls.get("reason") or cand_reason or ""),
                "mechanisms": cand_mechs,
                "_private_value_sha256": sha256_bytes(str(cand_val).encode("utf-8")) if cand_val is not None else None,
                "_private_raw_value": str(cand_val) if cand_val is not None else None,
            }
        out[(pid, raw_rec["checkpoint"], raw_rec["arm"])] = per_f
    return out


def compute_pair_comparison_safe(
    outcomes_map: dict[tuple[str, str, str], dict[str, dict[str, Any]]],
    cell_to_segment: dict[tuple[str, str, str], int],
    arm_a: tuple[str, str],
    arm_b: tuple[str, str],
    page_ids: list[str],
) -> dict[str, Any]:
    """Compute complete 4x4 transition matrix, newly-wrong & wrong-to-wrong change counts, McNemar, LOFO & sign-flip (100% redacted)."""
    matrix = {o1: {o2: 0 for o2 in OUTCOMES} for o1 in OUTCOMES}
    both_correct = recovered = regressed = both_noncorrect = 0
    newly_wrong = 0
    newly_wrong_slots: list[dict[str, str]] = []
    wrong_resolved = 0
    wrong_to_wrong_total = 0
    wrong_to_wrong_changed = 0
    wrong_to_wrong_unchanged = 0
    wrong_to_wrong_changed_slots: list[dict[str, str]] = []

    fam_diffs: list[float] = []
    same_proc = cross_proc = 0
    seg_pairs: dict[str, int] = {}

    for pid in page_ids:
        sa = cell_to_segment.get((pid, arm_a[0], arm_a[1]))
        sb = cell_to_segment.get((pid, arm_b[0], arm_b[1]))
        if sa is not None and sb is not None:
            if sa == sb:
                same_proc += 1
            else:
                cross_proc += 1
            k = f"seg{sa}_vs_seg{sb}"
            seg_pairs[k] = seg_pairs.get(k, 0) + 1

        oa = outcomes_map[(pid, arm_a[0], arm_a[1])]
        ob = outcomes_map[(pid, arm_b[0], arm_b[1])]
        ex_a = 0
        ex_b = 0
        for fld in FIELDS:
            ca, cb = oa[fld]["outcome"], ob[fld]["outcome"]
            matrix[ca][cb] += 1
            ea, eb = int(ca == "C"), int(cb == "C")
            ex_a += ea
            ex_b += eb
            if ea == 1 and eb == 1:
                both_correct += 1
            elif ea == 0 and eb == 1:
                recovered += 1
            elif ea == 1 and eb == 0:
                regressed += 1
            else:
                both_noncorrect += 1

            if ca != "X" and cb == "X":
                newly_wrong += 1
                newly_wrong_slots.append({"page_id": pid, "ordinal": OPAQUE_FAMILY_ORDINAL[pid], "field": fld, "from": ca, "to": cb})
            elif ca == "X" and cb != "X":
                wrong_resolved += 1
            elif ca == "X" and cb == "X":
                wrong_to_wrong_total += 1
                ha, hb = oa[fld]["_private_value_sha256"], ob[fld]["_private_value_sha256"]
                if ha is not None and hb is not None and ha != hb:
                    wrong_to_wrong_changed += 1
                    wrong_to_wrong_changed_slots.append({"page_id": pid, "ordinal": OPAQUE_FAMILY_ORDINAL[pid], "field": fld})
                else:
                    wrong_to_wrong_unchanged += 1

        fam_diffs.append((ex_b - ex_a) / len(FIELDS))

    n_fields = len(page_ids) * len(FIELDS)
    return {
        "arm_a": f"{arm_a[0]}::{arm_a[1]}",
        "arm_b": f"{arm_b[0]}::{arm_b[1]}",
        "denominator_fields": n_fields,
        "denominator_families": len(page_ids),
        "process_boundary": {
            "same_process_pages": same_proc,
            "cross_process_pages": cross_proc,
            "segment_pair_counts": seg_pairs,
        },
        "transition_matrix_4x4": matrix,
        "binary_exact_2x2": {
            "both_correct": both_correct,
            "recovered_nonC_to_C": recovered,
            "regressed_C_to_nonC": regressed,
            "both_noncorrect": both_noncorrect,
            "delta_exact_count": recovered - regressed,
            "delta_exact_rate": round((recovered - regressed) / n_fields, 6) if n_fields else 0.0,
            "mcnemar_exact_two_sided_p": round(_exact_mcnemar_two_sided(recovered, regressed), 6),
        },
        "critical_wrong_transitions": {
            "definition": "X = unique structurally bound literal value that differs from ground truth",
            "newly_wrong_nonX_to_X": newly_wrong,
            "newly_wrong_slots": newly_wrong_slots,
            "wrong_resolved_X_to_nonX": wrong_resolved,
            "wrong_to_wrong_total": wrong_to_wrong_total,
            "wrong_to_wrong_changed_literal_count": wrong_to_wrong_changed,
            "wrong_to_wrong_changed_slots": wrong_to_wrong_changed_slots,
            "wrong_to_wrong_unchanged_literal_count": wrong_to_wrong_unchanged,
        },
        "family_level_and_lofo": _lofo_stats(fam_diffs, page_ids),
        "sign_flip_exact": _exact_sign_flip_two_sided(fam_diffs),
    }


def run_author_r4_scorer_locally(
    truth_doc: dict[str, Any],
    assembled_bytes: bytes,
    plan0: dict[str, Any],
) -> tuple[dict[str, Any], dict[tuple[str, str, str], dict[str, dict[str, Any]]]]:
    """Run Claude's frozen r4-author scorer (`001e1aa3`) locally under reviewer custody (in-memory truth adaptation only)."""
    author_dir = INP / "r4-author" / "docs" / "research" / "WP-0049"
    # Load author's scorer.py and cli.py cleanly in an isolated subprocess to avoid sys.modules name clash with reviewer scorer.py!
    sub_code = r"""
import json, pathlib, sys
author_dir = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(author_dir))
import cli, native, scorer

assembled_path = pathlib.Path(sys.argv[2])
plan_path = pathlib.Path(sys.argv[3])
truth_path = pathlib.Path(sys.argv[4])
out_priv = pathlib.Path(sys.argv[5])

rows = [json.loads(ln) for ln in assembled_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
plan_obj = json.loads(plan_path.read_text(encoding="utf-8"))
raw_truth = json.loads(truth_path.read_text(encoding="utf-8"))
# Adapt wp49-sealed-truth/1 to author cli.py's expected {"pages": {pid: {"family": pid, "fields": {f: val}}}}
pages_src = raw_truth["pages"]
truth_adapted = {}
for pid, pdoc in pages_src.items():
    flds = {}
    for k, v in pdoc["fields"].items():
        flds[k] = v["value"] if isinstance(v, dict) else v
    truth_adapted[pid] = {"family": pid, "fields": flds}

groups, details, used = cli.score_rows(rows, truth_adapted, plan_obj, "H")
fam = {p: t["family"] for p, t in truth_adapted.items()}
counts = {g: {c: sum(o["code"] == c for o in v.values()) for c in "CXAF"} for g, v in groups.items()}
parity = native.parity_summary([r for r in used if r.get("label") not in ("warmup",)])
result = {
    "schema": "wp49-score/2",
    "pred_sha256": cli.sha256_file(assembled_path),
    "fields": list(cli.FIELDS),
    "plan_sha256": cli.digest(plan_obj),
    "counts": counts,
    "parity": parity,
    "contrasts": cli.contrasts_for(groups, fam, parity),
    "details": details,
}
out_priv.parent.mkdir(parents=True, exist_ok=True)
out_priv.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("AUTHOR_SCORED_OK")
"""
    res = subprocess.run(
        [
            sys.executable,
            "-B",
            "-s",
            "-c",
            sub_code,
            str(author_dir),
            str(BPC / "assembled.jsonl"),
            str(BPC / "predict-01" / "plan.json"),
            str(SEAL / "truth.json"),
            str(OUT_AUTHOR_PRIV),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    if "AUTHOR_SCORED_OK" not in res.stdout:
        raise RuntimeError(f"Author scorer failed: {res.stderr}")

    author_doc = read_json(OUT_AUTHOR_PRIV)
    # Build (page_id, checkpoint, arm) -> {field: {code, why}} map (ZERO literals!)
    author_map: dict[tuple[str, str, str], dict[str, dict[str, Any]]] = {}
    for dd in author_doc["details"]:
        ck, arm = dd["group"].split("|", 1)
        pid = dd["page"]
        author_map[(pid, ck, arm)] = {
            fld: {"code": dd["codes"][fld], "why": dd["why"][fld]} for fld in FIELDS
        }
    return author_doc, author_map


def build_workload_and_timing_audit(
    parsed: dict[str, Any],
    seg0_ret: dict[str, Any],
    seg1_ret: dict[str, Any],
    seg1_wrk: dict[str, Any],
    seg1_sup: dict[str, Any],
) -> dict[str, Any]:
    """Compute per-arm, per-page, and free-running trajectory workload divergence tables (100% SAFE)."""
    orig_rows = parsed["original_h_rows"]
    cell_to_seg = parsed["cell_to_segment"]

    # 1. Per-cell safe execution table (in exact schedule order 0..35)
    per_cell: list[dict[str, Any]] = []
    by_arm: dict[str, list[dict[str, Any]]] = {}
    by_page: dict[str, list[dict[str, Any]]] = {}
    by_key: dict[tuple[str, str, str], dict[str, Any]] = {}

    for gpos, r in enumerate(orig_rows):
        pid, ck, arm = r["page_id"], r["checkpoint"], r["arm"]
        seg = cell_to_seg[(pid, ck, arm)]
        d = r.get("depth") if isinstance(r.get("depth"), dict) else {}
        rec = {
            "global_pos": gpos,
            "segment": seg,
            "phase": r.get("phase"),
            "call_index_in_segment": r.get("call_index"),
            "page_id": pid,
            "family_ordinal": OPAQUE_FAMILY_ORDINAL[pid],
            "checkpoint": ck,
            "arm": arm,
            "status": r.get("status"),
            "finish_reason": r.get("finish_reason"),
            "wall_s": round(float(r["wall_s"]), 4) if isinstance(r.get("wall_s"), (int, float)) else None,
            "n_tokens": r.get("n_tokens"),
            "final_block_calls": r.get("final_block_calls"),
            "n_selected": d.get("n_selected") if arm in ("duplicate", "repeat") else 0,
            "rollbacks": d.get("rollbacks") if arm in ("duplicate", "repeat") else 0,
            "bookkeeping_s": round(float(d["bookkeeping_s"]), 4) if isinstance(d.get("bookkeeping_s"), (int, float)) else None,
            "branch_equal_all": d.get("branch_equal_all") if arm == "duplicate" else None,
            "one_entry_per_position": d.get("one_entry_per_position") if arm in ("duplicate", "repeat") else None,
            "alias_restored_all": d.get("alias_restored_all") if arm in ("duplicate", "repeat") else None,
            "calls_identity": d.get("calls_identity") if arm in ("duplicate", "repeat") else None,
            "peak_allocated_gib": round(r["peak_allocated_bytes"] / GIB, 4) if isinstance(r.get("peak_allocated_bytes"), int) else None,
            "peak_reserved_gib": round(r["peak_reserved_bytes"] / GIB, 4) if isinstance(r.get("peak_reserved_bytes"), int) else None,
            "raw_text_sha256": r.get("raw_text_sha256"),
            "token_ids_sha256": r.get("token_ids_sha256"),
            "committed_state_hash": d.get("committed_state_hash_at_selected") if arm in ("duplicate", "repeat") else None,
            "branch0_state_hash": d.get("branch0_state_hash_at_selected") if arm == "duplicate" else None,
        }
        per_cell.append(rec)
        by_arm.setdefault(f"{ck}::{arm}", []).append(rec)
        by_page.setdefault(pid, []).append(rec)
        by_key[(pid, ck, arm)] = rec

    def _agg(recs: list[dict[str, Any]]) -> dict[str, Any]:
        walls = [x["wall_s"] for x in recs if isinstance(x["wall_s"], (int, float))]
        toks = [x["n_tokens"] for x in recs if isinstance(x["n_tokens"], int)]
        calls = [x["final_block_calls"] for x in recs if isinstance(x["final_block_calls"], int)]
        sels = [x["n_selected"] for x in recs if isinstance(x["n_selected"], int)]
        rbs = [x["rollbacks"] for x in recs if isinstance(x["rollbacks"], int)]
        bks = [x["bookkeeping_s"] for x in recs if isinstance(x["bookkeeping_s"], (int, float))]
        pa = [x["peak_allocated_gib"] for x in recs if isinstance(x["peak_allocated_gib"], (int, float))]
        pr = [x["peak_reserved_gib"] for x in recs if isinstance(x["peak_reserved_gib"], (int, float))]
        fr_ct: dict[str, int] = {}
        st_ct: dict[str, int] = {}
        for x in recs:
            fr_ct[str(x["finish_reason"])] = fr_ct.get(str(x["finish_reason"]), 0) + 1
            st_ct[str(x["status"])] = st_ct.get(str(x["status"]), 0) + 1
        return {
            "n_cells": len(recs),
            "wall_s": {
                "sum": round(sum(walls), 4),
                "mean": round(statistics.mean(walls), 4),
                "median": round(statistics.median(walls), 4),
                "min": round(min(walls), 4),
                "max": round(max(walls), 4),
            },
            "n_tokens": {
                "sum": sum(toks),
                "mean": round(statistics.mean(toks), 2),
                "median": round(statistics.median(toks), 2),
                "min": min(toks),
                "max": max(toks),
            },
            "status_counts": st_ct,
            "finish_reason_counts": fr_ct,
            "final_block_calls_sum": sum(calls),
            "selected_positions_sum": sum(sels),
            "rollbacks_sum": sum(rbs),
            "bookkeeping_s_sum": round(sum(bks), 4) if bks else None,
            "peak_allocated_gib_max": max(pa) if pa else None,
            "peak_reserved_gib_max": max(pr) if pr else None,
        }

    per_arm_summary = {k: _agg(v) for k, v in sorted(by_arm.items())}
    per_page_summary = {pid: _agg(by_page[pid]) for pid in REAL_PAGES}

    # 2. Free-running trajectory workload divergence (12 page|checkpoint pairs)
    divergence_rows: list[dict[str, Any]] = []
    unmatched_workload_pairs = 0
    witnessed_divergence_pairs = 0
    for pid in REAL_PAGES:
        for ck in ("theta0-stock", "fitted"):
            s = by_key[(pid, ck, "stock")]
            d = by_key[(pid, ck, "duplicate")]
            r = by_key[(pid, ck, "repeat")]
            dup_2x_exact = (
                isinstance(s["final_block_calls"], int)
                and isinstance(d["final_block_calls"], int)
                and isinstance(d["n_selected"], int)
                and d["final_block_calls"] == s["final_block_calls"] + d["n_selected"]
            )
            rep_vs_dup_tokens_delta = (r["n_tokens"] - d["n_tokens"]) if (isinstance(r["n_tokens"], int) and isinstance(d["n_tokens"], int)) else None
            rep_vs_dup_calls_delta = (
                r["final_block_calls"] - d["final_block_calls"]
                if (isinstance(r["final_block_calls"], int) and isinstance(d["final_block_calls"], int))
                else None
            )
            rep_vs_dup_sel_delta = (
                r["n_selected"] - d["n_selected"]
                if (isinstance(r["n_selected"], int) and isinstance(d["n_selected"], int))
                else None
            )
            rep_vs_dup_wall_delta = (
                round(r["wall_s"] - d["wall_s"], 4)
                if (isinstance(r["wall_s"], (int, float)) and isinstance(d["wall_s"], (int, float)))
                else None
            )
            rep_diverged = (r["token_ids_sha256"] != d["token_ids_sha256"]) or (r["raw_text_sha256"] != d["raw_text_sha256"])
            unmatched_total = bool(
                (rep_vs_dup_calls_delta is not None and rep_vs_dup_calls_delta != 0)
                or (rep_vs_dup_sel_delta is not None and rep_vs_dup_sel_delta != 0)
                or (rep_vs_dup_tokens_delta is not None and rep_vs_dup_tokens_delta != 0)
            )
            if rep_diverged:
                witnessed_divergence_pairs += 1
            if unmatched_total:
                unmatched_workload_pairs += 1
            divergence_rows.append(
                {
                    "page_id": pid,
                    "family_ordinal": OPAQUE_FAMILY_ORDINAL[pid],
                    "checkpoint": ck,
                    "stock_segment": s["segment"],
                    "duplicate_segment": d["segment"],
                    "repeat_segment": r["segment"],
                    "cross_process_stock_vs_depth": s["segment"] != d["segment"],
                    "stock_dup_raw_sha_equal": s["raw_text_sha256"] == d["raw_text_sha256"],
                    "stock_dup_tok_sha_equal": s["token_ids_sha256"] == d["token_ids_sha256"],
                    "stock_dup_2x_selected_calls_exact": dup_2x_exact,
                    "stock_tokens": s["n_tokens"],
                    "dup_tokens": d["n_tokens"],
                    "rep_tokens": r["n_tokens"],
                    "delta_rep_minus_dup_tokens": rep_vs_dup_tokens_delta,
                    "stock_calls": s["final_block_calls"],
                    "dup_n_selected": d["n_selected"],
                    "dup_calls": d["final_block_calls"],
                    "rep_n_selected": r["n_selected"],
                    "rep_calls": r["final_block_calls"],
                    "delta_rep_minus_dup_calls": rep_vs_dup_calls_delta,
                    "delta_rep_minus_dup_selected": rep_vs_dup_sel_delta,
                    "stock_wall_s": s["wall_s"],
                    "dup_wall_s": d["wall_s"],
                    "rep_wall_s": r["wall_s"],
                    "delta_rep_minus_dup_wall_s": rep_vs_dup_wall_delta,
                    "dup_bookkeeping_s": d["bookkeeping_s"],
                    "rep_bookkeeping_s": r["bookkeeping_s"],
                    "rep_rollbacks": r["rollbacks"],
                    "repeat_diverged_from_duplicate": rep_diverged,
                    "unmatched_total_workload": unmatched_total,
                }
            )

    # 3. Excluded warmups (exact wall_s, tokens, status from raw streams)
    warmups_detail: list[dict[str, Any]] = []
    for seg_idx, raw_path in ((0, BPC / "predict-01" / "raw.jsonl"), (1, BPC / "predict-resume-01" / "raw.jsonl")):
        w0 = json.loads(raw_path.read_bytes().splitlines()[0])
        warmups_detail.append(
            {
                "segment": seg_idx,
                "phase": w0.get("phase"),
                "label": w0.get("label"),
                "page_id": w0.get("page_id"),
                "warm": w0.get("warm"),
                "status": w0.get("status"),
                "finish_reason": w0.get("finish_reason"),
                "wall_s": round(float(w0["wall_s"]), 4) if isinstance(w0.get("wall_s"), (int, float)) else None,
                "n_tokens": w0.get("n_tokens"),
                "final_block_calls": w0.get("final_block_calls"),
                "peak_allocated_gib": round(w0["peak_allocated_bytes"] / GIB, 4) if isinstance(w0.get("peak_allocated_bytes"), int) else None,
                "peak_reserved_gib": round(w0["peak_reserved_bytes"] / GIB, 4) if isinstance(w0.get("peak_reserved_bytes"), int) else None,
            }
        )

    memory_hierarchy = {
        "pytorch_allocated_after_load_gib_seg0": None,
        "pytorch_allocated_after_load_gib_seg1": round((seg1_wrk.get("load") or {}).get("allocated_after_load", 0) / GIB, 4),
        "pytorch_peak_allocated_gib_max_all_cells": max(x["peak_allocated_gib"] for x in per_cell if x["peak_allocated_gib"] is not None),
        "pytorch_peak_reserved_gib_max_all_cells": max(x["peak_reserved_gib"] for x in per_cell if x["peak_reserved_gib"] is not None),
        "outer_wddm_whole_device_seg0_predict_01_r4": {
            "initial_free_MiB": seg0_ret.get("initial_device_free_MiB"),
            "sampled_peak_used_MiB": seg0_ret.get("sampled_whole_device_peak_used_MiB"),
            "sampled_min_free_MiB": seg0_ret.get("sampled_whole_device_min_free_MiB"),
            "telemetry_samples": seg0_ret.get("telemetry_samples"),
        },
        "outer_wddm_whole_device_seg1_predict_resume_01_r5": {
            "initial_free_MiB": seg1_ret.get("initial_device_free_MiB"),
            "sampled_peak_used_MiB": seg1_ret.get("sampled_whole_device_peak_used_MiB"),
            "sampled_min_free_MiB": seg1_ret.get("sampled_whole_device_min_free_MiB"),
            "telemetry_samples": seg1_ret.get("telemetry_samples"),
        },
        "ancillary_overhead_note": (
            "Physical final_block_calls count layer-11 decoder calls (two calls per selected position in depth arms); "
            "wall_s also includes lm_head projection, SHA-256 state digesting, CUDA synchronization, and bookkeeping_s."
        ),
    }

    return {
        "excluded_warmups": warmups_detail,
        "cold_load_s": {
            "segment_0_predict_01": None,
            "segment_0_status": "unknown_terminated_before_worker_receipt",
            "segment_1_predict_resume_01": round(float((seg1_wrk.get("load") or {})["cold_load_s"]), 6),
        },
        "segment_durations_s": {
            "segment_0_outer_elapsed_s": seg0_ret.get("elapsed_supervisor_seconds"),
            "segment_0_inner_elapsed_s": None,
            "segment_0_measured_warmup_plus_6H_wall_s_sum": round(
                (warmups_detail[0]["wall_s"] or 0.0) + sum(x["wall_s"] for x in per_cell if x["segment"] == 0), 4
            ),
            "segment_1_outer_elapsed_s": seg1_ret.get("elapsed_supervisor_seconds"),
            "segment_1_inner_supervisor_elapsed_s": seg1_sup.get("elapsed_s"),
            "segment_1_inner_worker_active_s": seg1_wrk.get("active_s"),
            "segment_1_measured_warmup_plus_30H_wall_s_sum": round(
                (warmups_detail[1]["wall_s"] or 0.0) + sum(x["wall_s"] for x in per_cell if x["segment"] == 1), 4
            ),
        },
        "per_arm": per_arm_summary,
        "per_page_in_schedule_order": per_page_summary,
        "per_cell_execution_order": per_cell,
        "free_running_workload_divergence": {
            "witnessed_repeat_vs_duplicate_divergence_pairs": witnessed_divergence_pairs,
            "unmatched_total_workload_pairs": unmatched_workload_pairs,
            "equal_cost_claim_permitted": unmatched_workload_pairs == 0,
            "pairs": divergence_rows,
        },
        "memory_hierarchy": memory_hierarchy,
    }


def build_isolated_recheck_audit(
    truth_doc: dict[str, Any],
    primary_orig_rows: list[dict[str, Any]],
    primary_cell_to_seg: dict[tuple[str, str, str], int],
    primary_rev_outcomes: dict[tuple[str, str, str], dict[str, dict[str, Any]]],
    recheck_dir: Path,
    priv_plus_recheck: dict[str, Any],
) -> dict[str, Any]:
    """Strictly isolated 1st-page independent hardware recheck audit (label='RC', excluded from primary)."""
    first_page = REAL_PAGES[0]
    rc_raw_path = recheck_dir / "raw.jsonl"
    rc_frz_path = recheck_dir / "recheck-freeze.json"
    rc_wrk_path = recheck_dir / "worker.json"
    rc_sup_path = recheck_dir / "supervisor.json"

    rc_bytes = rc_raw_path.read_bytes()
    rc_frz = read_json(rc_frz_path)
    rc_wrk = read_json(rc_wrk_path)
    rc_sup = read_json(rc_sup_path)
    rc_ret = git_show_json("dc8a4006:docs/coordination/WP-0049/returns/recheck-01-r5.json")

    if sha256_bytes(rc_bytes) != rc_frz.get("stream_sha256"):
        raise RuntimeError("recheck raw.jsonl SHA-256 differs from recheck-freeze.json")

    rc_rows_all = [json.loads(ln) for ln in rc_bytes.splitlines() if ln.strip()]
    rc_warm = next(r for r in rc_rows_all if r.get("label") == "warmup")
    rc_measured = [r for r in rc_rows_all if r.get("label") == "RC"]

    # Compute reviewer v1.1 outcomes on recheck rows (never printing extracted literals!)
    rc_outcomes = compute_detailed_reviewer_field_outcomes(truth_doc, rc_measured)

    prim_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in primary_orig_rows}
    rc_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in rc_measured}

    def _compare_selected_positions(p_depth: dict[str, Any] | None, r_depth: dict[str, Any] | None) -> dict[str, Any] | None:
        if not isinstance(p_depth, dict) or not isinstance(r_depth, dict):
            return None
        psel = p_depth.get("selected") or []
        rsel = r_depth.get("selected") or []
        p_pos = [x.get("pos") for x in psel]
        r_pos = [x.get("pos") for x in rsel]
        pos_exact = p_pos == r_pos
        n = min(len(psel), len(rsel))
        keys_to_check = ("h0", "h1", "branch0", "committed", "deciding", "branch_equal", "alias_restored", "rollback")
        per_key_matches = {
            k: sum(1 for i in range(n) if psel[i].get(k) == rsel[i].get(k)) for k in keys_to_check
        }
        all_pos_states_equal = (
            pos_exact
            and len(psel) == len(rsel)
            and per_key_matches["h0"] == n
            and per_key_matches["h1"] == n
            and per_key_matches["branch0"] == n
            and per_key_matches["committed"] == n
        )
        return {
            "primary_n_selected": len(psel),
            "recheck_n_selected": len(rsel),
            "selected_positions_identical": pos_exact,
            "aggregate_committed_state_sha256_equal": (
                p_depth.get("committed_state_sha256") is not None
                and p_depth.get("committed_state_sha256") == r_depth.get("committed_state_sha256")
            ),
            "per_position_field_matches_out_of_n": per_key_matches,
            "all_selected_positions_source_and_committed_states_equal": all_pos_states_equal,
        }

    vs_primary: dict[str, Any] = {}
    for ck in ("theta0-stock", "fitted"):
        for arm in ("stock", "duplicate", "repeat"):
            key = (first_page, ck, arm)
            pr = prim_by_key[key]
            rr = rc_by_key[key]
            p_codes = {f: primary_rev_outcomes[key][f]["outcome"] for f in FIELDS}
            r_codes = {f: rc_outcomes[key][f]["outcome"] for f in FIELDS}
            p_seg = primary_cell_to_seg[key]
            vs_primary[f"{ck}::{arm}"] = {
                "primary_segment": p_seg,
                "recheck_label": "RC",
                "raw_text_sha256_equal": pr.get("raw_text_sha256") == rr.get("raw_text_sha256"),
                "token_ids_sha256_equal": pr.get("token_ids_sha256") == rr.get("token_ids_sha256"),
                "primary_n_tokens": pr.get("n_tokens"),
                "recheck_n_tokens": rr.get("n_tokens"),
                "primary_status": pr.get("status"),
                "recheck_status": rr.get("status"),
                "primary_finish_reason": pr.get("finish_reason"),
                "recheck_finish_reason": rr.get("finish_reason"),
                "parsed_field_outcomes_equal": p_codes == r_codes,
                "primary_codes": p_codes,
                "recheck_codes": r_codes,
                "primary_wall_s": round(float(pr["wall_s"]), 4),
                "recheck_wall_s": round(float(rr["wall_s"]), 4),
                "primary_final_block_calls": pr.get("final_block_calls"),
                "recheck_final_block_calls": rr.get("final_block_calls"),
                "per_selected_position_state_comparison": _compare_selected_positions(pr.get("depth"), rr.get("depth")),
            }

    within_recheck_parity = (priv_plus_recheck.get("independent_recheck") or {}).get(
        "within_recheck_same_process_stock_vs_duplicate"
    )
    rc_base_prov = (
        ((priv_plus_recheck.get("independent_recheck") or {}).get("recheck_r4_score") or {})
        .get("checkpoint_provenance", {})
        .get("base_weight_provenance")
    )

    return {
        "counts_in_primary_estimate": False,
        "label": "RC",
        "page_id": first_page,
        "family_ordinal": OPAQUE_FAMILY_ORDINAL[first_page],
        "scope": "all",
        "revisions_and_hashes": {
            "public_recheck_freeze_commit": "9bd5b68b",
            "public_recheck_return_commit": "dc8a4006",
            "public_recheck_lease_commit": "c4d9d41f",
            "raw_jsonl_sha256": sha256_bytes(rc_bytes),
            "recheck_freeze_json_sha256": sha256_file(rc_frz_path),
            "worker_json_sha256": sha256_file(rc_wrk_path),
            "supervisor_json_sha256": sha256_file(rc_sup_path),
            "private_multiseg_plus_recheck_archive_sha256": sha256_file(PRIV / "primary-plus-recheck-multiseg-score.json"),
        },
        "base_weight_provenance": rc_base_prov,
        "resources": {
            "cold_load_s": round(float((rc_wrk.get("load") or {})["cold_load_s"]), 6),
            "allocated_after_load_gib": round((rc_wrk.get("load") or {})["allocated_after_load"] / GIB, 4),
            "worker_active_s": rc_wrk.get("active_s"),
            "supervisor_elapsed_s": rc_sup.get("elapsed_s"),
            "outer_elapsed_s": rc_ret.get("elapsed_supervisor_seconds"),
            "passes": rc_wrk.get("passes"),
            "excluded_warmup": {
                "page_id": rc_warm.get("page_id"),
                "wall_s": round(float(rc_warm["wall_s"]), 4),
                "n_tokens": rc_warm.get("n_tokens"),
                "status": rc_warm.get("status"),
            },
            "outer_wddm_whole_device": {
                "initial_free_MiB": rc_ret.get("initial_device_free_MiB"),
                "sampled_peak_used_MiB": rc_ret.get("sampled_whole_device_peak_used_MiB"),
                "sampled_min_free_MiB": rc_ret.get("sampled_whole_device_min_free_MiB"),
                "telemetry_samples": rc_ret.get("telemetry_samples"),
            },
        },
        "primary_vs_recheck_by_arm": vs_primary,
        "within_recheck_same_process_stock_vs_duplicate": within_recheck_parity,
        "all_6_arms_bitwise_identical_to_frozen_primary": all(
            v["raw_text_sha256_equal"] and v["token_ids_sha256_equal"] and v["parsed_field_outcomes_equal"]
            for v in vs_primary.values()
        ),
        "all_4_depth_arms_selected_positions_and_states_identical": all(
            v["per_selected_position_state_comparison"]["all_selected_positions_source_and_committed_states_equal"]
            for k, v in vs_primary.items()
            if not k.endswith("::stock")
        ),
        "epistemic_scope": (
            "Independent hardware recheck (label='RC') is excluded from the primary science denominator and "
            "verifies ONLY what it reproduces on hp_33b72c98812c (F1); it does not prove bitwise counterfactual "
            "equivalence for un-rechecked pages."
        ),
    }


def verify_redaction_strict(
    safe_obj: dict[str, Any],
    safe_text: str,
    truth_doc: dict[str, Any],
    reviewer_outcomes: dict[tuple[str, str, str], dict[str, dict[str, Any]]],
) -> dict[str, Any]:
    """Verify ZERO protected literals (truth values, private family names, extracted literals) leak into SAFE JSON."""
    protected: list[tuple[str, str]] = []
    for pid, pdoc in truth_doc["pages"].items():
        fam = pdoc.get("family") or pdoc.get("family_id") or pdoc.get("layout_family")
        if isinstance(fam, str) and len(fam) >= 3 and fam != pid:
            protected.append(("family_name", fam))
        for fld, fval in pdoc["fields"].items():
            lit = fval["value"] if isinstance(fval, dict) else fval
            if isinstance(lit, str) and len(lit.strip()) >= 2:
                protected.append((f"truth_{fld}", lit.strip()))
    seen_vals: set[str] = set()
    for cell_flds in reviewer_outcomes.values():
        for fobj in cell_flds.values():
            rv = fobj.get("_private_raw_value")
            if isinstance(rv, str) and len(rv.strip()) >= 3 and rv.strip() not in seen_vals:
                seen_vals.add(rv.strip())
                protected.append(("extracted_literal", rv.strip()))

    forbidden_keys = {"raw_text", "extracted_value", "truth_value", "literal", "candidate_value", "tokens", "token_ids"}
    leaks: list[str] = []
    strings_checked = 0

    def _is_64hex(s: str) -> bool:
        return len(s) == 64 and all(c in "0123456789abcdef" for c in s)

    def _walk(node: Any, path: str = "") -> None:
        nonlocal strings_checked
        if isinstance(node, dict):
            for k, v in node.items():
                if k in forbidden_keys:
                    leaks.append(f"forbidden_key:{path}.{k}")
                kl = str(k).lower()
                for kind, tok in protected:
                    if tok.lower() in kl:
                        leaks.append(f"key_leak:{kind}@{path}.{k}")
                _walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                _walk(v, f"{path}[{i}]")
        elif isinstance(node, str):
            strings_checked += 1
            sl = node.lower()
            if _is_64hex(sl):
                return
            for kind, tok in protected:
                if tok.lower() in sl:
                    leaks.append(f"str_leak:{kind}(len={len(tok)})@{path}")

    _walk(safe_obj, "root")
    has_currency = "$" in safe_text
    if leaks or has_currency:
        raise RuntimeError(f"REDACTION FAILED: leaks={leaks}, has_currency={has_currency}")
    return {
        "protected_literals_checked": len(protected),
        "non_hash_string_leaves_scanned": strings_checked,
        "leaks_found": 0,
        "currency_symbol_found": False,
        "redaction_verified": True,
    }


def main() -> int:
    # 1. Load private inputs & frozen private scorer outputs locally (NEVER printed raw!)
    truth_doc = prev_wrap.load_truth(SEAL / "truth.json", None)
    schedule = ms_wrap.load_schedule(BPC / "primary-schedule.json")
    assembled_bytes = (BPC / "assembled.jsonl").read_bytes()
    score_input_bytes = (BPC / "score-input.jsonl").read_bytes()
    freeze_doc = read_json(BPC / "predict-complete-freeze.json")
    plan0 = read_json(BPC / "predict-01" / "plan.json")
    seg1_wrk = read_json(BPC / "predict-resume-01" / "worker.json")
    seg1_sup = read_json(BPC / "predict-resume-01" / "supervisor.json")
    seg0_ret = read_json(INP / "recovery-supervision" / "returns" / "predict-01-r4.json")
    seg1_ret = git_show_json("94ac9aa7:docs/coordination/WP-0049/returns/predict-resume-01-r5.json")

    priv_multiseg = read_json(PRIV / "primary-multiseg-score.json")
    priv_r4_direct = read_json(PRIV / "primary-r4-direct-score.json")

    # 2. Verify byte-for-byte transport & exact numerical equivalence between multiseg and r4 direct
    parsed = ms_wrap.parse_and_audit_assembly(assembled_bytes, schedule, freeze_doc=freeze_doc)
    reconcil = ms_wrap.reconcile_with_coordinator_transport(
        assembled_bytes, schedule, parsed, BPC / "primary_score_input.py"
    )
    score_input_matches_coord_bytes = sha256_bytes(score_input_bytes) == reconcil["coord_projected_sha256"]
    lf_normalized_matches = parsed["projected_bytes"].replace(b"\r\n", b"\n") == score_input_bytes
    crlf_delta_bytes = len(parsed["projected_bytes"]) - len(score_input_bytes)
    score_input_matches_transport = bool(
        score_input_matches_coord_bytes and lf_normalized_matches and reconcil["all_36_records_field_by_field_equal"]
    )
    if not score_input_matches_transport:
        raise RuntimeError("score-input.jsonl differs from reconstructed transport projection!")

    # Verify exact numerical identity of pooled score between score_heldout_path_multiseg.py and score_heldout_path_r4.py
    multiseg_vs_r4_exact_match = (priv_multiseg["primary_pooled_r4"]["score"] == priv_r4_direct["score"])
    if not multiseg_vs_r4_exact_match:
        raise RuntimeError("score_heldout_path_multiseg pooled score differs from direct score_heldout_path_r4!")

    # 3. Compute detailed local reviewer outcomes & run author r4-author cli.py scorer locally
    rev_outcomes = compute_detailed_reviewer_field_outcomes(truth_doc, parsed["projected_rows"])
    author_doc, author_map = run_author_r4_scorer_locally(truth_doc, assembled_bytes, plan0)

    # 4. Complete reviewer-vs-author side-by-side comparison across all 72 cell-fields (ZERO literals!)
    discrepancies: list[dict[str, Any]] = []
    agree_count = 0
    total_cell_fields = 0
    for pid in REAL_PAGES:
        for ck in ("theta0-stock", "fitted"):
            for arm in ("stock", "duplicate", "repeat"):
                for fld in FIELDS:
                    total_cell_fields += 1
                    rc = rev_outcomes[(pid, ck, arm)][fld]["outcome"]
                    rr = rev_outcomes[(pid, ck, arm)][fld]["reason"]
                    ac_raw = author_map[(pid, ck, arm)][fld]["code"]
                    ac_norm = "Fl" if ac_raw == "F" else ac_raw
                    aw = author_map[(pid, ck, arm)][fld]["why"]
                    if rc == ac_norm:
                        agree_count += 1
                    else:
                        discrepancies.append(
                            {
                                "page_id": pid,
                                "family_ordinal": OPAQUE_FAMILY_ORDINAL[pid],
                                "checkpoint": ck,
                                "arm": arm,
                                "field": fld,
                                "reviewer_v1_1_code": rc,
                                "reviewer_v1_1_reason": rr,
                                "reviewer_v1_1_mechanisms": rev_outcomes[(pid, ck, arm)][fld]["mechanisms"],
                                "author_v2_code": ac_raw,
                                "author_v2_why": aw,
                                "adjudication": "pre_frozen_reviewer_v1_1_governs_without_tuning",
                            }
                        )

    # 5. Complete per-arm summary (6 preregistered arms, opaque page ordinals only)
    pooled_score = priv_multiseg["primary_pooled_r4"]["score"]
    arms_safe: dict[str, Any] = {}
    for ck in ("theta0-stock", "fitted"):
        for arm in ("stock", "duplicate", "repeat"):
            akey = f"{ck}::{arm}"
            arm_s = pooled_score["arms"][akey]
            per_page_codes = {
                pid: {
                    "ordinal": OPAQUE_FAMILY_ORDINAL[pid],
                    "segment": parsed["cell_to_segment"][(pid, ck, arm)],
                    "codes": {f: rev_outcomes[(pid, ck, arm)][f]["outcome"] for f in FIELDS},
                }
                for pid in REAL_PAGES
            }
            arms_safe[akey] = {
                "checkpoint": ck,
                "arm": arm,
                "actual_pages": 6,
                "unavailable_pages": 0,
                "denominator_families": arm_s["denominator_families"],
                "denominator_fields": arm_s["denominator_fields"],
                "counts": arm_s["counts"],
                "by_field": arm_s["by_field"],
                "rates": {k: round(float(v), 6) for k, v in arm_s["rates"].items()},
                "finish_reasons": arm_s["finish_reasons"],
                "per_page_opaque_outcomes": per_page_codes,
            }

    # 6. Complete paired comparisons (all 7 pairs + checkpoint x depth interaction I_S)
    pair_specs = [
        ("Delta_train_stock", ("theta0-stock", "stock"), ("fitted", "stock")),
        ("Delta_parity_frozen", ("theta0-stock", "stock"), ("theta0-stock", "duplicate")),
        ("Delta_parity_fitted", ("fitted", "stock"), ("fitted", "duplicate")),
        ("Delta_rep_frozen", ("theta0-stock", "duplicate"), ("theta0-stock", "repeat")),
        ("Delta_rep_fitted", ("fitted", "duplicate"), ("fitted", "repeat")),
        ("Delta_stock_to_rep_frozen", ("theta0-stock", "stock"), ("theta0-stock", "repeat")),
        ("Delta_stock_to_rep_fitted", ("fitted", "stock"), ("fitted", "repeat")),
    ]
    paired_safe = {
        name: compute_pair_comparison_safe(rev_outcomes, parsed["cell_to_segment"], a, b, REAL_PAGES)
        for name, a, b in pair_specs
    }

    # Interaction I_S: (fitted repeat - fitted dup) - (theta0 repeat - theta0 dup) per family
    i_s_diffs = [
        paired_safe["Delta_rep_fitted"]["family_level_and_lofo"]["family_diffs"][pid]
        - paired_safe["Delta_rep_frozen"]["family_level_and_lofo"]["family_diffs"][pid]
        for pid in REAL_PAGES
    ]
    interaction_i_s = {
        "definition": "(fitted::repeat - fitted::duplicate) - (theta0-stock::repeat - theta0-stock::duplicate)",
        "parity_admissible_with_receipts": priv_multiseg["primary_pooled_r4"]["score"]["interactions"]["I_S"].get(
            "parity_admissible_with_receipts"
        ),
        "family_level_and_lofo": _lofo_stats(i_s_diffs, REAL_PAGES),
        "sign_flip_exact": _exact_sign_flip_two_sided(i_s_diffs),
    }

    # 7. Process-boundary stratified summary (pages 1-3 cross-process vs pages 4-6 same-process)
    strat_raw = priv_multiseg["process_boundary_stratification"]
    strat_pages_cross = REAL_PAGES[:3]
    strat_pages_same = REAL_PAGES[3:]
    stratified_pairs = {
        "cross_process_pages_1_to_3": {
            "page_ids": strat_pages_cross,
            "ordinals": [OPAQUE_FAMILY_ORDINAL[p] for p in strat_pages_cross],
            "pairs": {
                name: compute_pair_comparison_safe(rev_outcomes, parsed["cell_to_segment"], a, b, strat_pages_cross)
                for name, a, b in pair_specs
            },
            "parity_checks": strat_raw["strata"]["cross_process_stock_vs_depth"]["normative_v1_1_score"]["parity_checks"],
        },
        "same_process_pages_4_to_6": {
            "page_ids": strat_pages_same,
            "ordinals": [OPAQUE_FAMILY_ORDINAL[p] for p in strat_pages_same],
            "pairs": {
                name: compute_pair_comparison_safe(rev_outcomes, parsed["cell_to_segment"], a, b, strat_pages_same)
                for name, a, b in pair_specs
            },
            "parity_checks": strat_raw["strata"]["same_process_all_arms"]["normative_v1_1_score"]["parity_checks"],
        },
    }

    # 8. Workload, timings, memory, and free-running divergence
    workload = build_workload_and_timing_audit(parsed, seg0_ret, seg1_ret, seg1_wrk, seg1_sup)

    # 9. Explicit F3-F7 audit on actual held-out rows
    depth_cells = [c for c in workload["per_cell_execution_order"] if c["arm"] in ("duplicate", "repeat")]
    p1_cells = [c for c in workload["per_cell_execution_order"] if c["page_id"] == REAL_PAGES[0]]
    f3_f7_audit = {
        "F3_strict_branch_equal_all_zero_selected": {
            "min_n_selected_across_24_depth_cells": min(c["n_selected"] for c in depth_cells),
            "zero_selected_cells_count": sum(1 for c in depth_cells if c["n_selected"] == 0),
            "triggered_on_heldout": any(c["n_selected"] == 0 for c in depth_cells),
        },
        "F4_halt_and_alias_invariants": {
            "status_length_cells_count": sum(1 for c in workload["per_cell_execution_order"] if c["status"] == "length"),
            "status_halted_cells_count": sum(1 for c in workload["per_cell_execution_order"] if c["status"] == "halted"),
            "status_error_cells_count": sum(1 for c in workload["per_cell_execution_order"] if c["status"] == "error"),
            "all_duplicate_branch_equal_all_true": all(c["branch_equal_all"] is True for c in depth_cells if c["arm"] == "duplicate"),
            "all_depth_one_entry_per_position_true": all(c["one_entry_per_position"] is True for c in depth_cells),
            "all_depth_alias_restored_all_true": all(c["alias_restored_all"] is True for c in depth_cells),
            "all_depth_calls_identity_true": all(c["calls_identity"] is True for c in depth_cells),
        },
        "F5_recheck_page1_wall_and_tokens": {
            "page1_id": REAL_PAGES[0],
            "page1_6arm_wall_s_sum": round(sum(c["wall_s"] for c in p1_cells), 4),
            "page1_max_tokens": max(c["n_tokens"] for c in p1_cells),
            "recheck_wall_cap_s": 600,
        },
        "F6_author_v2_vs_reviewer_v1_1_binder_discrepancies": {
            "constructed_stress_differences_from_ed4a4998": "7/8 constructed cases differed",
            "heldout_total_cell_fields": total_cell_fields,
            "heldout_agreements": agree_count,
            "heldout_discrepancies_count": len(discrepancies),
            "discrepancies": discrepancies,
            "author_counts_by_group": author_doc["counts"],
        },
        "F7_packet_budget_actual": {
            "dev_finished_passes": 73,
            "seg0_predict_01_claim_c_passes": 8,
            "seg0_predict_01_preserved_r4_fallback_passes": 37,
            "seg1_predict_resume_01_actual_passes": 31,
            "cumulative_passes_proven_after_primary": 112,
            "cumulative_passes_fallback_after_primary": 141,
            "packet_pass_cap": 120,
            "remaining_passes_for_separate_recheck": 8,
            "cumulative_outer_elapsed_s_actual": round(2353.405999999988 + 409.0780000000086 + 2432.265000000014, 3),
            "packet_wall_cap_s": 14400,
        },
    }

    recheck_audit: dict[str, Any] | None = None
    if RECHECK_DIR.exists() and (PRIV / "primary-plus-recheck-multiseg-score.json").exists():
        priv_plus_rc = read_json(PRIV / "primary-plus-recheck-multiseg-score.json")
        # Confirm adding recheck did NOT change primary pooled score by a single bit!
        if priv_plus_rc["primary_pooled_r4"]["score"] != priv_multiseg["primary_pooled_r4"]["score"]:
            raise RuntimeError("Primary pooled score changed when recheck was attached!")
        recheck_audit = build_isolated_recheck_audit(
            truth_doc,
            parsed["original_h_rows"],
            parsed["cell_to_segment"],
            rev_outcomes,
            RECHECK_DIR,
            priv_plus_rc,
        )

    safe_report = {
        "schema": "wp49-primary-blind-score-safe/1",
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "reviewer": "eld-rd-reviewer",
        "model_disclosure": "Gemini 4 Neon (extra-high effort)",
        "recheck_transfer_present_at_primary_audit": RECHECK_DIR.exists(),
        "recheck_note": (
            "Independent first-page hardware recheck (recheck-01-r5, frozen at 9bd5b68b) arrived and is audited "
            "strictly separately under independent_hardware_recheck (label='RC', counts_in_primary_estimate=false). "
            "All primary tables remain 100% independent of recheck."
            if recheck_audit is not None
            else "review/inputs/blind-recheck was absent during primary scoring; primary evaluation is strictly independent of recheck."
        ),
        "revisions_and_hashes": {
            "public_complete_freeze_commit": "11a0fb0f23169c2940130e5e16fac2d44de4a0fa",
            "scientific_candidate_commit": "001e1aa32b1c4f53839359c95a403689a46dbecd",
            "operational_recovery_commit": "cfc96f2708319933650b8d706fca5f46c49d9408",
            "coordinator_transport_commit": "a8ef25aa165811a3dc82b8c3f97ccf02be7b1acf",
            "reviewer_custody_commit": "aa61ce8ab40c617306d8bf9fedb9813118218362",
            "reviewer_r4_freeze_commit": "ed4a4998e2cbc893ad8c29c5127399488bbc4f4a",
            "reviewer_multiseg_freeze_commit": "5bfa493ca09993f640fed3b7602978e567b5f6a4",
            "assembled_jsonl_sha256": sha256_file(BPC / "assembled.jsonl"),
            "score_input_jsonl_sha256": sha256_file(BPC / "score-input.jsonl"),
            "seg0_predict_01_raw_sha256": sha256_file(BPC / "predict-01" / "raw.jsonl"),
            "seg1_predict_resume_01_raw_sha256": sha256_file(BPC / "predict-resume-01" / "raw.jsonl"),
            "predict_complete_freeze_json_sha256": sha256_file(BPC / "predict-complete-freeze.json"),
            "primary_transport_receipt_sha256": sha256_file(BPC / "primary-transport-receipt.json"),
            "private_multiseg_score_archive_sha256": sha256_file(PRIV / "primary-multiseg-score.json"),
            "private_r4_direct_score_archive_sha256": sha256_file(PRIV / "primary-r4-direct-score.json"),
            "private_author_cli_score_archive_sha256": sha256_file(OUT_AUTHOR_PRIV),
        },
        "transport_and_provenance_audit": {
            "commitments_verified_pages": 6,
            "assembled_lines": parsed["assembly_lines"],
            "segments": parsed["segment_count"],
            "charge_events": parsed["event_count"],
            "excluded_warmups": parsed["warmup_count"],
            "primary_h_rows": parsed["primary_h_rows_count"],
            "phase_alias_only_rows": parsed["phase_alias_only_count"],
            "coordinator_transport_reconciled": reconcil,
            "score_input_matches_coord_transport_bytes_exact": score_input_matches_coord_bytes,
            "score_input_matches_multiseg_lf_normalized_bytes": lf_normalized_matches,
            "multiseg_preserved_seg0_crlf_delta_bytes": crlf_delta_bytes,
            "multiseg_wrapper_matches_r4_direct_exactly": multiseg_vs_r4_exact_match,
            "multisegment_provenance": priv_multiseg["multisegment_provenance"],
            "dev_depth_receipts": priv_multiseg["primary_pooled_r4"]["dev_depth_receipts"],
        },
        "admissibility": {
            "stock_train_contrast_independent_of_depth": priv_multiseg["primary_pooled_r4"]["stock_train_contrast_independent_of_depth"],
            "pooled_parity_checks": pooled_score["parity_checks"],
            "receipt_supported_parity": priv_multiseg["primary_pooled_r4"]["receipt_supported_parity"],
            "interpretable_repeat_checkpoints": [
                ck
                for ck, v in priv_multiseg["primary_pooled_r4"]["receipt_supported_parity"].items()
                if v.get("repeat_efficacy_admissible_with_receipts") is True
            ],
        },
        "arms": arms_safe,
        "paired_comparisons": paired_safe,
        "interaction_I_S": interaction_i_s,
        "process_boundary_stratification": {
            "cross_process_stock_vs_depth_pairs": strat_raw["cross_process_stock_vs_depth_pairs"],
            "same_process_all_arms_pairs": strat_raw["same_process_all_arms_pairs"],
            "pair_level_bitwise_table": strat_raw["page_checkpoint_pairs"],
            "stratified_contrasts": stratified_pairs,
        },
        "workload_and_resources": workload,
        "f3_through_f7_and_author_comparison": f3_f7_audit,
        "independent_hardware_recheck": recheck_audit,
        "post_execution_integrity_and_compute_inventory": {
            "post_execution_integrity_commit": "cdd6fa37",
            "compute_inventory_commit": "67e7094a",
            "measured_native_passes_total": 118,
            "maximum_started_passes_total": 119,
            "packet_pass_cap": 120,
            "total_outer_supervised_seconds": 5664.937,
            "packet_wall_cap_s": 14400,
            "post_run_18_model_objects_unchanged": True,
            "post_run_3_runtime_sources_unchanged": True,
        },
        "measurement_scope_and_limits": {
            "measurement_unit": "Whole-literal reading/binding of 2 assigned fields (Reference, Amount) across 6 synthetic out-of-distribution layout families (m=6 families, N=12 assigned fields per arm).",
            "distinction": "Evaluates whole-literal extraction and structural binding against sealed synthetic truth; does NOT evaluate downstream posting logic or any physical customer/product workflow.",
            "fixed_sample_limits": "Fixed finite sample m=6 independent families (N=12 fields). Minimum attainable two-sided sign-flip p-value across 2^6=64 assignments is 0.03125; McNemar p-values treat fields as paired trials and do not substitute for multi-document generalization.",
            "segment_0_missing_fields": "Segment 0 (predict-01) has no inner worker.json, supervisor.json, per-process postflight, or cold_load_s; never inferred or backfilled from Segment 1.",
            "process_boundary_disclosure": "Pages 1-3 (6 page|checkpoint pairs) compare Segment 0 stock against Segment 1 duplicate/repeat; pages 4-6 run all 6 arms in Segment 1. Both pooled and stratified results are reported.",
        },
    }

    safe_text = json.dumps(safe_report, indent=2, sort_keys=False) + "\n"
    redaction = verify_redaction_strict(safe_report, safe_text, truth_doc, rev_outcomes)
    safe_report["redaction_audit"] = redaction
    safe_text_final = json.dumps(safe_report, indent=2, sort_keys=False) + "\n"
    # Re-verify after embedding redaction_audit
    verify_redaction_strict(safe_report, safe_text_final, truth_doc, rev_outcomes)
    OUT_SAFE_JSON.write_text(safe_text_final, encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "PRIMARY_BLIND_AUDIT_COMPLETE",
                "safe_json": str(OUT_SAFE_JSON),
                "safe_json_sha256": sha256_file(OUT_SAFE_JSON),
                "redaction_audit": redaction,
                "arm_counts": {k: v["counts"] for k, v in arms_safe.items()},
                "receipt_supported_parity": {
                    k: v["repeat_efficacy_admissible_with_receipts"]
                    for k, v in priv_multiseg["primary_pooled_r4"]["receipt_supported_parity"].items()
                },
                "author_vs_reviewer_discrepancies": len(discrepancies),
                "witnessed_repeat_divergence_pairs": workload["free_running_workload_divergence"][
                    "witnessed_repeat_vs_duplicate_divergence_pairs"
                ],
                "unmatched_total_workload_pairs": workload["free_running_workload_divergence"][
                    "unmatched_total_workload_pairs"
                ],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
