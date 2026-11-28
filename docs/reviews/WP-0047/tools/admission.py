"""Build the reviewer's admission binding consumed by check.py (field `admission` of wp47-claude-obs/1).

eld-rd-reviewer. Values are frozen BEFORE the run:
  plan_artifact_sha256          the reviewed candidate's source-manifest.json digest (given on the command line)
  recomputed_...                that file's digest recomputed in the source directory actually executed
  source_files                  the 13 digests listed in that manifest
  path_value (A4)               R-F3 concrete rule: <SystemRoot>\\System32;<SystemRoot> from the frozen OS values
  os7 (A5)                      the seven OS pass-through values from the reviewer's pre-run static intake
  reviewed_rows                 the 7 Stage-0 rows covered by WP-0046 Rev_0 and this pre-run review
    python -I -S -B admission.py --source-dir <dir> --plan-sha <hex> --intake <file> --out <file>
"""
import argparse
import hashlib
import json
from pathlib import Path

STAGE0 = ["route.design", "writer.scope", "module.coverage", "limits", "plan.static_consistency", "plan.loss_model",
          "plan.diagnostics"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", required=True)
    ap.add_argument("--plan-sha", required=True)
    ap.add_argument("--intake", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    man_p = Path(a.source_dir) / "source-manifest.json"
    man = json.loads(man_p.read_bytes())
    intake = json.loads(Path(a.intake).read_bytes())
    os7 = intake["os_passthrough_this_session"]
    sr = os7["SystemRoot"].rstrip("\\/")
    adm = {"schema": "wp47-claude-admission-binding/1", "author": "eld-rd-reviewer", "reviewed_rows": STAGE0,
           "plan_artifact_sha256": a.plan_sha,
           "recomputed_plan_artifact_sha256": hashlib.sha256(man_p.read_bytes()).hexdigest(),
           "source_files": {f: m["sha256"] for f, m in man["files"].items()},
           "path_value": f"{sr}\\System32;{sr}",
           "os7": {k: {"state": "present", "value": v} for k, v in os7.items() if v is not None},
           "control_argv_options": {"u01": ["-s", "-P", "-B", "-u"], "u02": ["-s", "-P", "-B", "-u"],
                                    "c01": ["-I", "-B", "-u"], "c02": ["-s", "-P", "-B", "-u"],
                                    "c03": ["-s", "-P", "-B", "-u"]}}
    Path(a.out).write_text(json.dumps(adm, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"plan_match": adm["plan_artifact_sha256"] == adm["recomputed_plan_artifact_sha256"],
                      "source_files": len(adm["source_files"]), "path_value_has_percent": "%" in adm["path_value"]}))


if __name__ == "__main__":
    main()
