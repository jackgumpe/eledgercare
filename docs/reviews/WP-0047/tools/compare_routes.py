"""Post-comparison unit summary across both WP-0047 Stage-1a routes and both scorers (offline only).

eld-rd-reviewer. Rows are labelled by provenance:
  native_inline_author_scorer   : results.json written inside each live run by the shared r2 collector
  offline_rescore_author_scorer : the author's frozen r2 score-run re-executed by the reviewer (disjoint output)
  reviewer_frozen_check         : the reviewer's frozen check.py on its OWN route (blind expectations)
  reviewer_cross_check          : the same frozen check.py on the AUTHOR's raw route (post-opening; role-root atoms flagged)
Each row records verdicts, full conflict/missing key lists, earliest findings, and two agreements:
full-record (against that scorer's own frozen records) and projected (verdict only).
    python -I -S -B compare_routes.py --own-check <file> --own-run <dir> --peer-check <file> --peer-run <dir> \
        --peer-rescore <file> --own-rescore <file> --peer-schema <author r2 expected-live-schema.json> --claims <file> --out <public json>
"""
import argparse
import json
import re
from pathlib import Path

REV = Path(__file__).resolve().parent.parent
UNITS = ["u01", "u02", "c01", "c02", "c03"]
A5 = {"cpu.env.os_passthrough_frozen::PATHEXT.child_env", "cpu.env.os_passthrough_frozen::PATHEXT.supervisor_env"}
ROLE_ROOT = {"cpu.route_rehearsal::entry_script", "cpu.entry.coordinator_roots_manifest::manifest_sha256"}
LEAK = re.compile(r"(?i)[A-Z]:[\\/]|\\Users\\|/Users/|" + re.escape(Path.home().name) + r"|eLedgerCare-(Speed|Q0)|Asp\.net")


def load(p):
    return json.loads(Path(p).read_bytes())


def reviewer_rows(check, label):
    exp = load(REV / "expectations" / "units.json")["units"]
    rows = {}
    for u in check["units"]:
        e, c, m = exp[u["unit"]], set(u["conflict_keys"]), set(u["missing_keys"])
        must, may = set(e["must_conflicts"]), set(e["may_conflicts"])
        extra = sorted(c - must - may)
        rows[u["unit"]] = {"verdict": u["verdict"], "expected": e["verdict"], "conflict_keys": u["conflict_keys"],
                           "missing_keys": u["missing_keys"], "first_conflict": u["first_conflict"],
                           "first_finding": u["first_finding"],
                           "full_record_match": u["verdict"] == e["verdict"] and must <= c <= must | may and m == set(e["must_missing"]),
                           "projected_verdict_match": u["verdict"] == e["verdict"],
                           "extra_conflicts": extra,
                           "extra_classified": {k: ("A5_session_drift" if k in A5 else "role_root" if k in ROLE_ROOT else "unexplained")
                                                for k in extra}}
    return {"provenance": label, "units": {u: rows[u] for u in UNITS}, "route_verdict": check["route"]["stage1a_route_verdict"],
            "controls": {k: v["status"] for k, v in check["route"]["control_records"].items()}}


def author_rows(res, schema, label):
    exp = schema["expected_per_unit_records"]
    rows = {}
    for u in UNITS:
        s, e = res["units"][u], exp[u]
        rows[u] = {"verdict": s["verdict"], "expected": e["verdict"], "conflict_keys": s["conflict_keys"],
                   "missing_keys": s["missing_keys"], "first_conflict": s["first_conflict"], "first_finding": s["first_finding"],
                   "full_record_match": res["control_records"][u]["status"] == "P",
                   "projected_verdict_match": s["verdict"] == e["verdict"],
                   "original_register_compatibility": s.get("details", {}).get("original_register_compatibility")}
    return {"provenance": label, "units": rows, "route_verdict": res["stage1a_route_verdict"],
            "route_qualified_stage1a": res["route_qualified_stage1a"],
            "controls": {k: v["status"] for k, v in res["control_records"].items()}}


def timings(run):
    cap = load(Path(run) / "capacities.json")
    return {"collector_elapsed_wall_s": cap["elapsed_wall_s"], "preflight_s": cap["preflight_s"],
            "unit_elapsed_s": {t["unit_id"]: t["elapsed_s"] for t in cap["unit_timings"]},
            "started_utc": cap["started_utc"], "ended_utc": cap["ended_utc"], "peak_job_commit_bytes": cap["peak_job_commit_bytes"],
            "files": cap["files_final_including_cap_and_commitments"], "unattempted": [u for u in UNITS if not (Path(run) / u / "raw-commitments.json").is_file()],
            "errors_json": load(Path(run) / "errors.json")}


def main():
    ap = argparse.ArgumentParser()
    for k in ("own-check", "own-run", "peer-check", "peer-run", "peer-rescore", "own-rescore", "peer-schema", "claims", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    schema = load(a.peer_schema)
    own_run, peer_run = Path(a.own_run), Path(a.peer_run)
    out = {"schema": "wp47-claude-route-comparison/1", "author": "eld-rd-reviewer",
           "routes": {
               "claude_route": {
                   "timings": timings(own_run),
                   "rows": [reviewer_rows(load(a.own_check), "reviewer_frozen_check (blind expectations)"),
                            author_rows(load(own_run / "results.json"), schema, "native_inline_author_scorer"),
                            author_rows(load(a.own_rescore), schema, "offline_rescore_author_scorer")]},
               "gemini_route": {
                   "timings": timings(peer_run),
                   "rows": [author_rows(load(peer_run / "results.json"), schema, "native_inline_author_scorer"),
                            author_rows(load(a.peer_rescore), schema, "offline_rescore_author_scorer (reviewer-run, post-opening)"),
                            reviewer_rows(load(a.peer_check), "reviewer_cross_check (post-opening; role-root atoms flagged)")]}},
           "claims_check": load(a.claims)}
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    m = LEAK.search(text)
    if m:
        raise SystemExit(f"leak: {m.group(0)!r}")
    Path(a.out).write_text(text, encoding="utf-8", newline="\n")
    for rname, r in out["routes"].items():
        for row in r["rows"]:
            print(rname, row["provenance"][:40], {u: v["verdict"] for u, v in row["units"].items()}, row["route_verdict"],
                  "full", sum(v["full_record_match"] for v in row["units"].values()),
                  "proj", sum(v["projected_verdict_match"] for v in row["units"].values()),
                  {u: v.get("extra_classified") for u, v in row["units"].items() if v.get("extra_classified")})


if __name__ == "__main__":
    main()
