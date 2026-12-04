"""WP-0049 infrastructure-only continuation of an externally interrupted primary blind schedule.

Normal entry (same supervision, identity, admission, preflight/postflight as every r4 phase):

  python -B -s continuation.py plan|launch predict-resume --attempt K --prior-run RUNS/predict-01
        --interruption META.json --interruption-sha256 S [--resume-run RUNS/predict-resume-01 ...]   (K-1 runs)
  python -B -s continuation.py assemble --prior-run RUNS/predict-01 --interruption META.json
        --interruption-sha256 S --resume-run RUNS/predict-resume-01 [...] --out RESTORED.jsonl    (CPU; no scoring)
  python -B -s continuation.py plan|launch recheck --attempt N --prior-run RUNS/predict-01 --interruption META.json
        --interruption-sha256 S --resume-run ... --restored RESTORED.jsonl --prior-freeze FREEZE.json --page FIRST_ID

Scope. Nothing experimental changes. native.py, depth.py, sidecar.py, scorer.py, receipts.py, common.py,
fixtures.py, cli.py, protocol.json, commitments/ and tests/test_cpu.py are byte-identical to r4 (001e1aa3;
checked against git object ids at plan time); gate.py differs from r4 only by an optional `ledger` argument
to supervise (checked exactly). The continuation reuses the r4 model, frozen adapter, controller, selector,
matrix, held-out page order and cell assignment of the primary plan. Its cells are the exact unfinished
suffix of the primary schedule, run through the unchanged r4 native._blind and Worker.call after a fresh
excluded development warm-up in a fresh process (full weight hash before load). Completed cells are never
decoded again and no row is read for content: validation reads structural keys only; nothing here scores.

Charge of the interrupted run (Claim C). r4 Worker.call increments the pass counter (bump) before
model.infer and writes + flushes its row before returning; native._blind calls it strictly sequentially;
predict consumes passes only through _blind; the native module uses no threads, processes or async code
(checked statically from the loaded source at plan time). Hence at every instant passes_started <= rows
flushed + 1. Flushed rows reach the OS before the next call starts and survive process termination. The
outer Windows job ended every process of the run (external stop receipt), so no pass began afterwards.
A partial stream of r complete, newline-framed rows with call_index 1..r in exact schedule order therefore
bounds the run's passes by r + 1. The r4 fallback (the full plan ceiling) is kept beside the proven charge in
every ledger record; the proven charge applies only when every premise verifies, otherwise the fallback
stands. Wall time is charged by the outer job's measured elapsed time (bound by the interruption receipt
digest), which contains the supervisor's lifetime.

Continuation runs log a durable start event (flush + fsync) before every Worker.call, so a later
interruption of a continuation is charged exactly by its logged starts (Claim C without the static step).
"""
import argparse
import datetime as dt
import hashlib
import inspect
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DIR, MAX_NEW_TOKENS, MODEL, MODEL_REVISION, NGRAM_WINDOW, PACKET, PROMPT, Q0_KWARGS, RELEASE_PATH,
                    REPO, RUNS, UUID, VENV_PYTHON, digest, git, read_json, sha256_bytes, sha256_file, tree_of)
import cli
import depth
import gate
import native
import receipts
import sidecar

R4 = {"commit": "001e1aa32b1c4f53839359c95a403689a46dbecd", "tree": "223e448a88ee32a8d4c634e64bd11313e35179d3"}
REL = "docs/research/WP-0049/"
FROZEN = {   # r4 git object ids of the experimental and reading source that must stay byte-identical
    "native.py": "5cac58b10dae5681d489ad06f0cdca18d00e8bab", "depth.py": "11876cd2bfe343f5ad88b38c808c0c1eac96b5b5",
    "sidecar.py": "519434af9e4823ef8f0501bc8adaadf5f0213bf4", "scorer.py": "abf3e8eac78b02eb803a31e7b605cd625678f9cf",
    "receipts.py": "0dc1c7c58a1724d90d31e28b75a0f029cf6d1c15", "common.py": "aa5413ccb009d589e6686f49cfe0e459393539ce",
    "fixtures.py": "02745ab40913be74703fbc1936a655541d400be3", "cli.py": "23479193fa6be42e4c1474737ed5bff9c9404f30",
    "protocol.json": "a46bb5706365034bec3f91580977c90f691c490d",
    "commitments/fixtures.json": "0f1b15efb545bf84337944cf074b8aff5584f5bc",
    "tests/test_cpu.py": "8b1cd9f2927c4e763e16c6ce747150b76ef1b3b4",
}
R4_GATE = "d801ebea04e024f3d92367fb5117131ae30bb1c4"
GATE_DELTA = (("def supervise(phase, plan_obj, worker_argv, out):", "def supervise(phase, plan_obj, worker_argv, out, ledger=None):"),
              ("    ok, used = within_packet(plan_obj)", "    ok, used = (ledger or within_packet)(plan_obj)"))
