"""Verification of prior phase receipts that admit later phases (stdlib only; CPU-testable).

A receipt is admitted only from a completed supervised run directory:
  * RUN/plan.json canonical digest == RUN/supervisor.json plan_sha256; supervisor exit 0, no stop reason;
  * RUN/worker.json status 'finished'; plan phase is the expected phase;
  * plan candidate_tree is an admitted source tree for that receipt kind (below);
  * the receipt's actual gate/check contents are all true (exact expected key set);
  * kind-specific bindings (selected checkpoint file and digest, checkpoint of a depth qualification).
The plan binds each admitted receipt's file digest, its run plan digest and the source commit; the worker
re-hashes the files before use.

Source trees. Stock qualification (qualify-stock-01) and the conventional fit (fit-01) ran on the
operational candidate c016e92c (tree 76ac5eaf). Their code paths for the stock reader, sidecar and fit are
unchanged in substance by this successor (stock reader untouched; sidecar.tensor_sha is the coordinator's
c016 BF16 byte fix); they stay admissible from that exact tree. Depth qualifications must come from the
current candidate tree, because the controller changed in this successor.
"""
import json
from pathlib import Path

from common import canon, read_json, sha256_bytes, sha256_file

C016 = {"commit": "c016e92c01eecfb17d5fbe5808b7c34591bdae66", "tree": "76ac5eaf5ab034eaad7660f1f9b25ac408dc05c1"}
STOCK_GATES = ("G1_stock_repeatable", "G2_theta0_sidecar_output_equal", "G3_tf_replay_exact_observed_eos",
               "G4_theta0_logits_identical")
FIT_CHECKS = ("base_params_no_grad", "lm_head_unchanged", "positive_gradient_update1", "reload_checksums",
              "retained_change", "theta0_logits_identical")
DEPTH_GATES = ("D0_observer_neutral_nonvacuous", "D1_duplicate_whole_output", "D2_committed_state_position_matched",
               "D3_branch_equal_nonvacuous", "D4_entry_alias_calls_increment", "D5_selector_fired_all_arms",
               "D6_deciding_win_is_chosen", "D7_repeat_completed")
KINDS = {
    "stock_qual": {"phase": "qualify-stock", "file": "qualify-stock.json", "trees": "c016-or-current"},
    "fit_receipt": {"phase": "fit", "file": "fit.json", "trees": "c016-or-current"},
    "depth_qual": {"phase": "qualify-depth", "file": "qualify-depth.json", "trees": "current"},
    "fitted_depth_qual": {"phase": "qualify-fitted-depth", "file": "qualify-fitted-depth.json", "trees": "current"},
}


class ReceiptError(ValueError):
    pass


def _need(cond, why):
    if not cond:
        raise ReceiptError(why)


def run_identity(run, phase):
    """Completed supervised run: returns (plan, plan_sha256)."""
    for name in ("plan.json", "supervisor.json", "worker.json"):
        _need((run / name).is_file(), f"{run.name}: {name} absent")
    plan, sup, wrk = read_json(run / "plan.json"), read_json(run / "supervisor.json"), read_json(run / "worker.json")
    psha = sha256_bytes(canon(plan))
    _need(plan.get("phase") == phase, f"{run.name}: phase {plan.get('phase')} != {phase}")
    _need(sup.get("plan_sha256") == psha, f"{run.name}: plan digest differs from supervisor receipt")
    _need(sup.get("exit_code") == 0 and sup.get("stop_reason") is None, f"{run.name}: supervisor did not finish cleanly")
    _need(wrk.get("status") == "finished", f"{run.name}: worker status {wrk.get('status')}")
    return plan, psha


def inspect(kind, path, current_tree, fitted_sha256=None):
    spec = KINDS[kind]
    path = Path(path).resolve()
    _need(path.name == spec["file"] and path.is_file(), f"{kind}: expected an existing {spec['file']}")
    plan, psha = run_identity(path.parent, spec["phase"])
    tree = plan.get("candidate_tree")
    allowed = {current_tree} | ({C016["tree"]} if spec["trees"] == "c016-or-current" else set())
    _need(tree in allowed, f"{kind}: source tree {tree} not admitted for this receipt")
    body = read_json(path)
    out = {"kind": kind, "path": str(path), "sha256": sha256_file(path), "run": str(path.parent),
           "run_plan_sha256": psha, "candidate_tree": tree,
           "source_commit": C016["commit"] if tree == C016["tree"] else "current candidate"}
    if kind == "stock_qual":
        g = body.get("gates") or {}
        _need(tuple(sorted(g)) == tuple(sorted(STOCK_GATES)) and all(v is True for v in g.values()),
              "stock qualification gates not all true")
        out["gates"] = g
    elif kind == "fit_receipt":
        c = body.get("checks") or {}
        _need(tuple(sorted(c)) == tuple(sorted(FIT_CHECKS)) and all(v is True for v in c.values()),
              "fit implementation checks not all true")
        sel = body.get("selected") or {}
        _need(fitted_sha256 is not None and sel.get("sha256") == fitted_sha256, "selected checkpoint digest differs")
        sp = Path(sel.get("path", ""))
        _need(sp.is_file() and sp.resolve().parent == path.parent and sha256_file(sp) == fitted_sha256,
              "selected checkpoint file absent or altered")
        out["selected"] = {"k": sel.get("k"), "path": str(sp.resolve()), "sha256": fitted_sha256, "rule": sel.get("rule")}
        out["checks"] = c
    else:
        g = body.get("gates") or {}
        _need(tuple(sorted(g)) == tuple(sorted(DEPTH_GATES)) and all(v is True for v in g.values()),
              f"{kind}: depth gates not all true")
        if kind == "depth_qual":
            _need(body.get("checkpoint") == "theta0-stock", "depth qualification checkpoint")
        else:
            _need(body.get("checkpoint") == "fitted" and fitted_sha256 is not None and
                  body.get("checkpoint_sha256") == fitted_sha256, "fitted depth qualification checkpoint")
        out["gates"] = g
    return out


def recheck(bound):
    """Worker-side: every bound receipt file is byte-identical to the planned one."""
    for key, rec in (bound or {}).items():
        if sha256_file(rec["path"]) != rec["sha256"]:
            raise ReceiptError("receipt changed since plan: " + key)
        if rec.get("selected") and sha256_file(rec["selected"]["path"]) != rec["selected"]["sha256"]:
            raise ReceiptError("selected checkpoint changed since plan")


def freeze_receipt(path):
    """Coordinator prediction-freeze receipt (freeze_predictions.py): digests only; never raw outputs."""
    body = read_json(path)
    _need(isinstance(body, dict) and isinstance(body.get("stream_sha256"), str) and len(body["stream_sha256"]) == 64
          and isinstance(body.get("lines"), int) and body["lines"] > 0, "prior freeze receipt malformed")
    return {"path": str(Path(path).resolve()), "sha256": sha256_file(path), "stream_sha256": body["stream_sha256"],
            "lines": body["lines"]}


def dumps(obj):
    return json.dumps(obj, indent=1, sort_keys=True)
