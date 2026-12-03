"""eld-rd-reviewer independent reproduction entry around ONE coordinator-launched route.

It never launches the route, a worker or any Q0 interpreter. The coordinator alone runs the decisive
command (ready-plan.json step "route") through its limited ordinary-user entry.

  pre   verify the private export equals Git and the reviewed digests; read-only static intake;
        refuse if the run dir already exists.
  post  run the author's standalone rescore (score-run); read-only static intake again; adapt raw
        evidence; score with check.py against the frozen profile and unit records; write a
        normalized public summary.

    python -I -S -B repro.py pre  --plan <private ready-plan.json>
    python -I -S -B repro.py post --plan <private ready-plan.json>
"""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent
PY = [sys.executable, "-I", "-S", "-B"]


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def step(log, name, argv, timeout):
    t0 = now()
    p = subprocess.run(PY + argv, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    rec = {"step": name, "started_utc": t0, "ended_utc": now(), "exit": p.returncode,
           "stdout_tail": p.stdout[-800:], "stderr_tail": p.stderr[-800:]}
    log.append(rec)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["pre", "post"])
    ap.add_argument("--plan", required=True)
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_bytes())
    P = plan["paths"]
    aux = Path(P["aux"])
    run = Path(P["run_dir"])
    src = Path(P["export_source_dir"])
    log = []
    if a.phase == "pre":
        if run.exists():
            raise SystemExit("run dir already exists; decisive-01 must be NEW")
        aux.mkdir(exist_ok=True)
        man = json.loads((src / "source-manifest.json").read_bytes())
        got = {f: hashlib.sha256((src / f).read_bytes()).hexdigest() for f in man["files"]}
        want = plan["pins"]["source_files"]
        ok = got == want and hashlib.sha256((src / "source-manifest.json").read_bytes()).hexdigest() == plan["pins"]["source_manifest_sha256"]
        log.append({"step": "verify_export_digests", "ok": ok, "utc": now()})
        if not ok:
            raise SystemExit("export digests differ from the reviewed pins")
        step(log, "intake_pre", [str(HERE / "static_intake.py"), "--manifest", P["roots"], "--out", str(aux / "intake-pre.json")], 240)
    else:
        if not run.is_dir() or not (aux / "intake-pre.json").is_file():
            raise SystemExit("post requires the completed run dir and the pre intake")
        step(log, "author_rescore", [str(src / "stage1a_scorer.py"), "score-run", "--roots", P["roots"], "--run-dir", str(run),
                                     "--out", str(aux / "author-rescore.json")], 60)
        step(log, "intake_post", [str(HERE / "static_intake.py"), "--manifest", P["roots"], "--out", str(aux / "intake-post.json")], 240)
        step(log, "adapt", [str(HERE / "adapt_gemini.py"), "--run-dir", str(run), "--roots", P["roots"], "--profile",
                            str(REV / "expectations" / "profile.json"), "--admission", P["admission"], "--intake-pre",
                            str(aux / "intake-pre.json"), "--intake-post", str(aux / "intake-post.json"), "--source-dir", str(src),
                            "--out", str(aux / "obs")], 120)
        obs = []
        for f in sorted((aux / "obs").glob("*.json")):
            if f.name != "adapter-index.json":
                obs += ["--obs", str(f)]
        step(log, "check", [str(HERE / "check.py"), "--profile", str(REV / "expectations" / "profile.json"), "--controls",
                            str(REV / "expectations" / "units.json")] + obs + ["--out", str(aux / "check.json")], 120)
        summ = {"schema": "wp47-claude-repro-summary/1", "utc": now()}
        if (aux / "check.json").is_file():
            c = json.loads((aux / "check.json").read_bytes())
            summ["reviewer"] = {u["unit"]: {"verdict": u["verdict"], "conflicts": u["conflict_keys"], "missing": u["missing_keys"]}
                                for u in c["units"]}
            summ["reviewer_route"] = c["route"]
        if (aux / "author-rescore.json").is_file():
            r = json.loads((aux / "author-rescore.json").read_bytes())
            summ["author_rescore"] = {k: r.get(k) for k in ("observed_unit_verdicts", "unattempted_units", "cross_unit_conflicts",
                                                           "route_qualified_stage1a")}
        idx = aux / "obs" / "adapter-index.json"
        if idx.is_file():
            summ["adapter_index"] = json.loads(idx.read_bytes())
        (aux / "repro-summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (aux / f"repro-{a.phase}-log.json").write_text(json.dumps(log, indent=1) + "\n", encoding="utf-8")
    print(json.dumps([{k: x.get(k) for k in ("step", "exit", "ok")} for x in log]))


if __name__ == "__main__":
    main()