ADDED = {"continuation.py", "tests/test_continuation.py", "README.md"}
RESUME = "predict-resume"
SCHEMA_SEGMENT, SCHEMA_EVENT, SCHEMA_START = "wp49-segment/1", "wp49-event/1", "wp49-call-start/1"
ROW_SCHEMA = native.SCHEMA
INHERITED = ("input", "matrix", "selector", "fitted", "fitted_sha256", "fit_receipt", "stock_qual", "depth_qual",
             "fitted_depth_qual")
STRUCT_KEYS = ("schema", "phase", "label", "page_id", "checkpoint", "arm", "call_index", "schedule_position", "warm")
CHAIN = ("prior_run", "interruption", "interruption_sha256", "resume_run")
FLAGS = CHAIN + ("restored", "prior_freeze", "page", "scope")
PATHS = {"prior_run", "interruption", "resume_run", "restored", "prior_freeze"}


class ContinuationError(ValueError):
    pass


def need(cond, why):
    if not cond:
        raise ContinuationError(why)


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# --- static source premises ------------------------------------------------------------------------------
def source_compat():
    """Working files (git clean-filtered: the bytes this process loads) equal the r4 objects; the tracked
    WP-0049 file set is r4's plus the additive continuation files; gate.py is r4 + GATE_DELTA exactly."""
    listed = {}
    for line in git("ls-tree", "-r", R4["commit"], REL).decode().splitlines():
        info, path = line.split("\t")
        listed[path[len(REL):]] = info.split()[2]
    names = sorted(FROZEN)
    work = git("hash-object", *[str(DIR / n) for n in names]).decode().split()
    out = {n: FROZEN[n] == listed.get(n) == w for n, w in zip(names, work)}
    tracked = {p[len(REL):] for p in git("ls-files", "--", str(DIR)).decode().splitlines()}
    out["tracked files = r4 files + additive continuation files"] = tracked - ADDED == set(listed) - ADDED \
        and set(listed) == set(FROZEN) | {"gate.py", "README.md"}
    text = git("show", f"{R4['commit']}:{REL}gate.py")
    ok = blob_id(text) == R4_GATE == listed.get("gate.py")
    for old, new in GATE_DELTA:
        ok = ok and text.count(old.encode()) == 1
        text = text.replace(old.encode(), new.encode(), 1)
    out["gate.py == r4 + optional ledger argument only"] = ok and git("hash-object", str(DIR / "gate.py")).decode().strip() == blob_id(text)
    return out


def source_premises():
    """Claim C premises read from the loaded (byte-identical r4) native source."""
    call = inspect.getsource(native.Worker.call)
    marks = [call.find(s) for s in ("self.bump()", "self.model.infer(", "except Exception as exc:",
                                    "self.rows.write(", "self.rows.flush()", "return row")]
    bump = inspect.getsource(native.Worker.bump)
    blind = inspect.getsource(native._blind)
    loop = "    for i, (pid, c, arm) in enumerate(sched):\n"
    pred = inspect.getsource(native.predict)
    mod = inspect.getsource(native)
    return {
        "bump_before_infer_row_written_and_flushed_before_return": -1 not in marks and marks == sorted(marks),
        "bump_counts_one_pass": bump.count("self.passes += 1") == 1 and call.count("self.bump()") == 1,
        "infer_exceptions_recorded_as_rows": call.count("except Exception as exc:") == 1,
        "blind_is_warmup_then_one_sequential_loop": blind.count("w.call(") == 2 and blind.count("\n    for ") == 1
        and loop in blind and blind.index("w.call(") < blind.index(loop),
        "predict_consumes_passes_only_through_blind": pred.count("_blind(") == 1 and "w.call(" not in pred and "tf_pass" not in pred,
        "no_concurrency_in_native_module": not any(s in mod for s in ("threading", "concurrent.futures", "multiprocessing",
                                                                      "asyncio", "subprocess", "Thread(")),
    }


