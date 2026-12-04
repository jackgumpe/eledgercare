"""Independent non-author CPU verification of WP-0049 recovery candidate (cfc96f27) and supervision (73433c71).

Owner: eld-rd-reviewer (non-author and held-out custodian).
CPU-only (CUDA_VISIBLE_DEVICES=-1, -B -s); zero GPU/torch/model/nvidia-smi calls;
zero access to sealed/ truth or pixels; zero writes to partner/author scratch.
Emits a SAFE aggregate JSON (hashes, counts, booleans, timings, verdicts only).
"""

from __future__ import annotations

import ast
import datetime as dt
import difflib
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

REVIEW_DIR = Path(__file__).resolve().parent
REVIEW_REPO = REVIEW_DIR.parents[2]
SPEED_REVIEW = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review")
INPUTS = SPEED_REVIEW / "inputs"
RECOVERY_SRC = INPUTS / "recovery-source" / "docs" / "research" / "WP-0049"
RECOVERY_MANIFEST = INPUTS / "recovery-source" / "manifest.json"
R4_SRC = INPUTS / "r4-author" / "docs" / "research" / "WP-0049"
SUP_DIR = INPUTS / "recovery-supervision"
SUP_MANIFEST = SUP_DIR / "manifest.json"
R4_SUP = INPUTS / "r4-coord" / "docs" / "coordination" / "WP-0049" / "supervise.py"
NATIVE_REPO = Path(r"C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-native")
NATIVE_SRC = NATIVE_REPO / "docs" / "research" / "WP-0049"
Q0_PSUTIL_DIR = Path(r"C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Lib\site-packages\psutil")
SCRATCH_ROOT = SPEED_REVIEW / "scratch"
OUT_JSON = REVIEW_DIR / "recovery-readiness-checks.json"

EXPECTED_RECOVERY_COMMIT = "cfc96f2708319933650b8d706fca5f46c49d9408"
EXPECTED_RECOVERY_TREE = "03fbf11e38ef471aac60760420768cee4a45ba40"
EXPECTED_R4_COMMIT = "001e1aa32b1c4f53839359c95a403689a46dbecd"
EXPECTED_R4_TREE = "223e448a88ee32a8d4c634e64bd11313e35179d3"
EXPECTED_COORD_COMMIT = "73433c7123ec682754ee537afc2451c8704b694f"
EXPECTED_UUID = "GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d"
EXPECTED_BASE_PY_SHA = "4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a"

FROZEN_CORE = (
    "native.py",
    "depth.py",
    "sidecar.py",
    "scorer.py",
    "receipts.py",
    "common.py",
    "fixtures.py",
    "cli.py",
    "protocol.json",
    "commitments/fixtures.json",
    "tests/test_cpu.py",
)

REAL_OPAQUE_IDS = [
    "hp_33b72c98812c",
    "hp_4a960e5b7a45",
    "hp_6f1914d59449",
    "hp_752e3ad81e68",
    "hp_d411b32e79d9",
    "hp_f3d196a16e28",
]

