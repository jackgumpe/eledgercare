"""Execute the observer author's frozen OFFLINE normal entries from a verified private export.

eld-rd-reviewer. No Q0 child, no unit launch: build --verify, eval-offline, eval-wp46-bridge,
check-token (token read only) and verify-manifest (read-only hashes). Outputs go to a NEW private
work dir; a normalized public summary (exit codes, counts, mismatch ids) is printed.
    python -I -S -B run_peer_offline.py --export <dir> --roots <private roots.json> --work <new dir>
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", required=True)
    ap.add_argument("--roots", required=True)
    ap.add_argument("--work", required=True)
    # Added for the r2 gate review (disclosed): source subdirectory and builder --repo flag.
    ap.add_argument("--source-rel", default="docs/research/WP-0047")
    ap.add_argument("--builder-repo", action="store_true")
    a = ap.parse_args()
    root = Path(a.export)
    w = root / a.source_rel
    work = Path(a.work)
    work.mkdir(exist_ok=False)
    py = [sys.executable, "-I", "-S", "-B"]
    runs = {
        "build_verify": [str(w / "build_stage1a_artifacts.py"), "--verify"] + (["--repo", str(root)] if a.builder_repo else []),
        "eval_offline": [str(w / "stage1a_scorer.py"), "eval-offline", "--cases", str(w / "offline-cases.json"),
                         "--expected", str(w / "offline-expected.json"), "--out", str(work / "offline-evidence.json")],
        "eval_wp46_bridge": [str(w / "stage1a_scorer.py"), "eval-wp46-bridge", "--cases",
                             str(root / "docs/reviews/WP-0046/final/challenges/final-cases.json"), "--expected",
                             str(root / "docs/reviews/WP-0046/final/expectations/final-expected.json"),
                             "--out", str(work / "wp46-bridge-repro.json")],
        "check_token": [str(w / "stage1a_supervisor.py"), "check-token"],
        "verify_manifest": [str(w / "stage1a_supervisor.py"), "verify-manifest", "--roots", a.roots],
    }
    summary = {}
    for name, argv in runs.items():
        t0 = now()
        p = subprocess.run(py + argv, capture_output=True, text=True, encoding="utf-8", cwd=str(root), timeout=120)
        (work / f"{name}.stdout").write_text(p.stdout, encoding="utf-8")
        (work / f"{name}.stderr").write_text(p.stderr, encoding="utf-8")
        rec = {"started_utc": t0, "ended_utc": now(), "exit": p.returncode, "stderr_tail": p.stderr[-600:]}
        try:
            rec["stdout_json"] = json.loads(p.stdout)
        except ValueError:
            rec["stdout_bytes"] = len(p.stdout)
        summary[name] = rec
    for f in ("offline-evidence.json", "wp46-bridge-repro.json"):
        if (work / f).is_file():
            d = json.loads((work / f).read_bytes())
            summary[f] = {k: d.get(k) for k in ("cases_total", "expected_matches", "expected_mismatches", "mismatch_ids",
                                                 "required_matches", "all_required_matched")}
            if f == "wp46-bridge-repro.json":
                summary[f]["rows"] = [{k: r[k] for k in ("case_id", "required_matched", "actual_verdict",
                                                         "actual_conflict_keys", "actual_missing_keys")} for r in d["results"]]
    (work / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