# --- structural validation of streams --------------------------------------------------------------------
def frame(data, what):
    """Newline-framed JSON objects; returns [(line_bytes, obj)]. Every byte belongs to a complete line."""
    need(data == b"" or data.endswith(b"\n"), f"{what}: stream does not end with a complete line")
    out = []
    for i, line in enumerate(data.split(b"\n")[:-1]):
        try:
            obj = json.loads(line.decode("utf8"))
        except (ValueError, UnicodeDecodeError):
            raise ContinuationError(f"{what}: line {i + 1} is not JSON")
        need(isinstance(obj, dict), f"{what}: line {i + 1} is not an object")
        out.append((line + b"\n", obj))
    return out


def struct(obj):
    return {k: obj.get(k) for k in STRUCT_KEYS}


def check_prefix(rows, sched, phase, what):
    """Row 1 = excluded development warm-up; row j >= 2 = sched[j-2] with call_index j and segment-relative
    schedule_position j-2. Returns the number of completed scheduled cells."""
    need(len(rows) >= 1, f"{what}: no warm-up row")
    need(struct(rows[0]) == {"schema": ROW_SCHEMA, "phase": phase, "label": "warmup", "page_id": native.WARM_PAGE,
                             "checkpoint": native.THETA0["name"], "arm": "stock", "call_index": 1,
                             "schedule_position": None, "warm": False}, f"{what}: row 1 is not the excluded warm-up")
    need(len(rows) - 1 <= len(sched), f"{what}: more rows than scheduled cells")
    for j, r in enumerate(rows[1:]):
        pid, ck, arm = sched[j]
        need(struct(r) == {"schema": ROW_SCHEMA, "phase": phase, "label": "H", "page_id": pid, "checkpoint": cli.CK_NAME[ck],
                           "arm": arm, "call_index": j + 2, "schedule_position": j, "warm": True},
             f"{what}: row {j + 2} is not scheduled cell {j} in order")
    return len(rows) - 1


def run_receipts(run):
    sup = read_json(run / "supervisor.json") if (run / "supervisor.json").exists() else None
    wrk = read_json(run / "worker.json") if (run / "worker.json").exists() else None
    return sup, wrk


def lease_binding(commit, phase, plan_sha):
    """The coordinator release at the recorded lease commit admitted exactly this plan (r4 release format)."""
    raw = json.loads(git("show", f"{commit}:{RELEASE_PATH}"))
    items = raw.get("releases", [raw]) if isinstance(raw, dict) else raw
    hit = [r for r in items if r.get("phase") == phase and r.get("plan_sha256") == plan_sha]
    need(len(hit) == 1, f"lease commit {commit} does not hold exactly one {phase} release for plan {plan_sha}")
    return {"commit": commit, "lease_id": hit[0].get("lease_id"),
            "release_sha256": sha256_bytes(json.dumps(hit[0], sort_keys=True).encode())}


def object_id(commit, path):
    """Existence and object id of a coordinator record, without reading its content."""
    return git("rev-parse", f"{commit}:{path}").decode().strip()


