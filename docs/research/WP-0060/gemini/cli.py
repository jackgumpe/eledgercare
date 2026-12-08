"""Stdlib CLI and programmatic interface for WP-0060 challenges, captures, and comparisons.

Supports:
- score-challenges: score Fable input-only JSON cases (kind='stream' and kind='pairs')
- score-capture: score real-capture qualification and/or scored rows distinctly
- compare: keyed comparison producing minimal witnesses for every disagreement
- hash-files: compute deterministic SHA-256 hashes over files (relative paths)
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from gemini.phase_constructor import (
        CRC_BLOCK_CALLS,
        construct_phase_window,
        construct_row,
        evaluate_qualification,
    )
    from gemini.randomization import (
        DEFAULT_ALPHA,
        DEFAULT_MIN_EFFECT_MS,
        DEFAULT_N_PAIRS,
        evaluate_multiple_endpoints,
        parse_exact_rational,
    )
else:
    from .phase_constructor import (
        CRC_BLOCK_CALLS,
        construct_phase_window,
        construct_row,
        evaluate_qualification,
    )
    from .randomization import (
        DEFAULT_ALPHA,
        DEFAULT_MIN_EFFECT_MS,
        DEFAULT_N_PAIRS,
        evaluate_multiple_endpoints,
        parse_exact_rational,
    )


def load_json_exact(path: Path) -> Any:
    """Load JSON parsing decimal floats directly as exact Fractions (no binary float drift)."""
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Fraction)


def _json_default(obj: Any) -> Any:
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def dump_json_deterministic(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, default=_json_default) + "\n"


def _extract_case_metadata(case: Dict[str, Any], known_keys: frozenset[str]) -> Dict[str, Any]:
    meta: Dict[str, Any] = {}
    if isinstance(case.get("metadata"), dict):
        meta.update(case["metadata"])
    for key, val in case.items():
        if key not in known_keys and key != "metadata":
            meta[key] = val
    return meta


def score_stream_case(case: Dict[str, Any]) -> Dict[str, Any]:
    """Score one Fable input-only 'stream' case (default 1000 Hz, map_lo=0, map_hi=0)."""
    known_keys = frozenset(
        {
            "id",
            "kind",
            "events",
            "windows",
            "phases",
            "window_names",
            "freq",
            "map_lo",
            "map_hi",
            "t0",
            "t1",
            "lifetime_clock",
        }
    )
    case_id = case.get("id")
    meta = _extract_case_metadata(case, known_keys)

    freq = case.get("freq", 1000)
    map_lo = case.get("map_lo", 0)
    map_hi = case.get("map_hi", 0)
    t0 = case.get("t0")
    t1 = case.get("t1")
    lifetime_clock = case.get("lifetime_clock", "worker")
    events = case.get("events", [])

    try:
        if "windows" in case and case["windows"] is not None:
            raw_windows = case["windows"]
            raw_names = case.get("window_names")
            if raw_names is not None and len(raw_names) == len(raw_windows):
                win_items = list(zip(raw_names, raw_windows))
            else:
                win_items = [(f"window_{i}", w) for i, w in enumerate(raw_windows)]
        elif "phases" in case and case["phases"] is not None:
            win_items = [
                (ph["name"], [ph["start"], ph["end"]]) for ph in case["phases"]
            ]
        else:
            raise ValueError("Stream case missing 'windows' (or 'phases')")

        per_window: List[Dict[str, Any]] = []
        all_windows: List[List[int]] = []
        for w_name, win in win_items:
            res = construct_phase_window(
                events=events,
                windows=[win],
                freq=freq,
                map_lo=map_lo,
                map_hi=map_hi,
                t0=t0,
                t1=t1,
                lifetime_clock=lifetime_clock,
            )
            res["name"] = w_name
            per_window.append(res)
            all_windows.append(list(win))

        union_result: Optional[Dict[str, Any]] = None
        if all_windows:
            union_result = construct_phase_window(
                events=events,
                windows=all_windows,
                freq=freq,
                map_lo=map_lo,
                map_hi=map_hi,
                t0=t0,
                t1=t1,
                lifetime_clock=lifetime_clock,
            )

        return {
            "id": case_id,
            "kind": "stream",
            "valid_case": True,
            "freq_hz": freq,
            "map_lo_ticks": map_lo,
            "map_hi_ticks": map_hi,
            "lifetime": {"t0": t0, "t1": t1, "clock": lifetime_clock},
            "windows": per_window,
            "union": union_result,
            "metadata": meta,
        }
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "id": case_id,
            "kind": "stream",
            "valid_case": False,
            "error": str(exc),
            "metadata": meta,
        }


def score_pairs_case(case: Dict[str, Any]) -> Dict[str, Any]:
    """Score one Fable input-only 'pairs' case with exact balanced schedules."""
    known_keys = frozenset(
        {"id", "kind", "rows", "expected_pairs", "alpha", "min_effect_ms"}
    )
    case_id = case.get("id")
    meta = _extract_case_metadata(case, known_keys)

    try:
        rows = case.get("rows")
        if not isinstance(rows, list):
            raise ValueError("Pairs case missing list field 'rows'")
        expected_pairs = case.get("expected_pairs", DEFAULT_N_PAIRS)
        alpha = parse_exact_rational(case.get("alpha", DEFAULT_ALPHA), "alpha")
        min_effect_ms = parse_exact_rational(
            case.get("min_effect_ms", DEFAULT_MIN_EFFECT_MS), "min_effect_ms"
        )
        result = evaluate_multiple_endpoints(
            rows=rows,
            expected_pairs=expected_pairs,
            alpha=alpha,
            min_effect_ms=min_effect_ms,
            metadata=meta,
        )
        return {
            "id": case_id,
            "kind": "pairs",
            "valid_case": True,
            "result": result,
            "metadata": meta,
        }
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "id": case_id,
            "kind": "pairs",
            "valid_case": False,
            "error": str(exc),
            "metadata": meta,
        }


def score_challenge_payload(payload: Any) -> Dict[str, Any]:
    """Score a Fable input-only challenge fixture payload ({cases:[...]} or [...])."""
    if isinstance(payload, dict) and isinstance(payload.get("cases"), list):
        cases = payload["cases"]
        top_meta = {k: v for k, v in payload.items() if k != "cases"}
    elif isinstance(payload, list):
        cases = payload
        top_meta = {}
    else:
        raise ValueError("Challenge fixture JSON must be a list of cases or {'cases': [...]}")

    scored: List[Dict[str, Any]] = []
    seen_ids: set[Any] = set()
    duplicate_ids: List[Any] = []

    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            scored.append(
                {
                    "id": f"__index_{idx}",
                    "kind": None,
                    "valid_case": False,
                    "error": f"Case at index {idx} is not an object",
                }
            )
            continue
        cid = case.get("id")
        if cid in seen_ids:
            duplicate_ids.append(cid)
        seen_ids.add(cid)

        kind = case.get("kind")
        if kind == "stream":
            scored.append(score_stream_case(case))
        elif kind == "pairs":
            scored.append(score_pairs_case(case))
        else:
            scored.append(
                {
                    "id": cid,
                    "kind": kind,
                    "valid_case": False,
                    "error": f"Unsupported challenge case kind: {kind!r}",
                }
            )

    return {
        "schema": "wp-0060-challenge-scores/v1",
        "case_count": len(scored),
        "duplicate_case_ids": duplicate_ids,
        "suite_metadata": top_meta,
        "cases": scored,
    }


def score_capture_payload(
    payload: Dict[str, Any],
    *,
    lifetime_clock: str = "worker",
    block_calls: int = CRC_BLOCK_CALLS,
    expected_pairs: int = DEFAULT_N_PAIRS,
    alpha: Fraction = DEFAULT_ALPHA,
    min_effect_ms: Fraction = DEFAULT_MIN_EFFECT_MS,
) -> Dict[str, Any]:
    """Score real-capture qualification and/or scored rows while keeping them strictly distinct.

    Expected payload object keys (either or both may be present):
    - qualification: list of qualification rows (each with 'arm' and row schema)
    - scored: list of scored rows (each with 'pair', 'period', 'arm', optional 'valid', and row schema)
    """
    if not isinstance(payload, dict):
        raise ValueError("Capture payload must be a JSON object with 'qualification' and/or 'scored'")

    if "qualification" not in payload and "scored" not in payload:
        raise ValueError("Capture payload must contain 'qualification' and/or 'scored'")

    output: Dict[str, Any] = {
        "schema": "wp-0060-capture-scores/v1",
        "qualification_and_scored_distinct": True,
    }

    qual_ids: set[str] = set()
    if "qualification" in payload and payload["qualification"] is not None:
        qual_rows = payload["qualification"]
        if not isinstance(qual_rows, list):
            raise ValueError("'qualification' must be a list of rows")
        qual_ids = {str(r.get("id")) for r in qual_rows if isinstance(r, dict)}
        output["qualification"] = evaluate_qualification(
            qual_rows,
            block_calls=block_calls,
            lifetime_clock=lifetime_clock,
        )

    if "scored" in payload and payload["scored"] is not None:
        scored_rows = payload["scored"]
        if not isinstance(scored_rows, list):
            raise ValueError("'scored' must be a list of rows")

        constructed_runs: List[Dict[str, Any]] = []
        pair_input_rows: List[Dict[str, Any]] = []
        overlap_ids: List[str] = []

        for row in scored_rows:
            rid = str(row.get("id"))
            if rid in qual_ids:
                overlap_ids.append(rid)

            constructed = construct_row(
                row,
                lifetime_clock=lifetime_clock,
                block_calls=block_calls,
                verify_work_contract=True,
            )
            ep_exact = constructed["endpoints_exact"]
            row_valid = bool(row.get("valid", True)) and constructed["valid_structure"]
            failure_reason = row.get("failure_reason")
            if not row_valid and not failure_reason and constructed["issues"]:
                failure_reason = "; ".join(constructed["issues"])

            clean_constructed = {
                k: v for k, v in constructed.items() if k != "endpoints_exact"
            }
            clean_constructed["pair"] = row.get("pair")
            clean_constructed["period"] = row.get("period")
            clean_constructed["arm"] = row.get("arm")
            clean_constructed["effective_valid"] = row_valid
            constructed_runs.append(clean_constructed)

            pair_input_rows.append(
                {
                    "id": row.get("id"),
                    "pair": row.get("pair"),
                    "period": row.get("period"),
                    "arm": row.get("arm"),
                    "valid": row_valid,
                    "failure_reason": failure_reason,
                    "elapsed": ep_exact["elapsed"],
                    "blocked": ep_exact["blocked"],
                }
            )

        inference = evaluate_multiple_endpoints(
            pair_input_rows,
            expected_pairs=expected_pairs,
            alpha=alpha,
            min_effect_ms=min_effect_ms,
        )
        if overlap_ids:
            inference["confirmatory_complete"] = False
            inference["joint_outcome"] = "incomplete_confirmatory"
            inference["failures"]["completeness_issues"].append(
                f"Qualification run IDs mixed into scored rows: {overlap_ids}"
            )
            output["qualification_and_scored_distinct"] = False

        output["scored"] = {
            "runs": constructed_runs,
            "inference": inference,
            "qualification_id_overlap": overlap_ids,
        }

    return output


def _deep_compare(
    mine: Any,
    other: Any,
    path: str,
    witnesses: List[Dict[str, Any]],
    *,
    ignore_keys: frozenset[str] = frozenset({"approx", "sweep_breakpoints", "lifetime_subranges"}),
) -> None:
    if isinstance(mine, dict) and isinstance(other, dict):
        all_keys = sorted(set(mine.keys()) | set(other.keys()))
        for k in all_keys:
            if k in ignore_keys:
                continue
            sub = f"{path}.{k}" if path else str(k)
            if k not in mine:
                witnesses.append({"path": sub, "kind": "missing_in_mine", "mine": None, "other": other[k]})
            elif k not in other:
                witnesses.append({"path": sub, "kind": "missing_in_other", "mine": mine[k], "other": None})
            else:
                _deep_compare(mine[k], other[k], sub, witnesses, ignore_keys=ignore_keys)
    elif isinstance(mine, list) and isinstance(other, list):
        if len(mine) != len(other):
            witnesses.append(
                {
                    "path": path,
                    "kind": "length_mismatch",
                    "mine": len(mine),
                    "other": len(other),
                }
            )
            return
        for i, (m_item, o_item) in enumerate(zip(mine, other)):
            _deep_compare(m_item, o_item, f"{path}[{i}]", witnesses, ignore_keys=ignore_keys)
    else:
        if mine != other:
            witnesses.append({"path": path, "kind": "value_mismatch", "mine": mine, "other": other})


def _index_by_id(items: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    return {str(item.get("id")): item for item in items if isinstance(item, dict)}


def compare_returns(mine: Dict[str, Any], other: Dict[str, Any]) -> Dict[str, Any]:
    """Compare two WP-0060 return payloads by key and emit minimal witnesses for disagreements."""
    witnesses: List[Dict[str, Any]] = []
    compared_sections: List[str] = []

    # 1. Challenge cases comparison (keyed by case id)
    if "cases" in mine or "cases" in other:
        compared_sections.append("cases")
        m_cases = _index_by_id(mine.get("cases", []))
        o_cases = _index_by_id(other.get("cases", []))
        for cid in sorted(set(m_cases.keys()) | set(o_cases.keys())):
            if cid not in m_cases:
                witnesses.append({"path": f"cases[{cid}]", "kind": "missing_in_mine", "mine": None, "other": o_cases[cid].get("kind")})
            elif cid not in o_cases:
                witnesses.append({"path": f"cases[{cid}]", "kind": "missing_in_other", "mine": m_cases[cid].get("kind"), "other": None})
            else:
                _deep_compare(m_cases[cid], o_cases[cid], f"cases[{cid}]", witnesses)

    # 2. Real-capture qualification comparison (keyed by run id)
    if "qualification" in mine or "qualification" in other:
        compared_sections.append("qualification")
        mq = mine.get("qualification") or {}
        oq = other.get("qualification") or {}
        _deep_compare(mq.get("qualified"), oq.get("qualified"), "qualification.qualified", witnesses)
        m_runs = _index_by_id(mq.get("runs", []))
        o_runs = _index_by_id(oq.get("runs", []))
        for rid in sorted(set(m_runs.keys()) | set(o_runs.keys())):
            if rid not in m_runs:
                witnesses.append({"path": f"qualification.runs[{rid}]", "kind": "missing_in_mine", "mine": None, "other": "present"})
            elif rid not in o_runs:
                witnesses.append({"path": f"qualification.runs[{rid}]", "kind": "missing_in_other", "mine": "present", "other": None})
            else:
                _deep_compare(m_runs[rid], o_runs[rid], f"qualification.runs[{rid}]", witnesses)

    # 3. Real-capture scored comparison (keyed by run id + pair/endpoint inference)
    if "scored" in mine or "scored" in other:
        compared_sections.append("scored")
        ms = mine.get("scored") or {}
        os_ = other.get("scored") or {}
        m_runs = _index_by_id(ms.get("runs", []))
        o_runs = _index_by_id(os_.get("runs", []))
        for rid in sorted(set(m_runs.keys()) | set(o_runs.keys())):
            if rid not in m_runs:
                witnesses.append({"path": f"scored.runs[{rid}]", "kind": "missing_in_mine", "mine": None, "other": "present"})
            elif rid not in o_runs:
                witnesses.append({"path": f"scored.runs[{rid}]", "kind": "missing_in_other", "mine": "present", "other": None})
            else:
                _deep_compare(m_runs[rid], o_runs[rid], f"scored.runs[{rid}]", witnesses)
        _deep_compare(ms.get("inference"), os_.get("inference"), "scored.inference", witnesses)

    # Fallback generic dict comparison if neither challenge nor capture schema
    if not compared_sections:
        compared_sections.append("root")
        _deep_compare(mine, other, "", witnesses)

    return {
        "exact_match": len(witnesses) == 0,
        "compared_sections": compared_sections,
        "disagreement_count": len(witnesses),
        "witnesses": witnesses,
    }


def hash_relative_files(base_dir: Path, rel_paths: Sequence[str]) -> List[Dict[str, Any]]:
    """Compute SHA-256 and byte length for each file relative to base_dir."""
    entries: List[Dict[str, Any]] = []
    for rel in sorted(rel_paths):
        norm_rel = rel.replace("\\", "/")
        full = base_dir / norm_rel
        data = full.read_bytes()
        entries.append(
            {
                "path": norm_rel,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    return entries


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wp0060-gemini",
        description="WP-0060 independent CPU phase constructor and exact randomization CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ch = sub.add_parser("score-challenges", help="Score Fable input-only challenge fixture JSON.")
    p_ch.add_argument("input_json", help="Path to challenge fixture JSON file.")
    p_ch.add_argument("-o", "--output", help="Optional output JSON path (stdout if omitted).")

    p_cap = sub.add_parser("score-capture", help="Score real-capture qualification/scored JSON.")
    p_cap.add_argument("input_json", help="Path to capture JSON file.")
    p_cap.add_argument("-o", "--output", help="Optional output JSON path (stdout if omitted).")
    p_cap.add_argument(
        "--lifetime-clock",
        choices=("worker", "trace"),
        default="worker",
        help="Clock domain for t0/t1 lifetime bounds (default: worker).",
    )
    p_cap.add_argument(
        "--block-calls",
        type=int,
        default=CRC_BLOCK_CALLS,
        help=f"CRC calls per compute block (default: {CRC_BLOCK_CALLS}).",
    )

    p_cmp = sub.add_parser("compare", help="Compare two keyed return JSON files.")
    p_cmp.add_argument("mine_json", help="Path to independent reviewer output JSON.")
    p_cmp.add_argument("other_json", help="Path to chair or reference output JSON.")
    p_cmp.add_argument("-o", "--output", help="Optional output diff JSON path.")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.command == "score-challenges":
        payload = load_json_exact(Path(args.input_json))
        result = score_challenge_payload(payload)
    elif args.command == "score-capture":
        payload = load_json_exact(Path(args.input_json))
        result = score_capture_payload(
            payload,
            lifetime_clock=args.lifetime_clock,
            block_calls=args.block_calls,
        )
    elif args.command == "compare":
        mine = load_json_exact(Path(args.mine_json))
        other = load_json_exact(Path(args.other_json))
        result = compare_returns(mine, other)
    else:
        parser.error(f"Unknown command: {args.command}")
        return 2

    text = dump_json_deterministic(result)
    if getattr(args, "output", None):
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
