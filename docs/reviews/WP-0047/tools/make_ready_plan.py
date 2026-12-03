"""Build the reviewer's private ready-plan.json (absolute) and its public symbolic twin.

eld-rd-reviewer. The private plan carries exact absolute argv/cwd/timeouts for the coordinator; the
public twin carries only symbolic paths, pins and the private plan's sha256.
    python -I -S -B make_ready_plan.py --roots <roots.json> --export-root <dir> --run-dir <new dir> --aux <dir> \
        --admission <file> --commit <sha> --status <text> --out-private <file> --out-public <file>
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roots import Roots  # noqa: E402

HERE = Path(__file__).resolve().parent
REV = HERE.parent


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for k in ("roots", "export-root", "run-dir", "aux", "admission", "commit", "status", "out-private", "out-public"):
        ap.add_argument("--" + k, required=True)
    # Added for the r2 gate review (disclosed): source subdirectory and a launch-only plan.
    ap.add_argument("--source-rel", default="docs/research/WP-0047")
    ap.add_argument("--out-launch", default=None, help="small private plan: argv, cwd, timeout only")
    a = ap.parse_args()
    r = Roots(a.roots)
    base = str(Path(r.map["@base"]) / "python.exe")
    wt = r.map["@worktree"]
    src = Path(a.export_root) / a.source_rel
    man = json.loads((src / "source-manifest.json").read_bytes())
    tools = {f.name: sha(f) for f in sorted(HERE.glob("*.py"))}
    plan = {
        "schema": "wp47-claude-ready-plan/1", "role": "eld-rd-reviewer", "status": a.status,
        "candidate_commit": a.commit,
        "pins": {"source_manifest_sha256": sha(src / "source-manifest.json"),
                 "source_files": {f: m["sha256"] for f, m in man["files"].items()},
                 "roots_sha256": r.digest, "profile_sha256": sha(REV / "expectations" / "profile.json"),
                 "units_sha256": sha(REV / "expectations" / "units.json"), "admission_sha256": sha(a.admission),
                 "reviewer_tools": tools},
        "paths": {"roots": str(Path(a.roots)), "worktree": wt, "export_root": str(Path(a.export_root)),
                  "export_source_dir": str(src), "run_dir": str(Path(a.run_dir)), "aux": str(Path(a.aux)),
                  "admission": str(Path(a.admission))},
        "required_runtime_token": {"integrity_rid": 8192, "elevated": 0, "effective_admin": False},
        "ceilings": {"units": 5, "retries": 0, "wall_s": 300, "preflight_hash_s": 240, "per_unit_s": 60,
                     "job_commit_bytes": 536870912, "output_bytes": 33554432, "log_bytes": 4194304, "files": 128,
                     "disk_free_initial_bytes": 2147483648, "disk_free_during_bytes": 1073741824},
        "steps": [
            {"id": "pre", "runner": "eld-rd-reviewer or coordinator; read-only, no Q0 child",
             "argv": [base, "-I", "-S", "-B", str(HERE / "repro.py"), "pre", "--plan", str(Path(a.out_private))],
             "cwd": wt, "timeout": 300},
            {"id": "route", "runner": "eld-coordinator limited ordinary-user entry ONLY, after exact internal admission",
             "argv": [base, "-I", "-S", "-B", str(src / "stage1a_supervisor.py"), "run", "--roots", str(Path(a.roots)),
                      "--out", str(Path(a.run_dir))],
             "cwd": wt, "timeout": 300},
            {"id": "post", "runner": "eld-rd-reviewer or coordinator; offline, no Q0 child",
             "argv": [base, "-I", "-S", "-B", str(HERE / "repro.py"), "post", "--plan", str(Path(a.out_private))],
             "cwd": wt, "timeout": 600}],
        "disclosures": {
            "shared_live_collector": "observer-author recorder/supervisor/worker/scorer at candidate_commit (exact bytes, private export verified against Git blobs)",
            "separately_implemented": ["static intake pre/post", "raw->obs adapter", "check.py scoring", "HMAC recompute",
                                       "module-origin re-hash", "post-run FILE_SHARE_READ-only member reads",
                                       "raw-commitments re-hash", "full-record control matching"],
            "source_location": "executed from the private export; roots @source (reviewer area) differs, so the "
                               "author summary field source_dir_matches_roots_source is expected false; executed "
                               "bytes are pinned by digest. No roots amendment: the frozen candidate accepts only "
                               "committed manifests, so a new roots file would be rejected."}}
    launch_sha = None
    if a.out_launch:
        route = next(s for s in plan["steps"] if s["id"] == "route")
        launch = {"argv": route["argv"], "cwd": route["cwd"], "timeout": 300}
        ltxt = json.dumps(launch, indent=1, sort_keys=True) + "\n"
        Path(a.out_launch).write_text(ltxt, encoding="utf-8", newline="\n")
        launch_sha = hashlib.sha256(ltxt.encode("utf-8")).hexdigest()
        plan["launch_only_plan"] = {"path": str(Path(a.out_launch)), "sha256": launch_sha}
    text = json.dumps(plan, indent=1, sort_keys=True) + "\n"
    Path(a.out_private).write_text(text, encoding="utf-8", newline="\n")

    def sym(s):
        s = str(s)
        for root, tag in ((str(src), "@export/" + a.source_rel), (str(Path(a.export_root)), "@export"),
                          (str(Path(a.run_dir)), "@run_root"), (str(Path(a.aux)), "@aux"), (base, "@base/python.exe"),
                          (str(HERE), "@worktree/docs/reviews/WP-0047/tools"), (str(Path(a.out_private)), "@aux_plan/ready-plan.json"),
                          (str(Path(a.roots)), "@speed_root/WP-0047/claude/roots.json"),
                          (str(Path(a.admission)), "@aux/admission.json"), (wt, "@worktree")):
            if s.lower().startswith(root.lower()):
                return tag + s[len(root):].replace("\\", "/")
        return s
    pub = json.loads(text)
    if "launch_only_plan" in pub:
        pub["launch_only_plan"]["path"] = "@speed_root/WP-0047/claude/" + Path(pub["launch_only_plan"]["path"]).name
    pub["paths"] = {k: sym(v) for k, v in pub["paths"].items()}
    for st in pub["steps"]:
        st["argv"] = [sym(x) for x in st["argv"]]
        st["cwd"] = sym(st["cwd"])
    pub["private_plan_sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    ptxt = json.dumps(pub, indent=1, sort_keys=True) + "\n"
    if Path.home().name.lower() in ptxt.lower() or ":\\" in ptxt:
        raise SystemExit("host path leaked into public plan")
    Path(a.out_public).write_text(ptxt, encoding="utf-8", newline="\n")
    print(json.dumps({"private_plan_sha256": pub["private_plan_sha256"], "launch_only_sha256": launch_sha,
                      "status": a.status}))


if __name__ == "__main__":
    main()