def prove_initial(run, meta_path, meta_sha):
    """Segment 0: the interrupted primary predict run (Claim C)."""
    run, meta_path = Path(run).resolve(), Path(meta_path).resolve()
    need(sha256_file(meta_path) == meta_sha, "interruption receipt digest differs from the bound value")
    meta = read_json(meta_path)
    plan = read_json(run / "plan.json")
    psha = digest(plan)
    need(meta["full_primary_plan_sha256"] in (psha, sha256_file(run / "plan.json")),
         "primary plan differs from the interruption receipt")
    need(plan["phase"] == "predict" and plan["packet"] == PACKET and plan["candidate_tree"] == R4["tree"]
         and meta["candidate"] == R4["commit"], "primary run is not the r4 predict plan")
    need(Path(plan["output"]).resolve() == run, "primary run directory differs from its plan")
    sup, wrk = run_receipts(run)
    need(sup is None and wrk is None, "primary run has inner receipts; the r4 ledger already charges it from them")
    raw = (run / "raw.jsonl").read_bytes()
    need(sha256_bytes(raw) == meta["partial_stream_sha256"] and len(raw) == meta["partial_bytes"],
         "partial stream bytes differ from the frozen receipt")
    rows = [o for _, o in frame(raw, "primary raw")]
    sched = plan["schedule"]
    need(len(sched) == meta["expected_page_arms"], "scheduled cell count differs from the receipt")
    cells = check_prefix(rows, sched, "predict", "primary raw")
    need(cells == meta["completed_page_arms"] and len(sched) - cells == meta["remaining_page_arms"] and cells < len(sched),
         "completed/remaining cell counts differ from the receipt")
    need(meta["records"] == [[r["page_id"], r["checkpoint"], r["arm"], r["call_index"], r["label"]] for r in rows],
         "receipt records differ from the stream")
    need(meta.get("scoring_opened") is False, "scoring was opened")
    el, cap = meta.get("outer_elapsed_s"), plan["phase_limits"]
    need(isinstance(el, (int, float)) and 0 < el <= cap["wall_s"], "outer elapsed time absent or above the plan ceiling")
    prem = source_premises()
    need(all(prem.values()), f"worker source premises fail: {prem}")
    lease = lease_binding(meta["lease_commit"], "predict", psha)
    ident = run / "worker-identity.json"
    idn = read_json(ident) if ident.exists() else None
    return {"segment": 0, "run": run.name, "path": str(run), "phase": "predict", "plan_sha256": psha,
            "raw_sha256": meta["partial_stream_sha256"], "raw_bytes": len(raw), "rows": len(rows), "warmup_rows": 1,
            "cells": [0, cells],
            "in_flight": {"call_index": len(rows) + 1, "cell": sched[cells],
                          "started": "unknown: r4 logs no per-call start; charged as started"},
            "reserved": {"passes": cap["passes"], "wall_s": cap["wall_s"]},
            "measured": {"rows_flushed": len(rows), "outer_elapsed_s": el, "inner_elapsed_s": "unknown (no supervisor receipt)"},
            "maximum": {"passes": len(rows) + 1, "wall_s": el},
            "charge": {"passes": len(rows) + 1, "wall_s": el, "basis": "Claim C: passes <= flushed rows + 1; outer job elapsed"},
            "fallback_charge": {"passes": cap["passes"], "wall_s": cap["wall_s"], "basis": "r4 ledger: missing receipts -> full ceiling"},
            "receipts": "absent (outer job stop)", "finished": False, "premises": prem, "lease": lease,
            "interruption": {"sha256": meta_sha, "outer_stop": meta.get("outer_stop"), "end_utc": meta.get("end_utc"),
                             "freeze_commit": meta.get("freeze_commit"),
                             "freeze_object": object_id(meta["freeze_commit"], "docs/coordination/WP-0049/predict-freeze.json"),
                             "previous_finished_native_passes": meta.get("previous_finished_native_passes")},
            "worker_identity": None if idn is None else {"sha256": sha256_file(ident), "venv_relation": idn.get("venv_relation"),
                                                          "pid": idn.get("pid")},
            "process_boundary": "original process: cold load and first warm-up inside it; its postflight and "
                                "post-run weight check are unknown"}


