"""POST-RUN normalized analysis of the reviewer's own WP-0047 Stage-1a route (no launches).

eld-rd-reviewer. Inputs: the raw run directory (originals, read-only), the reviewer's frozen-plan
outputs in the aux dir (check.json from check.py, obs/ from adapt_gemini.py, intakes, admission),
the reviewer raw manifest, the coordinator's wrapper receipt, and the frozen units.json.
Author labels (results.json, unit-score.json, the author's offline rescore) are read ONLY for the
separately attributed comparison section and never feed the reviewer's verdicts.
Public output carries symbols, digests and normalized facts only: no host paths, keys or raw
environment values (SystemRoot -> @system_root, instance and object identities -> sha256).
    python -I -S -B live_analysis.py --run-dir <run> --aux <aux> --manifest <raw manifest> \
        --receipt <wrapper receipt> --roots <roots.json> --out <public json>
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roots import Roots  # noqa: E402

REV = Path(__file__).resolve().parent.parent
LEAK = re.compile(r"(?i)[A-Z]:[\\/]|\\Users\\|/Users/|" + re.escape(Path.home().name) + r"|eLedgerCare-(Speed|Q0)|Asp\.net")
CEIL = {"wall_s": 300, "preflight_hash_s": 240, "per_unit_s": 60, "job_commit_bytes": 536870912,
        "output_bytes": 33554432, "log_bytes": 4194304, "files": 128, "disk_free_initial_bytes": 2147483648,
        "disk_free_during_bytes": 1073741824}
A5_PATHEXT = {"cpu.env.os_passthrough_frozen::PATHEXT.child_env", "cpu.env.os_passthrough_frozen::PATHEXT.supervisor_env"}


def load(p):
    return json.loads(Path(p).read_bytes())


def h(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for k in ("run-dir", "aux", "manifest", "receipt", "roots", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    run, aux = Path(a.run_dir), Path(a.aux)
    roots = Roots(a.roots)
    sr = load(run / "os-passthrough-receipt.json")["os_passthrough_7"]["SystemRoot"].rstrip("\\/")

    def sysnorm(v):
        if not isinstance(v, str) or not re.search(r"[A-Za-z]:[\\/]|\\\\", v):
            return v          # not path-like (e.g. PATHEXT, OS, counts): keep the value
        low = v.lower()
        if low.startswith(sr.lower()):
            return "@system_root" + v[len(sr):].replace("\\", "/")
        rel = roots.rel(v)
        return rel if rel != "<outside-roots>" else "<external>/" + v.replace("\\", "/").rsplit("/", 1)[-1]

    units_exp = load(REV / "expectations" / "units.json")["units"]
    chk = load(aux / "check.json")
    man = load(a.manifest)
    out = {"schema": "wp47-claude-live-analysis/1", "author": "eld-rd-reviewer",
           "route": "claude decisive-01", "candidate": "r2 2dc63e2a (source fb7d5a4f)",
           "inputs": {"raw_manifest_sha256": hashlib.sha256(Path(a.manifest).read_bytes()).hexdigest(),
                      "check_json_sha256": hashlib.sha256((aux / "check.json").read_bytes()).hexdigest(),
                      "units_json_sha256": hashlib.sha256((REV / "expectations" / "units.json").read_bytes()).hexdigest(),
                      "profile_sha256": hashlib.sha256((REV / "expectations" / "profile.json").read_bytes()).hexdigest()}}
    rec = load(a.receipt)
    cap = load(run / "capacities.json")
    out["denominator"] = {"scheduled": 5, "attempted_unit_dirs": sorted(p.name for p in run.iterdir() if p.is_dir()),
                          "unattempted": [u for u in units_exp if not (run / u / "raw-commitments.json").is_file()],
                          "route_errors_json": load(run / "errors.json"), "retries": 0, "timeouts": 0,
                          "wrapper": {"launched": rec["launched"], "exit": rec["exit"], "token": rec["token"],
                                      "plan_sha256": rec["plan_sha256"], "elapsed_seconds": rec["elapsed_seconds"]}}
    # reviewer verdicts (frozen check.py on adapter obs)
    rows = {}
    for u in chk["units"]:
        uid = u["unit"]
        e = units_exp[uid]
        c, m = set(u["conflict_keys"]), set(u["missing_keys"])
        must_c, may_c = set(e["must_conflicts"]), set(e["may_conflicts"])
        rows[uid] = {"verdict": u["verdict"], "expected_verdict": e["verdict"], "status_counts": u["status_counts"],
                     "decision_obligations": u["decision_obligations"], "conflict_keys": u["conflict_keys"],
                     "missing_keys": u["missing_keys"], "first_conflict": u["first_conflict"],
                     "first_finding": u["first_finding"], "original_register_nonP": u["original_register_nonP"],
                     "record_matches_frozen": u["verdict"] == e["verdict"] and must_c <= c <= must_c | may_c and m == set(e["must_missing"]),
                     "unexpected_conflicts": sorted(c - must_c - may_c), "absent_required_conflicts": sorted(must_c - c),
                     "missing_diff": sorted(m ^ set(e["must_missing"])),
                     "obligation_status": {k: v["status"] for k, v in u["obligations"].items()}}
        # post-opening diagnostic (NOT a decision): remove only the two A5 PATHEXT atoms
        c2 = c - A5_PATHEXT
        v2 = "M" if c2 else ("U" if m else "P")
        rows[uid]["diagnostic_without_A5_PATHEXT"] = {
            "verdict": v2, "record_matches_frozen": v2 == e["verdict"] and must_c <= c2 <= must_c | may_c and m == set(e["must_missing"])}
    out["reviewer_units"] = rows
    out["reviewer_route"] = {k: chk["route"][k] for k in ("distinct_process_instances", "distinct_original_objects",
                                                          "stage1a_route_verdict")}
    out["reviewer_route"]["control_records"] = {k: v["status"] for k, v in chk["route"]["control_records"].items()}
    # A5 cause: concrete values compared (non-sensitive key; values normalized)
    adm = load(aux / "admission.json")["os7"]
    osr = load(run / "os-passthrough-receipt.json")["os_passthrough_7"]
    out["a5_os_passthrough"] = {k: {"frozen_admission": sysnorm(adm[k]["value"]), "route_recorder": sysnorm(osr.get(k)),
                                    "equal": adm[k]["value"] == osr.get(k)} for k in sorted(adm)}
    ip, iq = load(aux / "intake-pre.json"), load(aux / "intake-post.json")
    out["a5_os_passthrough_reviewer_session"] = {"intake_pre_PATHEXT": ip["os_passthrough_this_session"]["PATHEXT"],
                                                 "intake_post_PATHEXT": iq["os_passthrough_this_session"]["PATHEXT"],
                                                 "route_PATHEXT": osr.get("PATHEXT")}
    # guard / environment / startup archive per unit, from raw originals
    arch = {}
    for uid in sorted(units_exp):
        arm = run / uid
        st = load(arm / "members" / "cut1a-startup.json")
        md = load(arm / "members" / "cut1a-metadata.json") if (arm / "members" / "cut1a-metadata.json").is_file() else None
        ch = load(arm / "child-call.json")
        child_env, launch_env = st["environment"]["win32_raw_env"], ch["environment"]
        roots_mod = sorted({r["origin_root"] for r in st["modules_initial"].values()} |
                           ({r["origin_root"] for r in md["modules_post_metadata"].values()} if md else set()))
        dlls = [sysnorm(p) for p in ch.get("loaded_dll_paths", []) if p]
        arch[uid] = {
            "orig_argv": st["command"]["orig_argv"], "launch_keys": len(launch_env), "child_keys": len(child_env),
            "guard_launch": launch_env.get("SETUPTOOLS_USE_DISTUTILS"), "guard_child": child_env.get("SETUPTOOLS_USE_DISTUTILS"),
            "launcher_in_launch": "__PYVENV_LAUNCHER__" in launch_env, "launcher_in_child": "__PYVENV_LAUNCHER__" in child_env,
            "resolution": {k: st["resolution"][k] for k in ("executable", "_base_executable", "prefix", "base_prefix",
                                                            "site_loaded", "enable_user_site", "sys_path")},
            "sys_flags": st["sys_flags"], "meta_path_initial": st["meta_path_initial"],
            "path_hooks_initial": st.get("path_hooks_initial"),
            "distutils_hack_initial": "_distutils_hack" in st["modules_initial"],
            "distutils_hack_post_metadata": (md or {}).get("distutils_hack_imported"),
            "forbidden_loaded_initial_true": sorted(k for k, v in st["forbidden_loaded_initial"].items() if v),
            "forbidden_loaded_post_true": sorted(k for k, v in (md or {}).get("forbidden_loaded_post_metadata", {}).items() if v),
            "torch_imported": (md or {}).get("torch_imported"), "module_origin_roots": roots_mod,
            "modules_initial": st["modules_initial_count"], "modules_post_metadata": (md or {}).get("modules_post_metadata_count"),
            "distributions": (md or {}).get("distributions_count"), "venv_pth_files": (md or {}).get("venv_pth_files"),
            "forbidden_specs": (md or {}).get("forbidden_specs"),
            "dll_loads": len(dlls), "dll_roots": sorted({d.split("/")[0] for d in dlls}),
            "dll_basenames": sorted({d.rsplit("/", 1)[-1].lower() for d in dlls}),
            "cuda_or_torch_dll": sorted(d for d in dlls if re.search(r"(?i)(nvcuda|cudart|cublas|cudnn|c10|torch)", d))}
    out["startup_archive"] = arch
    # creation and custody evidence per unit (adapter obs, hashed identities)
    cust = {}
    for uid in sorted(units_exp):
        o = load(aux / "obs" / f"{uid}.json")
        cr = o.get("creation", {})
        cu = o.get("custody", {})
        cust[uid] = {
            "tokens": o.get("tokens"), "application": cr.get("application"), "interpreter_options":
                [x for x in cr.get("argv", [])[1:] if x.startswith("-")], "flags": cr.get("flags"), "inherit": cr.get("inherit"),
            "same_object": cr.get("same_object"), "image_sha256": cr.get("image_sha256"),
            "birth_bracket": (cr.get("ft_before", 0) <= (cr.get("returned_instance") or [0, -1])[1] <= cr.get("ft_returned", -1)),
            "suspend_count": cr.get("suspend_count"), "job": cr.get("job"), "exit_code": cr.get("exit_code"),
            "create_events": cr.get("create_events"), "debug_event_pids_distinct": len(set(cr.get("debug_event_pids", []))),
            "child_instance_sha256": h(cr.get("returned_instance")), "caller_instance_sha256": h(cr.get("caller_instance")),
            "sealed": cu.get("sealed"), "read": cu.get("read"), "present_on_disk": cu.get("present_on_disk"),
            "hmac_recomputed": cu.get("hmac_valid"),
            "members": {m: {"sha256": r.get("worker_sha256"), "chain_equal": r.get("worker_sha256") == r.get("seal_sha256") == r.get("scorer_sha256"),
                            "identity_chain_equal": r.get("worker_identity") == r.get("supervisor_identity") == r.get("scorer_identity"),
                            "identity_sha256": h(r.get("worker_identity")), "links": r.get("links"), "filesystem": r.get("filesystem"),
                            "write_probe_error": r.get("write_probe_error"), "disposition": r.get("disposition"),
                            "share": r.get("share"), "scorer_share": r.get("scorer_share")}
                        for m, r in cu.get("members", {}).items()}}
    out["creation_and_custody"] = cust
    idx = load(aux / "obs" / "adapter-index.json")
    out["reviewer_supplement"] = idx
    # resources: actual vs ceilings
    pf = load(run / "preflight.json")
    out["resources"] = {
        "wrapper_elapsed_s_independent": rec["elapsed_seconds"], "collector_elapsed_wall_s": cap["elapsed_wall_s"],
        "preflight_s": cap["preflight_s"], "unit_elapsed_s": {t["unit_id"]: t["elapsed_s"] for t in cap["unit_timings"]},
        "peak_job_commit_bytes": cap["peak_job_commit_bytes"],
        "worker_peak_job_commit_bytes": {t["unit_id"]: t["worker_peak_job_commit_bytes"] for t in cap["unit_timings"]},
        "files_reviewer_manifest": man["file_count"], "bytes_reviewer_manifest": man["total_bytes"],
        "log_bytes": cap["log_bytes"], "disk_free_initial_bytes": cap["disk_free_initial_bytes"],
        "disk_free_min_bytes": cap["disk_free_min_bytes"], "gpu_leases": 0, "cuda_dll_loads": 0 if not any(
            x["cuda_or_torch_dll"] for x in arch.values()) else "nonzero", "torch_imports": sum(bool(x["torch_imported"]) for x in arch.values()),
        "process_cpu_time": "unavailable (not recorded by the shared collector)", "ceilings": CEIL,
        "within_ceilings": {"wall": rec["elapsed_seconds"] <= CEIL["wall_s"], "preflight": cap["preflight_s"] <= CEIL["preflight_hash_s"],
                            "per_unit": all(t["elapsed_s"] <= CEIL["per_unit_s"] for t in cap["unit_timings"]),
                            "job_commit": cap["peak_job_commit_bytes"] <= CEIL["job_commit_bytes"],
                            "files": man["file_count"] <= CEIL["files"], "output": man["total_bytes"] <= CEIL["output_bytes"],
                            "logs": cap["log_bytes"] <= CEIL["log_bytes"],
                            "disk": cap["disk_free_initial_bytes"] >= CEIL["disk_free_initial_bytes"] and cap["disk_free_min_bytes"] >= CEIL["disk_free_during_bytes"]},
        "preflight_observed": {"all_static_pins_matched": pf["all_static_pins_matched"], "failed": pf["failed_static_keys"],
                               "model_18": pf["model_18_files_matched"], "wheels_32": pf["wheelhouse_32_matched"],
                               "model_revision_witness": pf["model_revision_witness"], "venv_startup_files": pf["venv_startup_files"],
                               "registry_pythonpath": pf["registry_pythonpath"]}}
    # spurious diagnostics (derived after opening)
    out["post_opening_diagnostics"] = {
        "error_files_on_clean_exit": {uid: {f: ("SystemExit: 0" in load(run / uid / f).get("error", ""))
                                            for f in ("error-worker.json", "error-supervisor.json") if (run / uid / f).is_file()}
                                      for uid in sorted(units_exp)},
        "note": "Both entries wrap `raise SystemExit(main())` in `except BaseException`, so a clean exit writes a traceback of SystemExit: 0. Diagnostic noise; no failure."}
    # author labels: separately attributed, not used above
    res = load(run / "results.json")
    resc = load(aux / "author-rescore.json")
    out["author_labels_separate"] = {
        "inline_results": {"observed_unit_verdicts": res["observed_unit_verdicts"], "route_qualified_stage1a": res["route_qualified_stage1a"],
                           "control_records": {k: v["status"] for k, v in res["control_records"].items()},
                           "unit_conflicts": {k: v.get("conflict_keys") for k, v in res["units"].items()},
                           "unit_missing": {k: v.get("missing_keys") for k, v in res["units"].items()},
                           "original_register_compatibility": {k: v.get("details", {}).get("original_register_compatibility")
                                                               for k, v in res["units"].items()}},
        "offline_rescore_equal_to_inline": resc["observed_unit_verdicts"] == res["observed_unit_verdicts"]
        and resc["route_qualified_stage1a"] == res["route_qualified_stage1a"]
        and all(resc["units"][k]["conflict_keys"] == res["units"][k]["conflict_keys"]
                and resc["units"][k]["missing_keys"] == res["units"][k]["missing_keys"] for k in res["units"])}
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    m = LEAK.search(text)
    if m:
        raise SystemExit(f"leak: {m.group(0)!r}")
    Path(a.out).write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({u: [r["verdict"], r["record_matches_frozen"], r["diagnostic_without_A5_PATHEXT"]] for u, r in rows.items()}),
          out["reviewer_route"], out["resources"]["within_ceilings"])


if __name__ == "__main__":
    main()
