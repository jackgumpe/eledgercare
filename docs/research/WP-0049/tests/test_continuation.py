"""CPU contracts of the WP-0049 continuation (continuation.py). Constructed controls only: synthetic page ids,
synthetic rows and receipts in a private scratch directory. No model, device, held-out image, truth, or blind
run is opened. No assertion message prints a literal."""
import inspect
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
from common import PRIVATE, digest, ensure_site, sha256_bytes, sha256_file

ensure_site()
import cli
import continuation as C
import gate
import native

IDS = [f"hp_{i:012x}" for i in range(6)]
SCHED = [list(x) for x in native.schedule("full", IDS)]
DEV = (("smoke-01", "smoke", 2, 108.4), ("qualify-stock-01", "qualify-stock", 9, 262.4), ("fit-01", "fit", 41, 1293.4),
       ("smoke-depth-01", "smoke-depth", 2, 90.0), ("qualify-depth-01", "qualify-depth", 10, 700.0),
       ("qualify-fitted-depth-01", "qualify-fitted-depth", 9, 650.0))          # 73 finished passes


def row(phase, label, pid, ck, arm, ci, pos, warm=True):
    return {"schema": native.SCHEMA, "phase": phase, "label": label, "page_id": pid, "checkpoint": ck, "arm": arm,
            "call_index": ci, "schedule_position": pos, "warm": warm, "status": "ok", "finish_reason": "stop",
            "raw_text": "synthetic"}