def prove_resume(run, k, offset, global_sched):
    """Segment k >= 1: an earlier continuation run (finished or interrupted)."""
    run = Path(run).resolve()
    plan = read_json(run / "plan.json")
    psha = digest(plan)
    need(plan["phase"] == RESUME and Path(plan["output"]).resolve() == run, f"{run.name}: not a continuation run")
    need(plan["schedule"] == global_sched[offset:], f"{run.name}: schedule is not the remaining suffix")
    raw = (run / "raw.jsonl").read_bytes() if (run / "raw.jsonl").exists() else b""
    rows = [o for _, o in frame(raw, run.name + " raw")]
    cells = check_prefix(rows, plan["schedule"], RESUME, run.name) if rows else 0
    starts = [o for _, o in frame((run / "call-starts.jsonl").read_bytes(), run.name + " starts")] \
        if (run / "call-starts.jsonl").exists() else []
    need([s.get("call_index") for s in starts] == list(range(1, len(starts) + 1)), f"{run.name}: start log not contiguous")
    need(len(rows) <= len(starts) <= len(rows) + 1, f"{run.name}: start log and rows disagree")
    for s, r in zip(starts, rows):
        need((s.get("page_id"), s.get("checkpoint"), s.get("arm"), s.get("label")) ==
             (r["page_id"], r["checkpoint"], r["arm"], r["label"]), f"{run.name}: start event {s['call_index']} differs from its row")
    sup, wrk = run_receipts(run)
    cap = plan["phase_limits"]
    finished = bool(sup and wrk and wrk.get("status") == "finished" and sup.get("exit_code") == 0
                    and sup.get("plan_sha256") == psha and cells == len(plan["schedule"]))
    if sup and wrk and isinstance(wrk.get("passes"), int) and isinstance(sup.get("elapsed_s"), (int, float)):
        need(wrk["passes"] == len(starts), f"{run.name}: worker pass count differs from its start log")
        charge = {"passes": wrk["passes"], "wall_s": sup["elapsed_s"], "basis": "inner receipts (r4 ledger)"}
    else:
        charge = {"passes": len(starts), "wall_s": cap["wall_s"], "basis": "durable start log; wall ceiling (no elapsed receipt)"}
    inflight = None
    if len(starts) > len(rows):
        s = starts[-1]
        inflight = {"call_index": s["call_index"], "cell": plan["schedule"][cells] if s.get("label") == "H" else None,
                    "label": s.get("label"), "started": "durably logged before the native call"}
    return {"segment": k, "run": run.name, "path": str(run), "phase": RESUME, "plan_sha256": psha,
            "raw_sha256": sha256_bytes(raw), "raw_bytes": len(raw), "rows": len(rows), "warmup_rows": 1 if rows else 0,
            "cells": [offset, offset + cells], "in_flight": inflight,
            "reserved": {"passes": cap["passes"], "wall_s": cap["wall_s"]},
            "measured": {"rows_flushed": len(rows), "starts_logged": len(starts),
                         "inner_elapsed_s": sup.get("elapsed_s") if sup else "unknown (no supervisor receipt)"},
            "maximum": {"passes": charge["passes"], "wall_s": charge["wall_s"]}, "charge": charge,
            "fallback_charge": {"passes": cap["passes"], "wall_s": cap["wall_s"], "basis": "r4 ledger: missing receipts -> full ceiling"},
            "receipts": "finished" if finished else ("present" if sup or wrk else "absent"), "finished": finished,
            "process_boundary": "fresh process: full weight hash before cold load, new excluded warm-up"}


def chain(prior_run, meta, meta_sha, resume_runs):
    seg0 = prove_initial(prior_run, meta, meta_sha)
    plan0 = read_json(Path(prior_run).resolve() / "plan.json")
    segs, done = [seg0], seg0["cells"][1]
    for k, r in enumerate(resume_runs, 1):
        r = Path(r).resolve()
        need(r.name == f"{RESUME}-{k:02d}" and r.parent == Path(seg0["path"]).parent,
             f"continuation runs must be {RESUME}-01..{len(resume_runs):02d} beside the primary run, in order")
        need(done < len(plan0["schedule"]), "no cells remained for " + r.name)
        s = prove_resume(r, k, done, plan0["schedule"])
        segs.append(s)
        done = s["cells"][1]
    return plan0, segs, done


# --- ledger -----------------------------------------------------------------------------------------------
def ledger_for(segments):
    """r4 packet_usage with the proven charge substituted only for the named, re-proven interrupted runs."""
    proven = {s["run"]: s for s in segments if not s["finished"]}

    def ledger(plan_obj, runs=RUNS):
        used = gate.packet_usage(runs)
        root = Path(runs).resolve()
        for r in used["runs"]:
            s = proven.get(r["run"])
            if s is not None and r["charged_cap"] and Path(s["path"]).parent == root:
                r["fallback_charge"] = {"passes": r["passes"], "wall_s": r["wall_s"]}
                r["passes"], r["wall_s"] = s["charge"]["passes"], s["charge"]["wall_s"]
                r["proven_charge"], r["reserved"], r["measured"] = s["charge"], s["reserved"], s["measured"]
        used["passes"] = sum(r["passes"] for r in used["runs"])
        used["wall_s"] = sum(r["wall_s"] for r in used["runs"])
        used["fallback_total"] = {"passes": sum(r.get("fallback_charge", r)["passes"] for r in used["runs"]),
                                  "wall_s": sum(r.get("fallback_charge", r)["wall_s"] for r in used["runs"])}
        cap = plan_obj["phase_limits"]
        used["maximum_after_run"] = {"passes": used["passes"] + cap["passes"], "wall_s": used["wall_s"] + cap["wall_s"]}
        ok = (used["maximum_after_run"]["passes"] <= gate.PACKET_CAPS["passes"]
              and used["maximum_after_run"]["wall_s"] <= gate.PACKET_CAPS["wall_s"])
        used["ledger"] = "continuation: proven charge for re-proven interrupted runs; r4 fallback recorded beside each"
        return ok, used
    return ledger


