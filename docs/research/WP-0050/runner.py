"""WP-0050 native entry: one unit (one page, one cold load, one excluded warm-up, eight measured arms).

Reuses the pinned WP-0049 Worker.call (wp49-raw/2 rows), FinalBlockController and fitted sidecar loader by
direct import; nothing of WP-0049 is copied or written. Lease admission, device census and the sole-owner
mutex belong to the coordinator's outer supervisor; this entry adds no lease of its own.

  plan    (CPU, coordinator)  build a private plan JSON for qualification | primary | recheck (or a resume)
  verify  (CPU)               re-check a plan against HEAD, inputs, warm-up, adapter and the packet ledger
  launch  (coordinator)       create the run dir, the WP-0049 child environment, start `run`, wait, receipt
  run     (device child)      execute the plan under the Q0 venv interpreter
  gates   (CPU)               qualification gates / blind parity from a finished unit directory
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import time

import w50

SCHEMA = "wp50-plan/1"
FIXTURES = Path("C:/Users/jackg/eLedgerCare-Speed/WP-0049/author/fixtures-v2")
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def png_header(path):
    """(width, height, bit depth, colour type) from the IHDR chunk without decoding pixels."""
    with open(path, "rb") as f:
        head = f.read(26)
    if head[:8] != PNG_SIG or head[12:16] != b"IHDR":
        raise ValueError("not a PNG")
    w, h = struct.unpack(">II", head[16:24])
    return w, h, head[24], head[25]


def dev_spec(page_id):
    split = "train" if page_id.startswith("T") else "val"
    spec = w50.read_json(FIXTURES / split / "pages.json")
    e = next(p for p in spec["pages"] if p["id"] == page_id)
    path = FIXTURES / split / e["image"]
    return {"page_id": page_id, "source": "dev-fixture", "input_dir": str(FIXTURES / split), "image": e["image"],
            "image_sha256": w50.sha256_file(path)}


def fresh_spec(page_id, input_dir):
    input_dir = Path(input_dir)
    raw = (input_dir / "pages.json").read_bytes()
    spec = json.loads(raw.decode("utf8"))
    ids = [p["id"] for p in spec["pages"]]
    if len(ids) != 6 or len(set(ids)) != 6:
        raise ValueError("pages.json must list exactly six distinct opaque pages")
    e = spec["pages"][ids.index(page_id)]
    if Path(e["image"]).name != e["image"] or not e["image"].lower().endswith(".png"):
        raise ValueError("image must be a PNG basename")
    got = w50.sha256_file(input_dir / e["image"])
    if got != e.get("sha256"):
        raise ValueError("image bytes differ from pages.json sha256")
    w, h, depth, ctype = png_header(input_dir / e["image"])
    if depth != 8 or ctype != 2:
        raise ValueError("input must be an 8-bit RGB PNG (colour type 2)")
    return {"page_id": page_id, "source": "sealed-input", "input_dir": str(input_dir), "image": e["image"],
            "image_sha256": got, "index": ids.index(page_id), "pages_json_sha256": w50.sha256_bytes(raw),
            "png": [w, h]}


def operating():
    """Fixed operating arguments, read from the pinned WP-0049 constants (identical for every arm)."""
    w50.wp49()
    import common
    import depth
    return {"prompt": common.PROMPT, "selector": w50.SELECTOR, "max_new_tokens": common.MAX_NEW_TOKENS,
            "ngram_window": common.NGRAM_WINDOW, "q0_kwargs": dict(common.Q0_KWARGS), "max_selected": depth.MAX_SELECTED,
            "expected_cap": 1536}


def ledger(runs=None):
    """Packet pass ledger over every planned unit directory; a unit without a finished receipt is charged
    its full planned passes."""
    runs = Path(runs or w50.NATIVE_RUNS)
    used, units = 0, []
    if runs.exists():
        for d in sorted(p for p in runs.iterdir() if (p / "plan.json").exists() or (p / "unit/plan.json").exists()):
            plan = w50.read_json(d / "plan.json" if (d / "plan.json").exists() else d / "unit/plan.json")
            rec = d / "unit" / "unit.json"
            passes = w50.read_json(rec).get("passes") if rec.exists() else None
            charged = passes if isinstance(passes, int) else plan["phase_limits"]["passes"]
            used += charged
            units.append({"dir": d.name, "phase": plan["phase"], "charged": charged, "receipt": rec.exists()})
    return used, units


def resume_suffix(prior, prior_dir):
    """Missing scheduled positions of an interrupted unit (no raw row), in the original order. A position
    with a raw row of any status (including error/halted/length) is an outcome and is never rerun. Prior
    files are only read and hashed."""
    done, started, ended = set(), set(), set()
    raw, jour = prior_dir / "unit" / "raw.jsonl", prior_dir / "unit" / "journal.jsonl"
    if raw.exists():
        for line in raw.read_text(encoding="utf8").splitlines():
            r = json.loads(line) if line.strip() else {}
            if r.get("label") == prior["label"] and r.get("schedule_position") is not None:
                done.add(r["schedule_position"])
    if jour.exists():
        for line in jour.read_text(encoding="utf8").splitlines():
            ev = json.loads(line) if line.strip() else {}
            if isinstance(ev.get("position"), int) and ev.get("event") in ("start", "end"):
                (started if ev["event"] == "start" else ended).add(ev["position"])
    if prior.get("resume") is not None:          # chained resume: earlier links' rows stay where they are
        done |= set(prior["resume"]["completed_positions"])
    schedule = [s for s in prior["schedule"] if s["position"] not in done]
    if not schedule:
        raise ValueError("nothing to resume: every scheduled position has a raw row")
    return schedule, {"prior_outdir": str(prior_dir), "prior_plan_sha256": w50.digest(prior),
                      "prior_raw_sha256": w50.sha256_file(raw) if raw.exists() else None,
                      "prior_journal_sha256": w50.sha256_file(jour) if jour.exists() else None,
                      "completed_positions": sorted(done), "interrupted_positions": sorted(started - ended - done)}


def build_plan(phase, outdir, page_id=None, input_dir=None, resume_of=None, prior_freeze=None, choice=None,
               commit=None, runs=None, expect=None):
    if phase not in w50.PHASES:
        raise ValueError("phase")
    prior = None
    if resume_of is not None:
        prior = w50.read_json(Path(resume_of) / "unit" / "plan.json")
        if prior["phase"] != phase:
            raise ValueError("resume phase differs")
    if prior is not None:
        unit = prior["unit"]
    elif phase == "qualification":
        if page_id not in (None, w50.DEV_QUAL):
            raise ValueError("qualification uses the exposed development page " + w50.DEV_QUAL)
        unit = {**dev_spec(w50.DEV_QUAL), "index": 0}
    else:
        unit = fresh_spec(page_id, input_dir)
    schedule = [{"position": i, "checkpoint": ck, "arm": arm} for i, (ck, arm) in enumerate(w50.rotation(unit["index"]))]
    resume = None
    if prior is not None:
        schedule, resume = resume_suffix(prior, Path(resume_of))
    if phase == "recheck" and prior is None:
        if not (prior_freeze and choice):
            raise ValueError("recheck requires --prior-freeze and --choice")
        prior_freeze = {"path": str(prior_freeze), "sha256": w50.sha256_file(prior_freeze)}
        choice = {"path": str(choice), "sha256": w50.sha256_file(choice)}
        if w50.read_json(choice["path"]).get("page_id") != unit["page_id"]:
            raise ValueError("recheck page differs from the frozen choice")
    elif prior is not None:
        prior_freeze, choice = prior.get("recheck", {}).get("prior_freeze"), prior.get("recheck", {}).get("choice")
    passes = 1 + len(schedule)
    commit = commit or w50.git("rev-parse", "HEAD")
    plan = {"schema": SCHEMA, "packet": w50.PACKET, "phase": phase, "label": w50.LABELS[phase],
            "source": {"commit": commit, "wp50_tree": w50.git("rev-parse", f"{commit}:docs/research/WP-0050"),
                       "wp49_tree": w50.WP49_TREE, "base": w50.BASE},
            "unit": unit, "warmup": {**dev_spec(w50.DEV_WARM), "checkpoint": "theta0", "arm": "stock"},
            "checkpoints": {"theta0": {"sha256": None}, "fitted": dict(w50.FITTED)},
            "operating": operating(), "schedule": schedule,
            "phase_limits": {"passes": passes, "wall_s": 900 + 150 * passes},
            "outdir": str(outdir), "resume": resume,
            "recheck": {"prior_freeze": prior_freeze, "choice": choice} if phase == "recheck" else None,
            "expect": expect or {}}
    verify_plan(plan, runs=runs, fresh=True)
    return plan


def verify_plan(plan, runs=None, fresh=False, at_head=False):
    """CPU re-check. fresh: outdir absent and packet ledger affords the plan. at_head: HEAD is the plan's
    commit with a clean packet tree (required by `run`)."""
    if plan.get("schema") != SCHEMA or plan.get("packet") != w50.PACKET:
        raise ValueError("plan schema")
    sched = plan["schedule"]
    if plan["phase_limits"]["passes"] != 1 + len(sched) or len(sched) > w50.PER_UNIT_MEASURED:
        raise ValueError("pass count")
    full = [(s["checkpoint"], s["arm"]) for s in sched]
    rot = w50.rotation(plan["unit"]["index"])
    if plan["resume"] is None and full != rot:
        raise ValueError("schedule differs from the predeclared rotation")
    if plan["resume"] is not None and any(rot[s["position"]] != (s["checkpoint"], s["arm"]) for s in sched):
        raise ValueError("resume schedule differs from the rotation")
    u = plan["unit"]
    if w50.sha256_file(Path(u["input_dir"]) / u["image"]) != u["image_sha256"]:
        raise ValueError("unit image bytes changed")
    wu = plan["warmup"]
    if w50.sha256_file(Path(wu["input_dir"]) / wu["image"]) != wu["image_sha256"] or wu["page_id"] != w50.DEV_WARM:
        raise ValueError("warm-up image changed")
    if plan["checkpoints"]["fitted"] != w50.FITTED or w50.sha256_file(w50.FITTED["path"]) != w50.FITTED["sha256"]:
        raise ValueError("fitted adapter path or bytes")
    if plan["recheck"]:
        for k in ("prior_freeze", "choice"):
            if w50.sha256_file(plan["recheck"][k]["path"]) != plan["recheck"][k]["sha256"]:
                raise ValueError("recheck commitment changed: " + k)
    if fresh:
        if Path(plan["outdir"]).exists():
            raise ValueError("outdir exists; never overwritten")
        used, _ = ledger(runs)
        if used + plan["phase_limits"]["passes"] > w50.PACKET_PASSES:
            raise ValueError(f"packet pass ceiling: used {used}")
    if at_head:
        if w50.git("rev-parse", "HEAD") != plan["source"]["commit"]:
            raise ValueError("HEAD differs from the plan's source commit")
        if w50.git("rev-parse", "HEAD:docs/research/WP-0050") != plan["source"]["wp50_tree"]:
            raise ValueError("packet tree differs")
        if w50.git("status", "--porcelain", "--", "docs/research/WP-0050", "docs/research/WP-0049"):
            raise ValueError("dirty source")
    return True


# --- execution ---------------------------------------------------------------------------------------------
class Journal:
    def __init__(self, path):
        self.f = open(path, "x", encoding="utf8")

    def __call__(self, **ev):
        ev.update(utc=now(), mono=time.monotonic())
        self.f.write(json.dumps(ev, sort_keys=True) + "\n")
        self.f.flush()
        os.fsync(self.f.fileno())

    def close(self):
        self.f.close()


def execute(plan, worker, pages, ckpts, journal):
    """Warm-up then the scheduled suffix. Row-level failures are rows (Worker.call never raises for a decode
    error); any other exception is journalled and propagates so the unfinished suffix stays visible."""
    rows = []
    journal(event="start", position="warmup")
    r = worker.call(pages["warm"], "stock", ckpts["theta0"], warm=False, label="warmup")
    journal(event="end", position="warmup", status=r.get("status"))
    for s in plan["schedule"]:
        journal(event="start", position=s["position"], checkpoint=s["checkpoint"], arm=s["arm"])
        try:
            r = worker.call(pages["unit"], s["arm"], ckpts[s["checkpoint"]],
                            selector=None if s["arm"] == "stock" else w50.SELECTOR, label=plan["label"],
                            position=s["position"])
        except Exception as exc:
            journal(event="abort", position=s["position"], error=repr(exc)[:300])
            raise
        journal(event="end", position=s["position"], status=r.get("status"), token_ids_sha256=r.get("token_ids_sha256"))
        rows.append(r)
    return rows


def unit_gates(rows, depth_gates, ok_stop):
    """Per checkpoint: WP-0049 depth gates on this one page (pure = stock) plus stock stop. On the
    development page these are qualification gates; on a blind page they are blind parity facts."""
    out = {}
    by = {(r.get("checkpoint"), r.get("arm")): r for r in rows if r.get("label") not in ("warmup",)}
    for ck, name in (("theta0", "theta0-stock"), ("fitted", "fitted")):
        g = lambda arm: by.get((name, arm))
        if not all(g(a) for a in w50.ARMS):
            out[ck] = {"complete": False}
            continue
        d = depth_gates([g("stock")], [g("observe")], [g("duplicate")], [g("repeat")])
        out[ck] = {"complete": True, "stock_stop": ok_stop(g("stock")), **d}
    return out


def env_ok(uuid):
    bad = []
    if os.environ.get("CUDA_VISIBLE_DEVICES") != uuid:
        bad.append("CUDA_VISIBLE_DEVICES")
    if os.environ.get("HF_HUB_OFFLINE") != "1" or not os.environ.get("HF_MODULES_CACHE"):
        bad.append("HF offline/modules")
    if Path(sys.executable).resolve() != w50.VENV_PYTHON.resolve():
        bad.append("interpreter")
    return bad


def run(plan_path):
    plan = w50.read_json(plan_path)
    verify_plan(plan, at_head=True)
    out = Path(plan["outdir"])
    unit_dir = out / "unit"
    unit_dir.mkdir(parents=True, exist_ok=False)
    w50.write_new(unit_dir / "plan.json", plan)
    w50.wp49()
    import common
    import gate
    import native
    import sidecar
    bad = env_ok(common.UUID)
    if bad:
        raise RuntimeError(f"child environment: {bad}")
    gate.LIMITS = {**gate.LIMITS, **w50.LIMITS}
    if operating() != plan["operating"] or plan["operating"]["max_new_tokens"] != plan["operating"]["expected_cap"]:
        raise RuntimeError("operating arguments differ from the pinned WP-0049 constants")
    receipt = {"plan_sha256": w50.digest(plan), "start_utc": now(), "status": "error", "head": w50.git("rev-parse", "HEAD")}
    journal = Journal(unit_dir / "journal.jsonl")
    w = native.Worker("wp50-" + plan["phase"], plan, unit_dir)
    rows = []
    try:
        receipt["identity"] = native.self_identity()
        t0 = time.perf_counter()
        w.preflight(weights=True)
        receipt["preflight_s"] = time.perf_counter() - t0
        w.load()
        torch = w.torch
        receipt["device_before"] = list(torch.cuda.mem_get_info())
        warm = native.fixture_page(w50.DEV_WARM)
        u = plan["unit"]
        page = native.fixture_page(u["page_id"]) if u["source"] == "dev-fixture" else native.load_pages(u["input_dir"], [u["page_id"]])[0]
        if warm["sha256"] != plan["warmup"]["image_sha256"] or page["sha256"] != u["image_sha256"]:
            raise RuntimeError("page bytes differ from the plan")
        A, B = sidecar.load(torch, w50.FITTED["path"], w50.FITTED["sha256"], "cuda")
        ckpts = {"theta0": native.THETA0, "fitted": {"name": "fitted", "sha256": w50.FITTED["sha256"], "A": A, "B": B}}
        rows = execute(plan, w, {"warm": warm, "unit": page}, ckpts, journal)
        receipt["device_after"] = list(torch.cuda.mem_get_info())
        w.verify_weights_after()
        w.postflight()
        receipt["status"] = "finished"
    except Exception as exc:
        receipt["error"] = repr(exc)[:1000]
        raise
    finally:
        journal.close()
        w.close()
        rows = [r for r in (json.loads(x) for x in (unit_dir / "raw.jsonl").read_text(encoding="utf8").splitlines()
                            if x.strip()) if r.get("label") != "warmup"]
        receipt.update(end_utc=now(), passes=w.passes, worker=w.receipts, rows=len(rows),
                       positions=[r.get("schedule_position") for r in rows],
                       statuses=[r.get("status") for r in rows],
                       gates=unit_gates(rows, native.depth_gates, native.ok_stop) if plan["resume"] is None else None,
                       gates_kind="qualification" if plan["phase"] == "qualification" else "blind parity facts (not scored)")
        if plan["expect"].get("theta0_stock_token_ids_sha256"):
            st = next((r for r in rows if r.get("checkpoint") == "theta0-stock" and r.get("arm") == "stock"), None)
            receipt["expect_theta0_stock_tokens"] = bool(st) and st.get("token_ids_sha256") == plan["expect"]["theta0_stock_token_ids_sha256"]
        w50.write_new(unit_dir / "unit.json", receipt)
    return receipt


def launch(plan_path):
    plan = w50.read_json(plan_path)
    verify_plan(plan, fresh=True, at_head=True)
    out = Path(plan["outdir"])
    out.mkdir(parents=True, exist_ok=False)
    w50.write_new(out / "plan.json", plan)
    w50.wp49()
    import gate
    env = gate.child_env(out)
    argv = [str(w50.VENV_PYTHON), "-B", str(w50.DIR / "runner.py"), "run", "--plan", str(out / "plan.json")]
    rec = {"plan_sha256": w50.digest(plan), "argv": argv, "env_keys": sorted(env), "start_utc": now(),
           "launcher_pid": os.getpid()}
    t0 = time.monotonic()
    with open(out / "stdout.log", "xb") as so, open(out / "stderr.log", "xb") as se:
        proc = subprocess.Popen(argv, cwd=str(w50.REPO), env=env, stdout=so, stderr=se,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        rec["child_pid"] = proc.pid
        try:
            proc.wait(timeout=plan["phase_limits"]["wall_s"])
            rec["stop"] = None
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=60)
            rec["stop"] = "unit wall ceiling"
    rec.update(exit_code=proc.returncode, elapsed_s=time.monotonic() - t0, end_utc=now())
    w50.write_new(out / "launch.json", rec)
    return rec


def gates(unit_dirs):
    """Merged rows of a unit and its resumes (a scheduled position present twice is refused)."""
    w50.wp49()
    import native
    rows, seen = [], set()
    for d in unit_dirs:
        d = Path(d)
        raw = d / "raw.jsonl" if (d / "raw.jsonl").exists() else d / "unit" / "raw.jsonl"
        for x in raw.read_text(encoding="utf8").splitlines():
            r = json.loads(x) if x.strip() else None
            if r is None or r.get("label") == "warmup":
                continue
            if r.get("schedule_position") in seen:
                raise ValueError("scheduled position present twice")
            seen.add(r.get("schedule_position"))
            rows.append(r)
    return unit_gates(rows, native.depth_gates, native.ok_stop)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="runner.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--phase", required=True, choices=w50.PHASES)
    p.add_argument("--page")
    p.add_argument("--input", default=str(w50.SEALED_INPUT))
    p.add_argument("--outdir")
    p.add_argument("--attempt", type=int, default=1)
    p.add_argument("--resume-of")
    p.add_argument("--prior-freeze")
    p.add_argument("--choice")
    p.add_argument("--expect-theta0-stock-tokens")
    p.add_argument("--out", required=True)
    for name in ("verify", "launch", "run"):
        x = sub.add_parser(name)
        x.add_argument("--plan", required=True)
    g = sub.add_parser("gates")
    g.add_argument("--unit", required=True, nargs="+")
    ns = ap.parse_args(argv)
    if ns.cmd == "plan":
        if ns.outdir:
            outdir = ns.outdir
        elif ns.resume_of:
            outdir = f"{ns.resume_of}-resume-{ns.attempt:02d}"
        else:
            tag = "dev" if ns.phase == "qualification" else "u%d" % (1 + fresh_spec(ns.page, ns.input)["index"])
            outdir = str(w50.NATIVE_RUNS / f"{ns.phase}-{tag}-{ns.attempt:02d}")
        expect = {"theta0_stock_token_ids_sha256": ns.expect_theta0_stock_tokens} if ns.expect_theta0_stock_tokens else None
        plan = build_plan(ns.phase, outdir, ns.page, ns.input, ns.resume_of, ns.prior_freeze, ns.choice, expect=expect)
        sha = w50.write_new(ns.out, plan)
        print(json.dumps({"plan": ns.out, "plan_file_sha256": sha, "plan_digest": w50.digest(plan),
                          "passes": plan["phase_limits"]["passes"], "outdir": plan["outdir"]}))
        return 0
    if ns.cmd == "verify":
        plan = w50.read_json(ns.plan)
        verify_plan(plan, fresh=True, at_head=True)
        print(json.dumps({"ok": True, "plan_digest": w50.digest(plan), "ledger_used": ledger()[0]}))
        return 0
    if ns.cmd == "launch":
        rec = launch(ns.plan)
        print(json.dumps({k: rec[k] for k in ("exit_code", "stop", "elapsed_s")}))
        return 0 if rec["exit_code"] == 0 and rec["stop"] is None else 1
    if ns.cmd == "run":
        rec = run(ns.plan)
        print(json.dumps({"status": rec["status"], "rows": rec["rows"]}))
        return 0
    if ns.cmd == "gates":
        print(json.dumps(gates(ns.unit), indent=1, sort_keys=True))
        return 0


if __name__ == "__main__":
    sys.exit(main())