def line(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n").encode("utf8")


def warm(phase):
    return row(phase, "warmup", native.WARM_PAGE, native.THETA0["name"], "stock", 1, None, False)


def primary_rows(n):
    return [warm("predict")] + [row("predict", "H", p, cli.CK_NAME[c], a, j + 2, j) for j, (p, c, a) in enumerate(SCHED[:n])]


def write_plan(d, plan):
    d.mkdir(parents=True)
    (d / "plan.json").write_text(json.dumps(plan, indent=1, sort_keys=True), encoding="utf8")


class Fixture:
    """A private scratch runs/ directory with 73 finished development passes and an interrupted primary."""

    def __init__(self, cells=6, elapsed=409.078):
        self.root = Path(tempfile.mkdtemp(dir=PRIVATE / "scratch"))
        self.runs = self.root / "runs"
        self.runs.mkdir()
        for name, phase, passes, wall in DEV:
            d = self.runs / name
            write_plan(d, {"phase": phase, "phase_limits": gate.PHASES[phase]})
            (d / "worker.json").write_text(json.dumps({"status": "finished", "passes": passes}), encoding="utf8")
            (d / "supervisor.json").write_text(json.dumps({"elapsed_s": wall, "exit_code": 0}), encoding="utf8")
        self.prim = self.runs / "predict-01"
        self.plan0 = {"schema": "wp49-plan/2", "packet": "WP-0049", "phase": "predict", "attempt": 1,
                      "candidate_tree": C.R4["tree"], "output": str(self.prim),
                      "phase_limits": {"passes": 37, "wall_s": gate.blind_wall(37, "predict"), "output_bytes": 1},
                      "schedule": SCHED, "args": {"input": str(self.root / "blind"), "matrix": "full", "selector": "field-v1",
                                                  "stock_qual": "q", "fit_receipt": "f", "fitted": "s", "fitted_sha256": "e" * 64,
                                                  "depth_qual": "d", "fitted_depth_qual": "fd"},
                      "inputs": {"pages_json_sha256": "1" * 64, "pages": [{"id": p, "sha256": "2" * 64} for p in IDS],
                                 "warmup": "fixtures-v2 train T2-p0 (excluded)"},
                      "receipts": {"stock_qual": {"sha256": "3" * 64}}}
        write_plan(self.prim, self.plan0)
        self.raw = b"".join(line(r) for r in primary_rows(cells))
        (self.prim / "raw.jsonl").write_bytes(self.raw)
        self.meta = self.root / "meta.json"
        self.bind(elapsed=elapsed)

    def bind(self, **over):
        rows = [json.loads(x) for x in (self.prim / "raw.jsonl").read_bytes().splitlines() if x.strip()]
        raw = (self.prim / "raw.jsonl").read_bytes()
        m = {"candidate": C.R4["commit"], "lease_commit": "b" * 40, "full_primary_plan_sha256": digest(self.plan0),
             "partial_stream_sha256": sha256_bytes(raw), "freeze_commit": "c" * 40, "partial_bytes": len(raw),
             "records": [[r["page_id"], r["checkpoint"], r["arm"], r["call_index"], r["label"]] for r in rows],
             "expected_page_arms": 36, "completed_page_arms": len(rows) - 1, "remaining_page_arms": 37 - len(rows),
             "outer_elapsed_s": 409.078, "outer_stop": "synthetic", "end_utc": "2026-01-01T00:00:00+00:00",
             "scoring_opened": False, "previous_finished_native_passes": 73}
        m.update(over)
        self.meta.write_text(json.dumps(m, indent=2), encoding="utf8")
        self.meta_sha = sha256_file(self.meta)
        return m

    def seg0(self):
        return C.prove_initial(self.prim, self.meta, self.meta_sha)

    def resume_run(self, k, offset, kill_at=None, finished=True, elapsed=2000.0):
        """Run the unchanged r4 native._blind over the suffix with a fake worker that follows r4 Worker.call's
        bump / row write / flush order; kill_at simulates an external stop after the call's start."""
        d = self.runs / f"{C.RESUME}-{k:02d}"
        suffix = SCHED[offset:]
        plan = {"schema": "wp49-plan/2", "packet": "WP-0049", "phase": C.RESUME, "attempt": k, "output": str(d),
                "phase_limits": {"passes": 1 + len(suffix), "wall_s": gate.blind_wall(1 + len(suffix), "predict")},
                "schedule": suffix, "args": {"selector": "field-v1"}}
        write_plan(d, plan)
        w = FakeWorker(C.RESUME, plan, d, kill_at)
        log = C.install_start_log(w, d / "call-starts.jsonl")
        try:
            with mock.patch.object(native, "fixture_page", lambda pid: {"id": pid}), \
                    mock.patch.object(native, "fitted_ckpt", lambda w: {"name": "fitted", "sha256": "e" * 64}):
                native._blind(w, [{"id": p} for p in IDS], [tuple(x) for x in suffix], "H")
        except Killed:
            pass
        finally:
            log.close()
            w.rows.close()
        if finished and kill_at is None:
            (d / "worker.json").write_text(json.dumps({"status": "finished", "passes": w.passes}), encoding="utf8")
            (d / "supervisor.json").write_text(json.dumps({"elapsed_s": elapsed, "exit_code": 0, "plan_sha256": digest(plan)}),
                                               encoding="utf8")
        return d, w


class Killed(BaseException):
    pass


class FakeWorker:
    def __init__(self, phase, plan, out, kill_at):
        self.phase, self.plan, self.out, self.passes, self.kill_at = phase, plan, Path(out), 0, kill_at
        self.rows = open(self.out / "raw.jsonl", "x", encoding="utf8")
        self.order = []

    def call(self, page, arm, ckpt, warm=True, selector=None, label="", position=None):
        self.passes += 1                                     # r4: bump before infer
        if self.passes > self.plan["phase_limits"]["passes"]:
            raise RuntimeError("page-pass budget exceeded")
        if self.passes == self.kill_at:
            raise Killed()                                   # process ended inside the native call: no row
        r = row(self.phase, label, page["id"], ckpt["name"], arm, self.passes, position, warm)
        self.rows.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")   # r4: write then flush
        self.rows.flush()
        return r


class Static(unittest.TestCase):
    def test_frozen_sources_and_gate_delta(self):
        compat = C.source_compat()
        self.assertTrue(all(compat.values()), [k for k, v in compat.items() if not v])
        self.assertIsNone(inspect.signature(gate.supervise).parameters["ledger"].default)
        self.assertIs(native.PHASE_FN[C.RESUME], C.predict_resume)
        self.assertEqual(set(native.PHASE_FN) - {C.RESUME}, set(gate.PHASES))

    def test_claim_c_premises_and_their_falsifiers(self):
        prem = C.source_premises()
        self.assertTrue(all(prem.values()), [k for k, v in prem.items() if not v])
        orig = inspect.getsource
        for target, old, new in ((native.Worker.call, "self.rows.flush()", ""),
                                 (native.Worker.call, "self.bump()\n", "pass\n"),
                                 (native._blind, "    rows = []\n", "    rows = []\n    for x in []:\n        pass\n"),
                                 (native, "import json", "import json\nimport threading")):
            fake = lambda o, t=target, a=old, b=new: orig(o).replace(a, b, 1) if o is t else orig(o)
            with mock.patch.object(inspect, "getsource", fake):
                self.assertFalse(all(C.source_premises().values()), old)


class Patched(unittest.TestCase):
    """Coordinator git records (lease release, freeze object) are stubbed for synthetic plans."""
    def setUp(self):
        p1 = mock.patch.object(C, "lease_binding", lambda c, ph, s: {"commit": c, "lease_id": "synthetic", "phase": ph})
        p2 = mock.patch.object(C, "object_id", lambda c, p: "0" * 40)
        p1.start(), p2.start()
        self.addCleanup(p1.stop), self.addCleanup(p2.stop)


class InitialProof(Patched):
    def test_charge_is_rows_plus_one_with_fallback_recorded(self):
        f = Fixture()
        s = f.seg0()
        self.assertEqual((s["rows"], s["cells"], s["charge"]["passes"], s["charge"]["wall_s"]), (7, [0, 6], 8, 409.078))
        self.assertEqual((s["fallback_charge"]["passes"], s["fallback_charge"]["wall_s"]), (37, 3600))
        self.assertEqual((s["reserved"]["passes"], s["maximum"]["passes"]), (37, 8))
        self.assertEqual((s["in_flight"]["call_index"], s["in_flight"]["cell"]), (8, SCHED[6]))
        self.assertTrue(all(s["premises"].values()))

    def test_refusals(self):
        def refused(f, why):
            with self.assertRaises(C.ContinuationError, msg=why):
                f.seg0()

        f = Fixture()
        f.meta_sha = "0" * 64
        refused(f, "unbound interruption receipt")
        f = Fixture()
        (f.prim / "raw.jsonl").write_bytes(f.raw.replace(b"synthetic", b"synthetiC", 1))
        refused(f, "stream bytes changed after the receipt")
        f = Fixture()
        (f.prim / "raw.jsonl").write_bytes(f.raw[:-1])
        f.bind()
        refused(f, "torn last line")
        f = Fixture()
        lines = f.raw.splitlines(keepends=True)
        (f.prim / "raw.jsonl").write_bytes(b"".join([lines[0], lines[2], lines[1]] + lines[3:]))
        f.bind()
        refused(f, "cells out of schedule order")
        f = Fixture()
        rows = primary_rows(6)
        rows[3]["call_index"] = 9
        (f.prim / "raw.jsonl").write_bytes(b"".join(line(r) for r in rows))
        f.bind()
        refused(f, "call index gap")
        f = Fixture()
        rows = primary_rows(6)
        rows[0]["page_id"] = IDS[0]
        (f.prim / "raw.jsonl").write_bytes(b"".join(line(r) for r in rows))
        f.bind()
        refused(f, "warm-up not the development page")
        f = Fixture()
        (f.prim / "supervisor.json").write_text("{}", encoding="utf8")
        refused(f, "inner receipts present")
        for over, why in (({"records": []}, "records"), ({"outer_elapsed_s": 3601}, "elapsed above ceiling"),
                          ({"outer_elapsed_s": None}, "elapsed absent"), ({"full_primary_plan_sha256": "0" * 64}, "plan"),
                          ({"candidate": "0" * 40}, "candidate"), ({"scoring_opened": True}, "scoring opened"),
                          ({"completed_page_arms": 7}, "counts"), ({"partial_bytes": 1}, "bytes")):
            f = Fixture()
            f.bind(**over)
            refused(f, why)
        f = Fixture()
        with mock.patch.object(C, "source_premises", lambda: {"premise": False}):
            refused(f, "premise fails")
        f = Fixture()
        f.plan0["candidate_tree"] = "0" * 40
        (f.prim / "plan.json").write_text(json.dumps(f.plan0), encoding="utf8")
        f.bind()
        refused(f, "not the r4 tree")


class LedgerAndAssembly(Patched):
    def test_r4_fallback_blocks_and_proven_charge_fits(self):
        f = Fixture()
        s0 = f.seg0()
        resume = {"phase": C.RESUME, "phase_limits": {"passes": 31, "wall_s": gate.blind_wall(31, "predict")}}
        ok, used = gate.within_packet(resume, f.runs)
        self.assertEqual((ok, used["passes"]), (False, 110))
        ok, used = C.ledger_for([s0])(resume, f.runs)
        self.assertEqual((ok, used["passes"], used["fallback_total"]["passes"], used["maximum_after_run"]["passes"]),
                         (True, 81, 110, 112))
        rec = next(r for r in used["runs"] if r["run"] == "predict-01")
        self.assertEqual((rec["fallback_charge"]["passes"], rec["proven_charge"]["passes"]), (37, 8))
        other = Path(tempfile.mkdtemp(dir=PRIVATE / "scratch"))
        moved = dict(s0, path=str(other / "predict-01"))
        self.assertEqual(C.ledger_for([moved])(resume, f.runs)[1]["passes"], 110)   # proof bound to its directory
        f.resume_run(1, 6)
        rc = {"phase": "recheck", "phase_limits": {"passes": 7, "wall_s": 600}}
        self.assertFalse(gate.within_packet(rc, f.runs)[0])
        ok, used = C.ledger_for([s0])(rc, f.runs)
        self.assertEqual((ok, used["passes"], used["maximum_after_run"]["passes"]), (True, 112, 119))

    def test_resume_start_log_and_exact_assembly(self):
        f = Fixture()
        d, w = f.resume_run(1, 6)
        starts = [json.loads(x) for x in (d / "call-starts.jsonl").read_bytes().splitlines()]
        self.assertEqual([s["call_index"] for s in starts], list(range(1, 32)))
        self.assertEqual(w.passes, 31)
        plan0, segs, done = C.chain(f.prim, f.meta, f.meta_sha, [d])
        self.assertEqual((done, segs[1]["cells"], segs[1]["charge"]["passes"], segs[1]["finished"]), (36, [6, 36], 31, True))
        out = f.root / "restored.jsonl"
        res = C.assemble(f.prim, f.meta, f.meta_sha, [d], out)
        data = out.read_bytes()
        lines = data.splitlines(keepends=True)
        self.assertEqual(json.loads(lines[0])["schema"], C.SCHEMA_SEGMENT)
        self.assertEqual(b"".join(lines[1:8]), f.raw)                      # original rows byte for byte
        ev = json.loads(lines[8])
        self.assertEqual((ev["schema"], ev["call_index"], ev["cell"]), (C.SCHEMA_EVENT, 8, SCHED[6]))
        self.assertEqual(json.loads(lines[9])["schedule_position_offset"], 6)
        self.assertEqual(b"".join(lines[10:]), (d / "raw.jsonl").read_bytes())
        self.assertEqual((res["sha256"], res["cells"]), (sha256_bytes(data), 36))
        self.assertEqual(len(res["page_checkpoints_spanning_processes"]), 6)   # first three pages: stock in segment 0
        with self.assertRaises(FileExistsError):
            C.assemble(f.prim, f.meta, f.meta_sha, [d], out)
        # the unchanged r4 scorer sees each scheduled cell exactly once (constructed truth; outcomes not asserted)
        rows = [json.loads(x) for x in lines]
        truth = {p: {"family": "synthetic", "fields": {"Reference": "R", "Amount": "1"}} for p in IDS}
        _, details, used = cli.score_rows(rows, truth, plan0)
        self.assertEqual(len(details), 36)
        self.assertFalse({"missing_row", "duplicated_row"} & {w for dd in details for w in dd["why"].values()})

    def test_interrupted_continuation_then_bounded_retry(self):
        f = Fixture()
        d1, w1 = f.resume_run(1, 6, kill_at=12)              # warm-up + 10 cells flushed; call 12 started
        s1 = C.prove_resume(d1, 1, 6, SCHED)
        self.assertEqual((s1["rows"], s1["measured"]["starts_logged"], s1["charge"]["passes"], s1["cells"]), (11, 12, 12, [6, 16]))
        self.assertEqual((s1["in_flight"]["call_index"], s1["in_flight"]["cell"]), (12, SCHED[16]))
        self.assertEqual(s1["charge"]["wall_s"], gate.blind_wall(31, "predict"))
        d2, w2 = f.resume_run(2, 16)
        self.assertEqual(w2.passes, 21)
        with self.assertRaises(C.ContinuationError):
            C.chain(f.prim, f.meta, f.meta_sha, [d2, d1])
        plan0, segs, done = C.chain(f.prim, f.meta, f.meta_sha, [d1, d2])
        self.assertEqual(done, 36)
        out = f.root / "restored.jsonl"
        C.assemble(f.prim, f.meta, f.meta_sha, [d1, d2], out)
        evs = [json.loads(x) for x in out.read_bytes().splitlines() if json.loads(x).get("schema") == C.SCHEMA_EVENT]
        self.assertEqual([(e["segment"], e["call_index"]) for e in evs], [(0, 8), (1, 12)])
        rc = {"phase": "recheck", "phase_limits": {"passes": 7, "wall_s": 600}}
        ok, used = C.ledger_for(segs)(rc, f.runs)
        self.assertEqual((ok, used["passes"], used["maximum_after_run"]["passes"]), (False, 114, 121))   # exact limit
        stock = {"phase": "recheck", "phase_limits": {"passes": 3, "wall_s": 600}}
        self.assertTrue(C.ledger_for(segs)(stock, f.runs)[0])

    def test_start_log_precedes_native_call_and_rows_are_fsynced(self):
        f = Fixture()
        d = f.runs / "probe"
        d.mkdir()
        w = FakeWorker("x", {"phase_limits": {"passes": 9}}, d, kill_at=2)
        seen = []
        orig = w.call

        def spy(*a, **k):
            seen.append((d / "call-starts.jsonl").read_bytes().count(b"\n"))
            return orig(*a, **k)

        w.call = spy
        log = C.install_start_log(w, d / "call-starts.jsonl")
        page = {"id": "T2-p0"}
        w.call(page, "stock", native.THETA0, warm=False, label="warmup")
        with self.assertRaises(Killed):
            w.call(page, "stock", native.THETA0, label="H", position=0)
        log.close()
        self.assertEqual(seen, [1, 2])                         # event durable before the call body runs
        with self.assertRaises(FileExistsError):
            C.install_start_log(w, d / "call-starts.jsonl")

    def test_plans_resume_and_recheck(self):
        f = Fixture()
        s0 = f.seg0()
        trees = []

        def bind(kinds, args, tree):
            trees.append(tree)
            return f.plan0["receipts"]

        pages = {k: f.plan0["inputs"][k] for k in ("pages_json_sha256", "pages")}
        base = ["--prior-run", str(f.prim), "--interruption", str(f.meta), "--interruption-sha256", f.meta_sha]
        mk = lambda *a: C.plan(C.parser().parse_args(["plan", *a]))
        with mock.patch.object(cli, "bind_receipts", bind), mock.patch.object(cli, "blind_pages", lambda d: pages):
            p = mk(C.RESUME, "--attempt", "1", *base)
            self.assertEqual(digest(p), digest(mk(C.RESUME, "--attempt", "1", *base)))
            self.assertEqual((p["schedule"], p["phase_limits"]["passes"], p["phase_limits"]["wall_s"]),
                             (SCHED[6:], 31, gate.blind_wall(31, "predict")))
            self.assertEqual((Path(p["output"]), p["inputs"]["pages"]), (f.runs / f"{C.RESUME}-01", f.plan0["inputs"]["pages"]))
            self.assertEqual(p["worker_argv"][3:5], [str(HERE / "continuation.py"), "_worker"])
            self.assertEqual(p["continuation"]["segments"][0]["charge"], s0["charge"])
            self.assertEqual(set(trees), {C.R4["tree"]})
            for bad in (("--attempt", "2", *base), ("--attempt", "4", *base), ("--attempt", "1", *base, "--page", IDS[0])):
                with self.assertRaises(C.ContinuationError):
                    mk(C.RESUME, *bad)
            with self.assertRaises(C.ContinuationError):
                mk("recheck", "--attempt", "1", *base, "--page", IDS[0])          # primary not complete
            d1, _ = f.resume_run(1, 6)
            with self.assertRaises(C.ContinuationError):
                mk(C.RESUME, "--attempt", "2", *base, "--resume-run", str(d1))      # nothing remains
            restored = f.root / "restored.jsonl"
            C.assemble(f.prim, f.meta, f.meta_sha, [d1], restored)
            fr = f.root / "freeze.json"
            fr.write_text(json.dumps({"stream_sha256": sha256_file(restored), "lines": 40, "rows": []}), encoding="utf8")
            R = ["recheck", "--attempt", "1", *base, "--resume-run", str(d1), "--restored", str(restored), "--prior-freeze", str(fr)]
            rc = mk(*R, "--page", IDS[0])
            self.assertEqual((rc["phase_limits"]["passes"], rc["schedule"]), (7, [list(x) for x in native.schedule("full", [IDS[0]])]))
            self.assertEqual(rc["prior"]["prior_plan"]["plan_sha256"], digest(f.plan0))
            self.assertEqual((rc["inputs"]["pages"], rc["prior"]["restored_stream"]["sha256"]),
                             ([f.plan0["inputs"]["pages"][0]], sha256_file(restored)))
            self.assertEqual(mk(*R, "--page", IDS[0], "--scope", "stock")["phase_limits"]["passes"], 3)
            with self.assertRaises(C.ContinuationError):
                mk(*R, "--page", IDS[1])
            other = f.root / "other.jsonl"
            other.write_bytes(restored.read_bytes() + b"\n")
            fr2 = f.root / "freeze2.json"
            fr2.write_text(json.dumps({"stream_sha256": sha256_file(other), "lines": 41, "rows": []}), encoding="utf8")
            with self.assertRaises(C.ContinuationError):
                mk("recheck", "--attempt", "1", *base, "--resume-run", str(d1), "--restored", str(other),
                   "--prior-freeze", str(fr2), "--page", IDS[0])
        with mock.patch.object(cli, "bind_receipts", bind), \
                mock.patch.object(cli, "blind_pages", lambda d: dict(pages, pages_json_sha256="9" * 64)):
            with self.assertRaises(C.ContinuationError):
                mk(C.RESUME, "--attempt", "1", *base)                                # blind input changed


if __name__ == "__main__":
    unittest.main()