# --- plans ------------------------------------------------------------------------------------------------
def argv_tail(ns):
    tail = [ns.phase, "--attempt", str(ns.attempt)]
    for f in FLAGS:
        v = getattr(ns, f, None)
        for x in ([] if v is None else v if isinstance(v, list) else [v]):
            tail += ["--" + f.replace("_", "-"), str(Path(x).resolve()) if f in PATHS else x]
    return tail


def common_plan(ns, plan0, segs, sched, args, inputs, extra):
    compat = source_compat()
    need(all(compat.values()), f"source differs from r4: {compat}")
    bound = cli.bind_receipts(native.matrix_receipts(args["matrix"]), args, R4["tree"])
    need(bound == plan0["receipts"], "admitted receipts differ from those frozen in the primary plan")
    base = "predict" if ns.phase == RESUME else "recheck"
    passes = 1 + len(sched)
    need(passes <= gate.PHASES[base]["passes"], "continuation exceeds the phase pass ceiling")
    limits = {"passes": passes, "wall_s": gate.blind_wall(passes, base), "output_bytes": gate.PHASES[base]["output_bytes"]}
    py = [str(VENV_PYTHON), "-B", "-s", str(DIR / "continuation.py")]
    tail = argv_tail(ns)
    p = {"schema": "wp49-plan/2", "packet": PACKET, "phase": ns.phase, "attempt": ns.attempt,
         "candidate_tree": tree_of("HEAD"), "argv": py + ["launch", *tail], "worker_argv": py + ["_worker", *tail],
         "cwd": str(REPO), "output": str(Path(segs[0]["path"]).parent / f"{ns.phase}-{ns.attempt:02d}"),
         "model": str(MODEL), "model_revision": MODEL_REVISION, "uuid": UUID, "limits": gate.LIMITS,
         "phase_limits": limits, "packet_caps": gate.PACKET_CAPS, "prompt": PROMPT,
         "kwargs": {**Q0_KWARGS, "max_new_tokens": MAX_NEW_TOKENS, "ngram_window": NGRAM_WINDOW},
         "selectors": depth.SELECTORS, "max_selected": depth.MAX_SELECTED, "primary_selector": "field-v1",
         "recipe": sidecar.RECIPE, "inputs": inputs, "args": args, "receipts": bound, "schedule": [list(x) for x in sched],
         "continuation": {"r4": R4, "source_compat": compat, "primary_plan_sha256": segs[0]["plan_sha256"],
                          "segments": segs, "cells_in_primary_schedule": len(plan0["schedule"]),
                          "receipts_tree": R4["tree"]}}
    p.update(extra)
    return p