DEV_RUNS_SPEC = (
    ("smoke-01", "smoke", 2, 108.4),
    ("qualify-stock-01", "qualify-stock", 9, 262.4),
    ("fit-01", "fit", 41, 1293.4),
    ("smoke-depth-01", "smoke-depth", 2, 90.0),
    ("qualify-depth-01", "qualify-depth", 10, 310.0),
    ("qualify-fitted-depth-01", "qualify-fitted-depth", 9, 289.206),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def git_out(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class Killed(BaseException):
    pass


class SyntheticWorker:
    """Minimal CPU fake worker reproducing r4 Worker.call bump -> write -> flush order."""

    def __init__(self, phase: str, plan: dict, out: Path, kill_at: int | None = None):
        self.phase = phase
        self.plan = plan
        self.out = Path(out)
        self.passes = 0
        self.kill_at = kill_at
        self.rows = (self.out / "raw.jsonl").open("x", encoding="utf-8")

    def call(self, page, arm, ckpt, warm=True, selector=None, label="", position=None):
        self.passes += 1
        if self.passes > self.plan["phase_limits"]["passes"]:
            raise RuntimeError("page-pass budget exceeded")
        if self.passes == self.kill_at:
            raise Killed()
        row = {
            "schema": "wp49-raw/2",
            "phase": self.phase,
            "label": label,
            "page_id": page["id"],
            "checkpoint": ckpt["name"],
            "arm": arm,
            "call_index": self.passes,
            "schedule_position": position,
            "warm": warm,
            "status": "ok",
            "finish_reason": "stop",
            "raw_text": "synthetic_cpu_placeholder",
        }
        self.rows.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
        self.rows.flush()
        return row


def make_line(obj: dict) -> bytes:
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def run_group1_source_equivalence():
    manifest = read_json(RECOVERY_MANIFEST)
    assert manifest["revision"] == EXPECTED_RECOVERY_COMMIT

    manifest_ok = {}
    export_eq_native = {}
    for rel, rec in sorted(manifest["files"].items()):
        exp_path = INPUTS / "recovery-source" / rel
        nat_path = NATIVE_REPO / rel
        exp_sha = sha256_file(exp_path)
        nat_sha = sha256_file(nat_path)
        manifest_ok[rel] = (exp_sha == rec["sha256"] and exp_path.stat().st_size == rec["bytes"])
        export_eq_native[rel] = (exp_sha == nat_sha)

    frozen_core_eq_r4 = {}
    for rel in FROZEN_CORE:
        a = sha256_file(RECOVERY_SRC / rel)
        b = sha256_file(R4_SRC / rel)
        frozen_core_eq_r4[rel] = (a == b)

    # Exact gate.py diff check
    g_old = (R4_SRC / "gate.py").read_bytes()
    g_new = (RECOVERY_SRC / "gate.py").read_bytes()
    diff_lines = list(
        difflib.unified_diff(
            g_old.decode("utf-8").splitlines(),
            g_new.decode("utf-8").splitlines(),
            fromfile="r4/gate.py",
            tofile="recovery/gate.py",
            lineterm="",
        )
    )
    changed_minus = [l for l in diff_lines if l.startswith("-") and not l.startswith("---")]
    changed_plus = [l for l in diff_lines if l.startswith("+") and not l.startswith("+++")]
    exact_gate_delta = (
        len(g_new) - len(g_old) == 25
        and changed_minus
        == [
            "-def supervise(phase, plan_obj, worker_argv, out):",
            "-    ok, used = within_packet(plan_obj)",
        ]
        and changed_plus
        == [
            "+def supervise(phase, plan_obj, worker_argv, out, ledger=None):",
            "+    ok, used = (ledger or within_packet)(plan_obj)",
        ]
    )

    native_head = git_out(NATIVE_REPO, "rev-parse", "HEAD")
    native_tree = git_out(NATIVE_REPO, "rev-parse", "HEAD:docs/research/WP-0049")
    native_dirty = bool(git_out(NATIVE_REPO, "status", "--short", "--", "docs/research/WP-0049"))

    sys.path.insert(0, str(NATIVE_SRC))
    import continuation as C  # noqa: E402
    import native  # noqa: E402

    compat = C.source_compat()
    premises = C.source_premises()

    # Claim C static falsifiers
    orig_getsource = inspect.getsource
    falsifier_results = {}
    mutations = [
        ("drop_flush", native.Worker.call, "self.rows.flush()", ""),
        ("drop_bump", native.Worker.call, "self.bump()\n", "pass\n"),
        ("extra_blind_loop", native._blind, "    rows = []\n", "    rows = []\n    for _ in []:\n        pass\n"),
        ("add_threading_import", native, "import json", "import json\nimport threading"),
        ("add_predict_extra_call", native.predict, "rows = _blind(", "w.call(None, 'stock', THETA0)\n        rows = _blind("),
    ]
    for label, target, old, new in mutations:
        def _fake(obj, t=target, a=old, b=new):
            src = orig_getsource(obj)
            return src.replace(a, b, 1) if obj is t else src

        with mock.patch.object(inspect, "getsource", _fake):
            falsifier_results[label] = not all(C.source_premises().values())

    meta = read_json(SUP_DIR / "prediction-interruption.json")
    lb = C.lease_binding(meta["lease_commit"], "predict", meta["full_primary_plan_sha256"])
    freeze_oid = C.object_id(meta["freeze_commit"], "docs/coordination/WP-0049/predict-freeze.json")

    return {
        "recovery_commit_verified": manifest["revision"] == EXPECTED_RECOVERY_COMMIT and native_head == EXPECTED_RECOVERY_COMMIT,
        "recovery_tree_verified": native_tree == EXPECTED_RECOVERY_TREE,
        "w049_native_clean": not native_dirty,
        "manifest_files_count": len(manifest_ok),
        "all_manifest_files_match": all(manifest_ok.values()),
        "all_export_files_match_w049_native": all(export_eq_native.values()),
        "frozen_core_count": len(frozen_core_eq_r4),
        "all_11_frozen_core_byte_identical_to_r4": all(frozen_core_eq_r4.values()),
        "gate_delta_bytes": len(g_new) - len(g_old),
        "gate_delta_exact_2_lines": exact_gate_delta,
        "source_compat_all_true": all(compat.values()),
        "source_compat_keys": len(compat),
        "source_premises_all_true": all(premises.values()),
        "source_premise_falsifiers_all_caught": all(falsifier_results.values()),
        "source_premise_falsifiers": falsifier_results,
        "real_lease_binding_verified": lb["lease_id"] == "predict-01-r4" and lb["commit"] == meta["lease_commit"],
        "real_freeze_object_exists": len(freeze_oid) == 40,
        "real_freeze_object_id": freeze_oid,
        "pass": (
            native_head == EXPECTED_RECOVERY_COMMIT
            and native_tree == EXPECTED_RECOVERY_TREE
            and not native_dirty
            and all(manifest_ok.values())
            and all(export_eq_native.values())
            and all(frozen_core_eq_r4.values())
            and exact_gate_delta
            and all(compat.values())
            and all(premises.values())
            and all(falsifier_results.values())
            and lb["lease_id"] == "predict-01-r4"
            and len(freeze_oid) == 40
        ),
    }


def run_group2_coordinator_and_origin():
    sup_man = read_json(SUP_MANIFEST)
    assert sup_man["coord_commit"] == EXPECTED_COORD_COMMIT
    sup_files_ok = {rel: sha256_file(SUP_DIR / rel) == h for rel, h in sorted(sup_man["files"].items())}

    origin = read_json(SUP_DIR / "interrupted-origin.json")
    pre_chk = read_json(SUP_DIR / "pre-continuation-checks.json")
    interr = read_json(SUP_DIR / "prediction-interruption.json")
    followup = read_json(SUP_DIR / "device-stop-followup.json")
    sched_doc = read_json(SUP_DIR / "primary-schedule.json")
    census = read_json(SUP_DIR / "resident-census-controls.json")
    ret_doc = read_json(SUP_DIR / "returns" / "predict-01-r4.json")
    lease_doc = read_json(SUP_DIR / "leases" / "predict-01-r4.json")
    int_receipt = read_json(INPUTS / "interrupt-receipt.json")
    int_ident = read_json(INPUTS / "interrupt-worker-identity.json")

    int_receipt_sha = sha256_file(INPUTS / "interrupt-receipt.json")
    int_ident_sha = sha256_file(INPUTS / "interrupt-worker-identity.json")
    interr_sha = sha256_file(SUP_DIR / "prediction-interruption.json")

    # Verify unsanitized primary plan canonical digest matches meta/schedule/lease
    ap_unsan = json.loads(json.dumps(lease_doc["plan"]["author_plan"]).replace("%USERPROFILE%", r"C:\\Users\\jackg"))
    ap_canon_sha = sha256_bytes(json.dumps(ap_unsan, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8"))

    # Verify initial_device contexts in interrupt-receipt are a strict subset of lease observed_contexts
    lease_ctx = {str(c["pid"]): c["exe"].casefold() for c in lease_doc["observed_contexts"]}
    init_ctx = {str(pid): exe.casefold() for pid, exe in int_receipt["initial_device"]["contexts"].items()}
    init_subset_of_lease = all(lease_ctx.get(pid) == exe for pid, exe in init_ctx.items())

    # Verify schedule prefix alignment (records[0] warmup + records[1:7] == primary_order[:6])
    ck_map = {"theta0": "theta0-stock", "fitted": "fitted"}
    expected_records = [["T2-p0", "theta0-stock", "stock", 1, "warmup"]] + [
        [p, ck_map[c], a, idx + 2, "H"] for idx, (p, c, a) in enumerate(sched_doc["primary_order"][:6])
    ]
    records_exact = interr["records"] == expected_records
    remaining_cells = sched_doc["primary_order"][6:]
    remaining_stock = [x for x in remaining_cells if x[2] == "stock"]
    remaining_depth = [x for x in remaining_cells if x[2] in ("duplicate", "repeat")]

    # Verify stop followup timestamps prove msedgewebview2 PID 25424 was created AFTER stop
    t_stop = dt.datetime.fromisoformat(followup["stopped_at"])
    t_last = dt.datetime.fromisoformat(followup["last_retained_sampling_utc"])
    t_later = dt.datetime.fromisoformat(followup["later_census"]["created_utc"])
    later_after_stop_s = (t_later - t_stop).total_seconds()
    last_before_stop_s = (t_stop - t_last).total_seconds()

    # Verify Q0 psutil file hashes match resident-census-controls.json
    psutil_hashes_ok = {
        fname: sha256_file(Q0_PSUTIL_DIR / fname) == want_sha
        for fname, want_sha in sorted(census["loaded_q0_psutil_files"].items())
    }

    checks = {
        "coord_manifest_all_10_match": all(sup_files_ok.values()),
        "interrupt_receipt_sha_matches_origin_and_return": (
            int_receipt_sha == origin["outer_receipt_sha256"] == ret_doc["receipt_sha256"]
        ),
        "interrupt_worker_identity_sha_matches_origin": int_ident_sha == origin["inner_worker_identity_sha256"],
        "interruption_meta_sha_matches_manifest": interr_sha == sup_man["files"]["prediction-interruption.json"],
        "worker_identity_pinned_runtime": (
            int_ident["interpreter"]["sha256"] == EXPECTED_BASE_PY_SHA
            and int_ident["interpreter"]["pyvenv_version"] == "3.12.10"
            and int_ident["venv_relation"] == "launcher-parent"
            and int_ident["pid"] == origin["provenance"]["worker_pid"] == 15760
            and int_ident["create_time"] == origin["provenance"]["worker_create_time"]
            and int_ident["env"]["CUDA_VISIBLE_DEVICES"] == EXPECTED_UUID
            and int_ident["env"]["HF_HUB_OFFLINE"] == "1"
            and int_ident["env"]["TRANSFORMERS_OFFLINE"] == "1"
            and int_ident["env"]["CUBLAS_WORKSPACE_CONFIG"] == ":4096:8"
            and int_ident["env"]["OMP_NUM_THREADS"] == "1"
            and int_ident["env"]["MKL_NUM_THREADS"] == "1"
            and int_ident["env"]["OPENBLAS_NUM_THREADS"] == "1"
            and int_ident["env"]["PYTHONHASHSEED"] == "0"
        ),
        "outer_receipt_unelevated_and_exact_timing": (
            int_receipt["supervisor_token"] == {"integrity_rid": 8192, "elevated": False, "effective_admin": False}
            and int_receipt["elapsed_s"] == interr["outer_elapsed_s"] == ret_doc["elapsed_supervisor_seconds"]
            and int_receipt["end"] == interr["end_utc"] == followup["stopped_at"] == ret_doc["end"]
            and int_receipt["error"] == interr["outer_stop"] == ret_doc["error"]
            and int_receipt["exit"] is None
            and int_receipt["runtime"]["selected_hashes"] == ret_doc["runtime_files"]
        ),
        "initial_device_contexts_subset_of_lease": init_subset_of_lease,
        "unsanitized_primary_plan_sha_consistent": (
            ap_canon_sha
            == lease_doc["plan"]["author_plan_sha256"]
            == interr["full_primary_plan_sha256"]
            == sched_doc["plan_sha256"]
        ),
        "schedule_36_prefix_6_suffix_30_exact": (
            len(sched_doc["primary_order"]) == 36
            and records_exact
            and len(remaining_cells) == 30
            and len(remaining_stock) == 6
            and len(remaining_depth) == 24
        ),
        "pre_continuation_18_objects_and_framing_verified": (
            pre_chk["includes_outcome_or_truth_checks"] is False
            and pre_chk["raw_bytes"] == interr["partial_bytes"] == 41093
            and pre_chk["raw_sha256"] == interr["partial_stream_sha256"]
            and pre_chk["lines"] == 7
            and pre_chk["all_lines_complete"] is True
            and pre_chk["call_indices"] == [1, 2, 3, 4, 5, 6, 7]
            and pre_chk["exact_scheduled_primary_prefix"] == 6
            and pre_chk["complete_fingerprint_equal"] is True
            and pre_chk["model_objects_matching"] == 18
            and pre_chk["runtime_sources_matching"] == 3
            and interr["scoring_opened"] is False
        ),
        "later_msedgewebview2_created_after_stop": (
            followup["contemporaneous_offender"] is None
            and followup["later_census"]["image"] == "msedgewebview2.exe"
            and followup["later_census"]["pid"] == 25424
            and later_after_stop_s > 2.0
            and last_before_stop_s > 2.0
        ),
        "resident_census_controls_25_of_25_and_q0_psutil_verified": (
            census["ordinary_token"] == {"integrity_rid": 8192, "elevated": False, "effective_admin": False}
            and census["ordinary_user_observed"] == 25
            and census["ordinary_rows_matching_submitter_path_pid_and_creation"] == 25
            and all(census["constructed_branch_results"].values())
            and all(psutil_hashes_ok.values())
        ),
        "admitted_depth_D0_D7_both_checkpoints_all_true": (
            all(sched_doc["admitted_depth"]["depth"]["gates"].values())
            and len(sched_doc["admitted_depth"]["depth"]["gates"]) == 8
            and all(sched_doc["admitted_depth"]["fitted-depth"]["gates"].values())
            and len(sched_doc["admitted_depth"]["fitted-depth"]["gates"]) == 8
        ),
    }

    return {
        "coord_commit": EXPECTED_COORD_COMMIT,
        "private_issuer_sha256": sha256_file(SUP_DIR / "private-issuer.py"),
        "interrupt_receipt_sha256": int_receipt_sha,
        "interrupt_worker_identity_sha256": int_ident_sha,
        "interruption_meta_sha256": interr_sha,
        "primary_plan_sha256": ap_canon_sha,
        "prior_active_seconds": lease_doc["prior_active_seconds"],
        "outer_elapsed_s": interr["outer_elapsed_s"],
        "later_census_delta_after_stop_s": round(later_after_stop_s, 6),
        "last_retained_sample_before_stop_s": round(last_before_stop_s, 6),
        "lease_observed_contexts_count": len(lease_ctx),
        "initial_device_contexts_count": len(init_ctx),
        "checks": checks,
        "pass": all(checks.values()),
    }


def run_group3_continuation_cpu_controls():
    sys.path.insert(0, str(NATIVE_SRC))
    import cli  # noqa: E402
    import continuation as C  # noqa: E402
    import gate  # noqa: E402
    import native  # noqa: E402

    sched = [list(x) for x in native.schedule("full", REAL_OPAQUE_IDS)]
    assert len(sched) == 36

    SCRATCH_ROOT.mkdir(parents=True, exist_ok=True)
    results: dict[str, bool] = {}

    def make_primary_rows(n: int) -> list[dict]:
        rows = [
            {
                "schema": native.SCHEMA,
                "phase": "predict",
                "label": "warmup",
                "page_id": native.WARM_PAGE,
                "checkpoint": native.THETA0["name"],
                "arm": "stock",
                "call_index": 1,
                "schedule_position": None,
                "warm": False,
                "status": "ok",
                "finish_reason": "stop",
                "raw_text": "synthetic_warmup",
            }
        ]
        for j, (pid, ck, arm) in enumerate(sched[:n]):
            rows.append(
                {
                    "schema": native.SCHEMA,
                    "phase": "predict",
                    "label": "H",
                    "page_id": pid,
                    "checkpoint": cli.CK_NAME[ck],
                    "arm": arm,
                    "call_index": j + 2,
                    "schedule_position": j,
                    "warm": True,
                    "status": "ok",
                    "finish_reason": "stop",
                    "raw_text": "synthetic_cell",
                }
            )
        return rows

    def setup_env(base_dir: Path, completed_cells: int = 6, elapsed_s: float = 409.078):
        runs = base_dir / "runs"
        runs.mkdir()
        for name, phase, passes, wall in DEV_RUNS_SPEC:
            d = runs / name
            d.mkdir()
            (d / "plan.json").write_text(json.dumps({"phase": phase, "phase_limits": gate.PHASES[phase]}), encoding="utf-8")
            (d / "worker.json").write_text(json.dumps({"status": "finished", "passes": passes}), encoding="utf-8")
            (d / "supervisor.json").write_text(json.dumps({"elapsed_s": wall, "exit_code": 0}), encoding="utf-8")

        prim = runs / "predict-01"
        prim.mkdir()
        plan0 = {
            "schema": "wp49-plan/2",
            "packet": "WP-0049",
            "phase": "predict",
            "attempt": 1,
            "candidate_tree": C.R4["tree"],
            "output": str(prim),
            "phase_limits": {"passes": 37, "wall_s": 3600, "output_bytes": 256 * 1024 * 1024},
            "schedule": sched,
            "args": {
                "input": str(base_dir / "blind"),
                "matrix": "full",
                "selector": "field-v1",
                "stock_qual": "q",
                "fit_receipt": "f",
                "fitted": "s",
                "fitted_sha256": "e" * 64,
                "depth_qual": "d",
                "fitted_depth_qual": "fd",
            },
            "inputs": {
                "pages_json_sha256": "1" * 64,
                "pages": [{"id": p, "sha256": "2" * 64} for p in REAL_OPAQUE_IDS],
                "warmup": "fixtures-v2 train T2-p0 (excluded)",
            },
            "receipts": {"stock_qual": {"sha256": "3" * 64}},
        }
        (prim / "plan.json").write_text(json.dumps(plan0, indent=1, sort_keys=True), encoding="utf-8")
        raw_bytes = b"".join(make_line(r) for r in make_primary_rows(completed_cells))
        (prim / "raw.jsonl").write_bytes(raw_bytes)
        meta_path = base_dir / "meta.json"

        def write_meta(**overrides):
            raw = (prim / "raw.jsonl").read_bytes()
            rows = [json.loads(x) for x in raw.splitlines() if x.strip()]
            m = {
                "candidate": C.R4["commit"],
                "lease_commit": "b" * 40,
                "full_primary_plan_sha256": C.digest(plan0),
                "partial_stream_sha256": sha256_bytes(raw),
                "freeze_commit": "c" * 40,
                "partial_bytes": len(raw),
                "records": [[r["page_id"], r["checkpoint"], r["arm"], r["call_index"], r["label"]] for r in rows],
                "expected_page_arms": 36,
                "completed_page_arms": len(rows) - 1,
                "remaining_page_arms": 37 - len(rows),
                "outer_elapsed_s": elapsed_s,
                "outer_stop": "RuntimeError: other compute client encountered",
                "end_utc": "2026-12-04T13:36:05.254703+00:00",
                "scoring_opened": False,
                "previous_finished_native_passes": 73,
            }
            m.update(overrides)
            meta_path.write_text(json.dumps(m, indent=2), encoding="utf-8")
            return sha256_file(meta_path)

        meta_sha = write_meta()
        return runs, prim, plan0, meta_path, meta_sha, write_meta

    def run_synthetic_resume(runs: Path, k: int, offset: int, kill_at: int | None = None, elapsed_s: float = 1800.0):
        d = runs / f"{C.RESUME}-{k:02d}"
        d.mkdir()
        suffix = sched[offset:]
        p = {
            "schema": "wp49-plan/2",
            "packet": "WP-0049",
            "phase": C.RESUME,
            "attempt": k,
            "output": str(d),
            "phase_limits": {"passes": 1 + len(suffix), "wall_s": gate.blind_wall(1 + len(suffix), "predict")},
            "schedule": suffix,
            "args": {"selector": "field-v1"},
        }
        (d / "plan.json").write_text(json.dumps(p, indent=1, sort_keys=True), encoding="utf-8")
        w = SyntheticWorker(C.RESUME, p, d, kill_at=kill_at)
        log = C.install_start_log(w, d / "call-starts.jsonl")
        try:
            with mock.patch.object(native, "fixture_page", lambda pid: {"id": pid}), mock.patch.object(
                native, "fitted_ckpt", lambda _w: {"name": "fitted", "sha256": "e" * 64}
            ):
                native._blind(w, [{"id": pid} for pid in REAL_OPAQUE_IDS], [tuple(x) for x in suffix], "H")
        except Killed:
            pass
        finally:
            log.close()
            w.rows.close()
        if kill_at is None:
            (d / "worker.json").write_text(json.dumps({"status": "finished", "passes": w.passes}), encoding="utf-8")
            (d / "supervisor.json").write_text(
                json.dumps({"elapsed_s": elapsed_s, "exit_code": 0, "plan_sha256": C.digest(p)}), encoding="utf-8"
            )
        return d, w

    with mock.patch.object(
        C, "lease_binding", lambda c, ph, s: {"commit": c, "lease_id": "synthetic-lease", "release_sha256": "a" * 64}
    ), mock.patch.object(C, "object_id", lambda c, p: "d" * 40):
        # --- Positive end-to-end flow: prove_initial -> plan resume -> ledger -> execute -> assemble -> plan recheck ---
        with tempfile.TemporaryDirectory(prefix="wp49_rev_pos_", dir=SCRATCH_ROOT) as td:
            root = Path(td)
            runs, prim, plan0, meta_path, meta_sha, _ = setup_env(root)
            seg0 = C.prove_initial(prim, meta_path, meta_sha)
            results["pos_seg0_charge_8_and_fallback_37"] = (
                seg0["rows"] == 7
                and seg0["cells"] == [0, 6]
                and seg0["charge"]["passes"] == 8
                and seg0["charge"]["wall_s"] == 409.078
                and seg0["fallback_charge"]["passes"] == 37
                and seg0["fallback_charge"]["wall_s"] == 3600
                and seg0["in_flight"]["call_index"] == 8
                and seg0["in_flight"]["cell"] == sched[6]
            )

            seen_trees: list[str] = []

            def fake_bind(kinds, args, tree):
                seen_trees.append(tree)
                return plan0["receipts"]

            pages_stub = {k: plan0["inputs"][k] for k in ("pages_json_sha256", "pages")}
            base_args = ["--prior-run", str(prim), "--interruption", str(meta_path), "--interruption-sha256", meta_sha]
            mk_plan = lambda *a: C.plan(C.parser().parse_args(["plan", *a]))

            with mock.patch.object(cli, "bind_receipts", fake_bind), mock.patch.object(cli, "blind_pages", lambda _d: pages_stub):
                p_res1 = mk_plan(C.RESUME, "--attempt", "1", *base_args)
                p_res2 = mk_plan(C.RESUME, "--attempt", "1", *base_args)
                results["pos_resume_plan_deterministic_and_31_passes_3390s"] = (
                    C.digest(p_res1) == C.digest(p_res2)
                    and p_res1["schedule"] == sched[6:]
                    and len(p_res1["schedule"]) == 30
                    and p_res1["phase_limits"]["passes"] == 31
                    and p_res1["phase_limits"]["wall_s"] == 3390
                    and set(seen_trees) == {C.R4["tree"]}
                    and p_res1["worker_argv"][3:5] == [str(NATIVE_SRC / "continuation.py"), "_worker"]
                )

                # Ledger comparison: r4 fallback blocks (110+31=141), proven ledger admits (81+31=112)
                ok_fb, used_fb = gate.within_packet(p_res1, runs)
                ok_pr, used_pr = C.ledger_for([seg0])(p_res1, runs)
                results["pos_ledger_fallback_refuses_110_proven_admits_112"] = (
                    (not ok_fb)
                    and used_fb["passes"] == 110
                    and ok_pr
                    and used_pr["passes"] == 81
                    and used_pr["maximum_after_run"]["passes"] == 112
                    and used_pr["fallback_total"]["passes"] == 110
                )

                # Simulate clean completion of predict-resume-01 and assemble
                d1, w1 = run_synthetic_resume(runs, 1, 6, kill_at=None)
                restored = root / "restored-predict.jsonl"
                asm = C.assemble(prim, meta_path, meta_sha, [d1], restored)
                raw_lines = restored.read_bytes().splitlines()
                results["pos_assemble_36_cells_6_cross_process_pairs"] = (
                    w1.passes == 31
                    and asm["cells"] == 36
                    and asm["lines"] == 41  # seg0 head + 7 rows + event + seg1 head + 31 rows
                    and len(asm["page_checkpoints_spanning_processes"]) == 6
                    and asm["page_checkpoints_spanning_processes"]
                    == [
                        "hp_33b72c98812c|fitted",
                        "hp_33b72c98812c|theta0-stock",
                        "hp_4a960e5b7a45|fitted",
                        "hp_4a960e5b7a45|theta0-stock",
                        "hp_6f1914d59449|fitted",
                        "hp_6f1914d59449|theta0-stock",
                    ]
                    and len(raw_lines) == 41
                )

                # Exclusive create on assemble
                excl_ok = False
                try:
                    C.assemble(prim, meta_path, meta_sha, [d1], restored)
                except FileExistsError:
                    excl_ok = True
                results["pos_assemble_exclusive_create"] = excl_ok

                # Author cli.score_rows sees every cell once with zero missing/duplicate
                truth = {pid: {"family": "synthetic", "fields": {"Reference": "R1", "Amount": "1.00"}} for pid in REAL_OPAQUE_IDS}
                _, det, _ = cli.score_rows([json.loads(x) for x in raw_lines], truth, plan0)
                whys = {w for dd in det for w in dd["why"].values()}
                results["pos_author_cli_score_rows_36_exact"] = len(det) == 36 and not ({"missing_row", "duplicated_row"} & whys)

                # Probe frozen reviewer score_heldout_path_r4 in an isolated subprocess on a predict-resume row
                probe_code = (
                    "import json, sys; sys.path.insert(0, sys.argv[1]); "
                    "import score_heldout_path_r4 as r4, scorer_v1_1 as v11; "
                    "rec = json.loads(sys.argv[2]); "
                    "b, _ = r4.normalize_raw_record_for_v1_1(rec, 2); "
                    "a, _ = v11.adapt_or_validate_record(b, 2); "
                    "print(a.get('phase'))"
                )
                sample_resume_row = json.loads((d1 / "raw.jsonl").read_bytes().splitlines()[1])
                probe_res = subprocess.run(
                    [sys.executable, "-B", "-s", "-c", probe_code, str(REVIEW_DIR), json.dumps(sample_resume_row)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                results["audit_frozen_reviewer_wrapper_maps_predict_resume_to_dev_parity_needs_bridge"] = (
                    probe_res.stdout.strip() == "dev_parity"
                )

                # Recheck plan after combined byte freeze (all=7 passes -> 119/120; stock=3 passes -> 115/120)
                fr = root / "freeze.json"
                fr.write_text(json.dumps({"stream_sha256": sha256_file(restored), "lines": 41, "rows": []}), encoding="utf-8")
                rc_args = [
                    "recheck",
                    "--attempt",
                    "1",
                    *base_args,
                    "--resume-run",
                    str(d1),
                    "--restored",
                    str(restored),
                    "--prior-freeze",
                    str(fr),
                    "--page",
                    REAL_OPAQUE_IDS[0],
                ]
                p_rc_all = mk_plan(*rc_args)
                p_rc_stk = mk_plan(*rc_args, "--scope", "stock")
                ok_rc_all, used_rc_all = C.ledger_for(p_rc_all["continuation"]["segments"])(p_rc_all, runs)
                ok_rc_stk, used_rc_stk = C.ledger_for(p_rc_stk["continuation"]["segments"])(p_rc_stk, runs)
                results["pos_recheck_all_7_passes_119_of_120_admitted"] = (
                    p_rc_all["phase_limits"]["passes"] == 7
                    and p_rc_all["phase_limits"]["wall_s"] == 600
                    and len(p_rc_all["schedule"]) == 6
                    and ok_rc_all
                    and used_rc_all["passes"] == 112
                    and used_rc_all["maximum_after_run"]["passes"] == 119
                )
                results["pos_recheck_stock_3_passes_115_of_120_admitted"] = (
                    p_rc_stk["phase_limits"]["passes"] == 3
                    and p_rc_stk["phase_limits"]["wall_s"] == 600
                    and len(p_rc_stk["schedule"]) == 2
                    and ok_rc_stk
                    and used_rc_stk["maximum_after_run"]["passes"] == 115
                )

        # --- Positive edge cases: mid-continuation interrupt + retry; kill on warmup call 1; kill before call 1 ---
        with tempfile.TemporaryDirectory(prefix="wp49_rev_retry_", dir=SCRATCH_ROOT) as td:
            root = Path(td)
            runs, prim, plan0, meta_path, meta_sha, _ = setup_env(root)
            d1, _ = run_synthetic_resume(runs, 1, 6, kill_at=12)  # warmup + 10 cells flushed, call 12 in-flight
            s1 = C.prove_resume(d1, 1, 6, sched)
            d2, w2 = run_synthetic_resume(runs, 2, 16, kill_at=None)  # warmup + 20 cells = 21 passes
            _, segs, done = C.chain(prim, meta_path, meta_sha, [d1, d2])
            ok_all, u_all = C.ledger_for(segs)({"phase": "recheck", "phase_limits": {"passes": 7, "wall_s": 600}}, runs)
            ok_stk, u_stk = C.ledger_for(segs)({"phase": "recheck", "phase_limits": {"passes": 3, "wall_s": 600}}, runs)
            results["pos_interrupted_resume_retry_recheck_boundary_121_refused_117_allowed"] = (
                s1["charge"]["passes"] == 12
                and s1["charge"]["wall_s"] == 3390
                and w2.passes == 21
                and done == 36
                and (not ok_all)
                and u_all["passes"] == 114
                and u_all["maximum_after_run"]["passes"] == 121
                and ok_stk
                and u_stk["maximum_after_run"]["passes"] == 117
            )

        with tempfile.TemporaryDirectory(prefix="wp49_rev_earlykill_", dir=SCRATCH_ROOT) as td:
            root = Path(td)
            runs, prim, plan0, meta_path, meta_sha, _ = setup_env(root)
            d_w, _ = run_synthetic_resume(runs, 1, 6, kill_at=1)  # killed inside warmup call 1
            sw = C.prove_resume(d_w, 1, 6, sched)
            results["pos_resume_killed_in_warmup_charges_1_pass_and_wall_cap"] = (
                sw["rows"] == 0
                and sw["cells"] == [6, 6]
                and sw["charge"]["passes"] == 1
                and sw["charge"]["wall_s"] == 3390
                and sw["in_flight"] == {"call_index": 1, "cell": None, "label": "warmup", "started": "durably logged before the native call"}
            )
            # Zero starts (crashed during w.load() before call 1)
            d0 = runs / f"{C.RESUME}-02"
            d0.mkdir()
            p0 = {
                "schema": "wp49-plan/2",
                "packet": "WP-0049",
                "phase": C.RESUME,
                "attempt": 2,
                "output": str(d0),
                "phase_limits": {"passes": 31, "wall_s": 3390},
                "schedule": sched[6:],
                "args": {"selector": "field-v1"},
            }
            (d0 / "plan.json").write_text(json.dumps(p0), encoding="utf-8")
            s0z = C.prove_resume(d0, 2, 6, sched)
            results["pos_resume_killed_before_first_call_charges_0_passes_and_wall_cap"] = (
                s0z["rows"] == 0 and s0z["charge"]["passes"] == 0 and s0z["charge"]["wall_s"] == 3390 and s0z["in_flight"] is None
            )

        # --- Negative / fail-closed controls ---
        def must_refuse(fn, exc_types=(C.ContinuationError,)) -> bool:
            try:
                fn()
            except exc_types:
                return True
            return False

        with tempfile.TemporaryDirectory(prefix="wp49_rev_neg_", dir=SCRATCH_ROOT) as td:
            base = Path(td)

            # 1. Torn last line
            r1 = base / "n1"
            r1.mkdir()
            _, prim, _, mp, _, wm = setup_env(r1)
            (prim / "raw.jsonl").write_bytes((prim / "raw.jsonl").read_bytes()[:-1])
            ms = wm()
            results["neg_torn_last_line_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 2. Tampered byte without updating receipt
            r2 = base / "n2"
            r2.mkdir()
            _, prim, _, mp, ms, _ = setup_env(r2)
            (prim / "raw.jsonl").write_bytes((prim / "raw.jsonl").read_bytes().replace(b"synthetic_cell", b"synthetic_celL", 1))
            results["neg_tampered_raw_sha_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 3. Wrong meta sha
            results["neg_wrong_meta_sha_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, "0" * 64))

            # 4. Swapped cells
            r4 = base / "n4"
            r4.mkdir()
            _, prim, _, mp, _, wm = setup_env(r4)
            ls = (prim / "raw.jsonl").read_bytes().splitlines(keepends=True)
            (prim / "raw.jsonl").write_bytes(b"".join([ls[0], ls[2], ls[1]] + ls[3:]))
            ms = wm()
            results["neg_swapped_prefix_order_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 5. Call index gap
            r5 = base / "n5"
            r5.mkdir()
            _, prim, _, mp, _, wm = setup_env(r5)
            rows5 = make_primary_rows(6)
            rows5[4]["call_index"] = 99
            (prim / "raw.jsonl").write_bytes(b"".join(make_line(x) for x in rows5))
            ms = wm()
            results["neg_call_index_gap_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 6. Warmup on held-out page
            r6 = base / "n6"
            r6.mkdir()
            _, prim, _, mp, _, wm = setup_env(r6)
            rows6 = make_primary_rows(6)
            rows6[0]["page_id"] = REAL_OPAQUE_IDS[0]
            (prim / "raw.jsonl").write_bytes(b"".join(make_line(x) for x in rows6))
            ms = wm()
            results["neg_warmup_on_heldout_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 7. Inner receipt present
            r7 = base / "n7"
            r7.mkdir()
            _, prim, _, mp, ms, _ = setup_env(r7)
            (prim / "worker.json").write_text("{}", encoding="utf-8")
            results["neg_inner_receipt_present_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 8. scoring_opened == True
            r8 = base / "n8"
            r8.mkdir()
            _, prim, _, mp, _, wm = setup_env(r8)
            ms = wm(scoring_opened=True)
            results["neg_scoring_opened_refused"] = must_refuse(lambda: C.prove_initial(prim, mp, ms))

            # 9. outer_elapsed_s out of bounds / None
            r9 = base / "n9"
            r9.mkdir()
            _, prim, _, mp, _, wm = setup_env(r9)
            ms_hi = wm(outer_elapsed_s=3601.0)
            ms_zero = wm(outer_elapsed_s=0.0)
            results["neg_elapsed_out_of_bounds_refused"] = (
                must_refuse(lambda: C.prove_initial(prim, mp, ms_hi))
                and must_refuse(lambda: C.prove_initial(prim, mp, ms_zero))
            )

            # 10. Tampered call-starts.jsonl (gap, mismatch, excess starts)
            r10 = base / "n10"
            r10.mkdir()
            runs10, _, _, _, _, _ = setup_env(r10)
            d10, _ = run_synthetic_resume(runs10, 1, 6, kill_at=4)  # 3 rows, 4 starts
            st_file = d10 / "call-starts.jsonl"
            st_orig = st_file.read_bytes()
            # Excess start (5 starts for 3 rows)
            extra = json.loads(st_orig.splitlines()[-1])
            extra["call_index"] = 5
            st_file.write_bytes(st_orig + make_line(extra))
            results["neg_start_log_excess_over_rows_plus_1_refused"] = must_refuse(lambda: C.prove_resume(d10, 1, 6, sched))
            # Cell mismatch in start log
            st_lines = [json.loads(x) for x in st_orig.splitlines()]
            st_lines[1]["arm"] = "repeat"
            st_file.write_bytes(b"".join(make_line(x) for x in st_lines))
            results["neg_start_log_cell_mismatch_refused"] = must_refuse(lambda: C.prove_resume(d10, 1, 6, sched))
            # Torn start log
            st_file.write_bytes(st_orig[:-1])
            results["neg_start_log_torn_line_refused"] = must_refuse(lambda: C.prove_resume(d10, 1, 6, sched))

            # 11. Plan/recheck refusals (wrong page, wrong attempt, tampered restored, changed blind input, early recheck)
            r11 = base / "n11"
            r11.mkdir()
            runs11, prim11, plan11, mp11, ms11, _ = setup_env(r11)
            pages11 = {k: plan11["inputs"][k] for k in ("pages_json_sha256", "pages")}
            base11 = ["--prior-run", str(prim11), "--interruption", str(mp11), "--interruption-sha256", ms11]
            mk11 = lambda *a: C.plan(C.parser().parse_args(["plan", *a]))
            with mock.patch.object(cli, "bind_receipts", lambda k, a, t: plan11["receipts"]), mock.patch.object(
                cli, "blind_pages", lambda _d: pages11
            ):
                results["neg_wrong_attempt_refused"] = must_refuse(lambda: mk11(C.RESUME, "--attempt", "2", *base11))
                results["neg_attempt_4_refused"] = must_refuse(lambda: mk11(C.RESUME, "--attempt", "4", *base11))
                results["neg_recheck_before_complete_refused"] = must_refuse(
                    lambda: mk11("recheck", "--attempt", "1", *base11, "--page", REAL_OPAQUE_IDS[0])
                )
                d11, _ = run_synthetic_resume(runs11, 1, 6, kill_at=None)
                results["neg_resume_after_complete_refused"] = must_refuse(
                    lambda: mk11(C.RESUME, "--attempt", "2", *base11, "--resume-run", str(d11))
                )
                rest11 = r11 / "restored.jsonl"
                C.assemble(prim11, mp11, ms11, [d11], rest11)
                fr11 = r11 / "freeze.json"
                fr11.write_text(json.dumps({"stream_sha256": sha256_file(rest11), "lines": 41, "rows": []}), encoding="utf-8")
                rc_base = [
                    "recheck",
                    "--attempt",
                    "1",
                    *base11,
                    "--resume-run",
                    str(d11),
                    "--restored",
                    str(rest11),
                    "--prior-freeze",
                    str(fr11),
                ]
                results["neg_recheck_second_page_refused"] = must_refuse(lambda: mk11(*rc_base, "--page", REAL_OPAQUE_IDS[1]))
                alt_rest = r11 / "alt-restored.jsonl"
                alt_rest.write_bytes(rest11.read_bytes() + b"\n")
                alt_fr = r11 / "alt-freeze.json"
                alt_fr.write_text(json.dumps({"stream_sha256": sha256_file(alt_rest), "lines": 42, "rows": []}), encoding="utf-8")
                results["neg_recheck_tampered_restored_even_with_matching_freeze_refused"] = must_refuse(
                    lambda: mk11(
                        "recheck",
                        "--attempt",
                        "1",
                        *base11,
                        "--resume-run",
                        str(d11),
                        "--restored",
                        str(alt_rest),
                        "--prior-freeze",
                        str(alt_fr),
                        "--page",
                        REAL_OPAQUE_IDS[0],
                    )
                )
                results["neg_recheck_mismatched_freeze_sha_refused"] = must_refuse(
                    lambda: mk11(
                        "recheck",
                        "--attempt",
                        "1",
                        *base11,
                        "--resume-run",
                        str(d11),
                        "--restored",
                        str(rest11),
                        "--prior-freeze",
                        str(alt_fr),
                        "--page",
                        REAL_OPAQUE_IDS[0],
                    )
                )
            with mock.patch.object(cli, "bind_receipts", lambda k, a, t: plan11["receipts"]), mock.patch.object(
                cli, "blind_pages", lambda _d: dict(pages11, pages_json_sha256="9" * 64)
            ):
                results["neg_changed_blind_input_refused"] = must_refuse(lambda: mk11(C.RESUME, "--attempt", "1", *base11))

            # 12. Ledger directory binding: moved proof does NOT apply to runs/
            seg0_11 = C.prove_initial(prim11, mp11, ms11)
            moved_seg0 = dict(seg0_11, path=str(r11 / "other_runs" / "predict-01"))
            ok_mv, u_mv = C.ledger_for([moved_seg0])({"phase": C.RESUME, "phase_limits": {"passes": 31, "wall_s": 3390}}, runs11)
            results["neg_ledger_moved_proof_falls_back_to_37"] = (not ok_mv) and u_mv["passes"] == 141  # 73+37+31 (d11 finished)

            # 13. Worker predict_resume refuses before w.load() if earlier segment raw.jsonl mutated after plan
            r13 = base / "n13"
            r13.mkdir()
            _, prim13, plan13, mp13, ms13, _ = setup_env(r13)
            seg0_13 = C.prove_initial(prim13, mp13, ms13)
            (prim13 / "raw.jsonl").write_bytes((prim13 / "raw.jsonl").read_bytes() + b"\n")

            class _StubW:
                plan = {"receipts": {}, "continuation": {"segments": [seg0_13]}}
                load_called = False

                def load(self):
                    self.load_called = True

            stub_w = _StubW()
            refused_mut = must_refuse(lambda: C.predict_resume(stub_w))
            results["neg_worker_refuses_mutated_segment0_before_load"] = refused_mut and (not stub_w.load_called)

    return {
        "total_cases": len(results),
        "passed_cases": sum(1 for v in results.values() if v),
        "cases": results,
        "pass": all(results.values()),
    }


def run_group4_resident_identity_and_supervise():
    ri = load_module("wp49_resident_identity", SUP_DIR / "resident_identity.py")

    # 1. Verify psutil origin is pinned Q0 site-packages
    psutil_origin_ok = Path(ri.psutil.__file__).resolve().is_relative_to(ri.SITE.resolve())

    # 2. path_digest normalization positive & negative controls
    d1 = ri.path_digest(r"C:\Windows\System32\cmd.exe")
    d2 = ri.path_digest(r"c:/windows/system32/cmd.exe")
    d3 = ri.path_digest(r"\\?\C:\Windows\System32\cmd.exe")
    d4 = ri.path_digest(r"C:\Windows\System32\.\cmd.exe")
    path_digest_ok = (
        d1 is not None
        and len(d1) == 64
        and d1 == d2 == d3 == d4
        and ri.path_digest("relative/path.exe") is None
        and ri.path_digest("") is None
        and ri.path_digest(None) is None
    )

    # 3. Non-intrusive live observe on current own Python process ONLY
    self_pid = os.getpid()
    self_exe = sys.executable
    obs_self = ri.observe(self_pid, self_exe, details=True)
    expected_self = {
        "pid": self_pid,
        "exe": Path(self_exe).name,
        "created": obs_self["created"],
        "full_image_path_sha256": obs_self["full_image_path_sha256"],
    }
    expected_case = dict(expected_self, exe=expected_self["exe"].upper())

    same_resident_cases = {
        "self_exact_match_true": ri.same_resident(expected_self, obs_self) is True,
        "self_casefold_exe_true": ri.same_resident(expected_case, obs_self) is True,
        "changed_pid_false": ri.same_resident(dict(expected_self, pid=self_pid + 1), obs_self) is False,
        "changed_exe_false": ri.same_resident(dict(expected_self, exe="other.exe"), obs_self) is False,
        "changed_created_pid_reuse_false": ri.same_resident(
            dict(expected_self, created=obs_self["created"] + 0.001), obs_self
        )
        is False,
        "changed_path_sha_false": ri.same_resident(dict(expected_self, full_image_path_sha256="0" * 64), obs_self) is False,
        "observed_created_none_false": ri.same_resident(expected_self, dict(obs_self, created=None)) is False,
        "observed_path_sha_none_false": ri.same_resident(expected_self, dict(obs_self, full_image_path_sha256=None)) is False,
        "expected_none_false": ri.same_resident(None, obs_self) is False,
        "expected_missing_created_false": ri.same_resident(
            {k: v for k, v in expected_self.items() if k != "created"}, obs_self
        )
        is False,
        "expected_missing_path_sha_false": ri.same_resident(
            {k: v for k, v in expected_self.items() if k != "full_image_path_sha256"}, obs_self
        )
        is False,
    }

    # 4. AST & line-order audit of supervise.py diff vs r4-coord/supervise.py
    sup_src = (SUP_DIR / "supervise.py").read_text(encoding="utf-8")
    sup_lines = sup_src.splitlines()
    tree = ast.parse(sup_src)

    # Locate the while p.poll() is None loop inside def run
    write_line = flush_line = enforce_loop_line = None
    for idx, line in enumerate(sup_lines, 1):
        if 'telemetry.write(json.dumps(reading)+"\\n")' in line:
            write_line = idx
        elif "telemetry.flush()" in line:
            flush_line = idx
        elif 'for pid,name in reading["contexts"].items():' in line:
            enforce_loop_line = idx

    write_and_flush_before_enforce = (
        write_line is not None
        and flush_line is not None
        and enforce_loop_line is not None
        and write_line < flush_line < enforce_loop_line
    )

    # Check both exception paths in enforcement loop record offending_sample & unadmitted_context before raising
    offending_lines = [i for i, l in enumerate(sup_lines, 1) if 'report["offending_sample"]=reading' in l]
    unadmitted_lines = [i for i, l in enumerate(sup_lines, 1) if 'report["unadmitted_context"]=observe(pid,name,details=True)' in l]
    both_error_branches_capture_offender = len(offending_lines) == 2 and len(unadmitted_lines) == 2

    # Check pre-launch gate uses same_resident
    prelaunch_uses_same_resident = (
        'if any(not same_resident(allowed.get(pid),origin) for pid,origin in start["identities"].items()):' in sup_src
    )

    # Non-blocking diagnostic observations on supervise.py (verified statically)
    diag_identities_lacks_len2_filter = 'for pid,name in p}' in sup_src and 'if len(row)==2' in sup_src
    diag_unadmitted_passes_basename = 'observe(pid,name,details=True)' in sup_src

    # Verify private-issuer.py asserts non-null created and full_image_path_sha256
    issuer_src = (SUP_DIR / "private-issuer.py").read_text(encoding="utf-8")
    issuer_binds_4tuple = (
        "assert identity['full_image_path_sha256'] and identity['created'] is not None" in issuer_src
        and "'created':identity['created'],'full_image_path_sha256':identity['full_image_path_sha256']" in issuer_src
    )

    return {
        "psutil_origin_pinned_q0": psutil_origin_ok,
        "path_digest_controls_pass": path_digest_ok,
        "live_self_observe_non_null": (
            obs_self["pid"] == self_pid
            and obs_self["created"] is not None
            and obs_self["full_image_path_sha256"] is not None
            and obs_self["session_id"] is not None
        ),
        "same_resident_cases_passed": sum(1 for v in same_resident_cases.values() if v),
        "same_resident_cases_total": len(same_resident_cases),
        "same_resident_cases": same_resident_cases,
        "supervise_ast_valid": isinstance(tree, ast.Module),
        "supervise_write_and_flush_before_enforce": write_and_flush_before_enforce,
        "supervise_lines": {"write": write_line, "flush": flush_line, "enforce_loop": enforce_loop_line},
        "supervise_both_error_branches_capture_offender": both_error_branches_capture_offender,
        "supervise_prelaunch_uses_same_resident": prelaunch_uses_same_resident,
        "private_issuer_binds_full_resident_4tuple": issuer_binds_4tuple,
        "non_blocking_diagnostics": {
            "supervise_line45_identities_asymmetric_len2_filter": diag_identities_lacks_len2_filter,
            "supervise_unadmitted_context_passes_basename_not_nvml_full_path": diag_unadmitted_passes_basename,
        },
        "pass": (
            psutil_origin_ok
            and path_digest_ok
            and obs_self["created"] is not None
            and obs_self["full_image_path_sha256"] is not None
            and all(same_resident_cases.values())
            and write_and_flush_before_enforce
            and both_error_branches_capture_offender
            and prelaunch_uses_same_resident
            and issuer_binds_4tuple
        ),
    }


def main():
    report = {
        "schema": "wp49-recovery-readiness-checks/1",
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "reviewer": "eld-rd-reviewer",
        "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "python": sys.executable,
        "python_version": list(sys.version_info[:3]),
        "candidates": {
            "author_recovery_commit": EXPECTED_RECOVERY_COMMIT,
            "author_recovery_tree": EXPECTED_RECOVERY_TREE,
            "r4_baseline_commit": EXPECTED_R4_COMMIT,
            "r4_baseline_tree": EXPECTED_R4_TREE,
            "coordinator_supervision_commit": EXPECTED_COORD_COMMIT,
        },
        "group1_source_equivalence": run_group1_source_equivalence(),
        "group2_coordinator_and_origin": run_group2_coordinator_and_origin(),
        "group3_continuation_cpu_controls": run_group3_continuation_cpu_controls(),
        "group4_resident_identity_and_supervise": run_group4_resident_identity_and_supervise(),
    }
    report["all_groups_pass"] = all(
        report[k]["pass"]
        for k in (
            "group1_source_equivalence",
            "group2_coordinator_and_origin",
            "group3_continuation_cpu_controls",
            "group4_resident_identity_and_supervise",
        )
    )
    OUT_JSON.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "all_groups_pass": report["all_groups_pass"],
                "group1": report["group1_source_equivalence"]["pass"],
                "group2": report["group2_coordinator_and_origin"]["pass"],
                "group3": (
                    report["group3_continuation_cpu_controls"]["pass"],
                    f"{report['group3_continuation_cpu_controls']['passed_cases']}/{report['group3_continuation_cpu_controls']['total_cases']}",
                ),
                "group4": (
                    report["group4_resident_identity_and_supervise"]["pass"],
                    f"{report['group4_resident_identity_and_supervise']['same_resident_cases_passed']}/{report['group4_resident_identity_and_supervise']['same_resident_cases_total']}",
                ),
                "out_json_sha256": sha256_file(OUT_JSON),
            },
            indent=2,
        )
    )
    raise SystemExit(0 if report["all_groups_pass"] else 1)


if __name__ == "__main__":
    main()