def plan(ns):
    need(1 <= ns.attempt <= gate.LIMITS["max_attempts"], "attempt outside 1..3")
    given = {f: getattr(ns, f) for f in FLAGS if getattr(ns, f, None) not in (None, [])}
    need({"prior_run", "interruption", "interruption_sha256"} <= set(given),
         "requires --prior-run, --interruption and --interruption-sha256")
    resume_runs = given.get("resume_run", [])
    plan0, segs, done = chain(given["prior_run"], given["interruption"], given["interruption_sha256"], resume_runs)
    args = {k: plan0["args"][k] for k in INHERITED if k in plan0["args"]}
    now = cli.blind_pages(args["input"])
    need(now["pages_json_sha256"] == plan0["inputs"]["pages_json_sha256"] and now["pages"] == plan0["inputs"]["pages"],
         "blind input differs from the primary commitment")
    if ns.phase == RESUME:
        need(set(given) <= set(CHAIN), "predict-resume accepts the chain flags only")
        need(ns.attempt == len(resume_runs) + 1, "attempt must follow the given continuation runs")
        need(done < len(plan0["schedule"]), "nothing remains to run")
        sched = [tuple(x) for x in plan0["schedule"][done:]]
        return common_plan(ns, plan0, segs, sched, args, dict(plan0["inputs"]), {})
    need(ns.phase == "recheck", "phase must be predict-resume or recheck")
    need({"restored", "prior_freeze", "page"} <= set(given), "recheck requires --restored, --prior-freeze and --page")
    need(done == len(plan0["schedule"]) and segs[-1]["finished"], "primary schedule is not complete")
    try:
        freeze = receipts.freeze_receipt(given["prior_freeze"])
    except receipts.ReceiptError as exc:
        raise ContinuationError(str(exc))
    restored = Path(given["restored"]).resolve()
    need(freeze["stream_sha256"] == sha256_file(restored), "freeze receipt does not bind the restored stream")
    need(restored.read_bytes() == assembled_bytes(plan0, segs), "restored stream is not the exact assembly of the segments")
    first = plan0["inputs"]["pages"][0]
    need(given["page"] == first["id"], "recheck page must be the first committed page of the primary schedule")
    scope = given.get("scope", "all")
    need(scope in ("all", "stock"), "scope must be all or stock")
    prior_plan = str(Path(segs[0]["path"]) / "plan.json")
    args.update(page=given["page"], scope=scope, prior_plan=prior_plan, prior_freeze=freeze["path"])
    sched = native.schedule(args["matrix"], [first["id"]], scope=scope)
    prior = {"prior_plan": {"path": prior_plan, "sha256": sha256_file(prior_plan), "plan_sha256": digest(plan0)},
             "prior_freeze": freeze, "restored_stream": {"path": str(restored), "sha256": freeze["stream_sha256"]}}
    return common_plan(ns, plan0, segs, sched, args, {"pages": [first], "warmup": "fixtures-v2 train T2-p0 (excluded)"},
                       {"prior": prior})


# --- worker phase (registered into the unchanged r4 dispatcher) ---------------------------------------------
def install_start_log(w, path):
    """Durable start event (flush + fsync) before every Worker.call; the row file is fsynced after each call."""
    log = open(path, "x", encoding="utf8")
    orig = w.call

    def call(page, arm, ckpt, warm=True, selector=None, label="", position=None):
        ev = {"schema": SCHEMA_START, "call_index": w.passes + 1, "page_id": page["id"], "checkpoint": ckpt["name"],
              "arm": arm, "label": label, "position": position, "monotonic_s": time.monotonic(),
              "utc": dt.datetime.now(dt.timezone.utc).isoformat()}
        log.write(json.dumps(ev, sort_keys=True) + "\n")
        log.flush()
        os.fsync(log.fileno())
        try:
            return orig(page, arm, ckpt, warm=warm, selector=selector, label=label, position=position)
        finally:
            w.rows.flush()
            os.fsync(w.rows.fileno())

    w.call = call
    return log


def predict_resume(w):
    receipts.recheck(w.plan["receipts"])
    cont = w.plan["continuation"]
    for s in cont["segments"]:
        raw = Path(s["path"]) / "raw.jsonl"
        need(sha256_bytes(raw.read_bytes() if raw.exists() else b"") == s["raw_sha256"], "earlier segment changed: " + s["run"])
    w.load()
    pages = native.load_pages(w.plan["args"]["input"])
    need([{"id": p["id"], "sha256": p["sha256"]} for p in pages] == w.plan["inputs"]["pages"]
         and len(pages) == native.BLIND_PAGES, "blind input commitment")
    sched = [tuple(x) for x in w.plan["schedule"]]
    log = install_start_log(w, w.out / "call-starts.jsonl")
    rows, err = [], None
    try:
        rows = native._blind(w, pages, sched, "H")
    except Exception as exc:
        err = repr(exc)[:500]
        raise
    finally:
        log.close()
        w.write("predict-resume.json", {"scheduled": len(sched), "rows": len(rows), "error": err,
                                        "global_offset": cont["segments"][-1]["cells"][1],
                                        "scoring": "none in this process (blind); no outcome fields recorded"})
    return {"rows": len(rows), "scheduled": len(sched)}


native.PHASE_FN.setdefault(RESUME, predict_resume)


# --- assembly of the restored primary stream ---------------------------------------------------------------
def assembled_bytes(plan0, segs):
    need(segs[-1]["cells"][1] == len(plan0["schedule"]), "schedule incomplete: launch the next continuation attempt")
    need(segs[-1]["finished"], "last continuation segment has no finished receipts")
    buf = []
    for s in segs:
        head = {k: s[k] for k in ("segment", "run", "phase", "plan_sha256", "raw_sha256", "raw_bytes", "rows", "warmup_rows",
                                  "cells", "reserved", "measured", "maximum", "charge", "fallback_charge", "receipts",
                                  "process_boundary")}
        head.update(schema=SCHEMA_SEGMENT, schedule_position_offset=s["cells"][0],
                    note="the run's raw.jsonl lines follow byte for byte; schedule_position is segment-relative")
        buf.append(json.dumps(head, sort_keys=True).encode() + b"\n")
        raw_path = Path(s["path"]) / "raw.jsonl"
        raw = raw_path.read_bytes() if raw_path.exists() else b""
        need(sha256_bytes(raw) == s["raw_sha256"], "segment bytes changed: " + s["run"])
        buf.append(raw)
        if s["in_flight"] is not None:
            buf.append(json.dumps({"schema": SCHEMA_EVENT, "event": "charged call without a row", "segment": s["segment"],
                                   **s["in_flight"]}, sort_keys=True).encode() + b"\n")
    data = b"".join(buf)
    seen = [(o["page_id"], o["checkpoint"], o["arm"]) for _, o in frame(data, "restored")
            if o.get("schema") == ROW_SCHEMA and o.get("label") == "H"]
    need(seen == [(p, cli.CK_NAME[c], a) for p, c, a in plan0["schedule"]],
         "restored stream does not hold every scheduled cell exactly once, in schedule order")
    return data


def assemble(prior_run, meta, meta_sha, resume_runs, out):
    plan0, segs, _ = chain(prior_run, meta, meta_sha, resume_runs)
    data = assembled_bytes(plan0, segs)
    with open(out, "xb") as f:
        f.write(data)
    split = {}
    for i, (pid, ck, _) in enumerate(plan0["schedule"]):
        seg = next(s["segment"] for s in segs if s["cells"][0] <= i < s["cells"][1])
        split.setdefault(f"{pid}|{cli.CK_NAME[ck]}", set()).add(seg)
    return {"out": str(Path(out).resolve()), "lines": data.count(b"\n"), "bytes": len(data), "sha256": sha256_bytes(data),
            "segments": [{k: s[k] for k in ("segment", "run", "rows", "cells", "charge", "fallback_charge")} for s in segs],
            "cells": len(plan0["schedule"]),
            "page_checkpoints_spanning_processes": sorted(k for k, v in split.items() if len(v) > 1),
            "note": "structural only; no row content, status or outcome is read or reported"}


# --- entry --------------------------------------------------------------------------------------------------
def parser():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "launch", "_worker"):
        p = sub.add_parser(name)
        p.add_argument("phase", choices=(RESUME, "recheck"))
        p.add_argument("--attempt", type=int, default=1)
        for f in FLAGS:
            p.add_argument("--" + f.replace("_", "-"), dest=f, action="append" if f == "resume_run" else "store",
                           default=None)
    a = sub.add_parser("assemble")
    for f in ("prior_run", "interruption", "interruption_sha256", "out"):
        a.add_argument("--" + f.replace("_", "-"), dest=f, required=True)
    a.add_argument("--resume-run", dest="resume_run", action="append", default=[])
    return ap


def main(argv=None):
    ns = parser().parse_args(argv)
    try:
        if ns.cmd == "assemble":
            print(json.dumps(assemble(ns.prior_run, ns.interruption, ns.interruption_sha256, ns.resume_run, ns.out), indent=1))
            return
        p = plan(ns)
    except ContinuationError as exc:
        raise SystemExit(f"refused: {exc}")
    if ns.cmd == "plan":
        ok, used = ledger_for(p["continuation"]["segments"])(p)
        print(json.dumps({"plan_sha256": digest(p), "packet_ok": ok, "packet": used, "plan": p}, indent=1, sort_keys=True))
    elif ns.cmd == "launch":
        led = ledger_for(p["continuation"]["segments"])
        print(json.dumps(gate.supervise(ns.phase, p, p["worker_argv"], Path(p["output"]), ledger=led), indent=1, default=str))
    else:
        native.main(ns.phase, p, Path(p["output"]))


if __name__ == "__main__":
    main()
