"""Generate synthetic normalized observation fixtures (schema wp47-claude-obs/1).

eld-rd-reviewer. Deterministic. One standard record and one-cause perturbations; the expected
outcomes are hand-written separately in ../fixtures/expected.json before any checker run.

    python -I -S -B make_fixtures.py --profile ../expectations/profile.json --intake ../intake/static-intake.json \
        --out ../fixtures/cases
"""
import argparse
import copy
import json
from pathlib import Path

PAYLOAD = "rehearsal-payload.bin"


def T(v):
    return {"state": "present", "value": v}


def standard(p, intake, unit="u01", k=0):
    os7 = {n: T(intake["os_passthrough_this_session"][n]) for n in p["env"]["os7"]}
    path = p["env"]["path_concrete_proposal"]

    def env(spec):
        out = {}
        for name, v in spec.items():
            if name in p["env"]["os7"]:
                out[name] = os7[name]
            elif name == "PATH":
                out[name] = T(path)
            else:
                out[name] = dict(v)
        return out
    child = [200 + k, 2005 + 100 * k]
    caller = [100, 1000]
    members = {}
    for i, name in enumerate(p["custody"]["expected_members"]):
        sha = f"{i + 1}{k}".ljust(64, "c")
        members[name] = {"writer_instance": child, "disposition": "CREATE_NEW", "share": "FILE_SHARE_READ",
                         "flushed": True, "worker_identity": [7, 1000 + 10 * k + i], "worker_sha256": sha,
                         "transfer_at": 2032 + 100 * k, "writer_closed_at": 2033 + 100 * k,
                         "supervisor_identity": [7, 1000 + 10 * k + i], "supervisor_held_from": 2034 + 100 * k,
                         "supervisor_held_until": 2070 + 100 * k, "seal_sha256": sha,
                         "scorer_identity": [7, 1000 + 10 * k + i], "scorer_share": "FILE_SHARE_READ",
                         "scorer_open_at": 2061 + 100 * k, "scorer_close_at": 2062 + 100 * k, "scorer_sha256": sha,
                         "links": 1, "filesystem": "NTFS", "write_probe_error": 32}
    src = {"stage1a_supervisor.py": "1" * 64, "stage1a_worker.py": "2" * 64, "stage1a_scorer.py": "3" * 64}
    E = list(p["custody"]["expected_members"])
    return {
        "schema": "wp47-claude-obs/1", "unit": unit,
        "admission": {"reviewed_rows": ["route.design", "writer.scope", "module.coverage", "limits",
                                        "plan.static_consistency", "plan.loss_model", "plan.diagnostics"],
                      "plan_artifact_sha256": "a" * 64, "recomputed_plan_artifact_sha256": "a" * 64,
                      "source_files": dict(src), "path_value": path, "os7": copy.deepcopy(os7),
                      "control_argv_options": list(p["astar"])},
        "tokens": {r: dict(p["tokens"]) for r in ("recorder", "supervisor", "worker", "scorer")},
        "creation": {"application": "@base/python.exe",
                     "argv": ["@base/python.exe"] + p["astar"] + ["@source/stage1a_worker.py", "--unit", unit],
                     "flags": 0x08000006, "inherit": False, "caller_instance": caller,
                     "recorder_supervisor_instance": caller, "caller_tid": 7, "create_tid": 7,
                     "returned_instance": child, "event_instance": child, "worker_instance": child,
                     "same_object": True, "image_sha256": p["static_pins"]["static.python.base_exe"]["sha256"],
                     "clock": "filetime_100ns", "t_before": 2000 + 100 * k, "t_returned": 2010 + 100 * k,
                     "t_resumed": 2020 + 100 * k, "t_worker_start": 2030 + 100 * k, "t_worker_end": 2040 + 100 * k,
                     "t_exit": 2050 + 100 * k, "t_finish": 2060 + 100 * k, "suspend_count": 1,
                     "job": {"limit_flags": 0x2200, "memory_limit": 536870912, "member": True}, "exit_code": 0,
                     "debug_event_pids": [child[0]] * 3, "create_events": 1},
        "launch_env": env(p["env"]["launch_33"]), "child_env": env(p["env"]["child_32"]),
        "supervisor_env": copy.deepcopy(os7),
        "startup": {"flags": dict(p["flags18"], no_site=0) if "no_site" in p["flags18"] else dict(p["flags18"]),
                    "executable": "@venv/Scripts/python.exe", "base_executable": "@base/python.exe",
                    "orig_argv0": "@base/python.exe", "prefix": "@venv", "exec_prefix": "@venv",
                    "base_prefix": "@base", "base_exec_prefix": "@base", "sys_path": list(p["sys"]["sys_path"]),
                    "modules": {"sys": "built-in", "builtins": "built-in", "_frozen_importlib": "frozen",
                                "os": "@base/Lib/os.py", "site": "@base/Lib/site.py",
                                "encodings": "@base/Lib/encodings/__init__.py", "_ctypes": "@base/DLLs/_ctypes.pyd",
                                "json": "@base/Lib/json/__init__.py",
                                "importlib.metadata": "@base/Lib/importlib/metadata/__init__.py",
                                "__main__": "@source/stage1a_worker.py"},
                    "meta_path": list(p["sys"]["meta_path"]), "path_hooks": list(p["sys"]["path_hooks"])},
        "metadata": {"distributions": dict(p["distributions"]),
                     "find_spec": {n: {"state": "absent"} for n in p["forbidden_specs"]}},
        "preflight": {"pins": copy.deepcopy(p["static_pins"]),
                      "wheels": {w["wheel"]: {"sha256": w["sha256"], "bytes": w["bytes"]} for w in p["wheels"].values()},
                      "wheel_count": 32, "model_revisions": [p["model_revision"]],
                      "pyvenv_cfg": dict(p["pyvenv_cfg"]), "pth_inventory": copy.deepcopy(p["pth_inventory"]),
                      "customize_entries": [], "underscore_pth": [],
                      "base_site_distributions": dict(p["base_site_distributions"]),
                      "roots_manifest_sha256": p["roots_manifest_sha256"], "source_files": dict(src)},
        "custody": {"sealed": list(E), "read": list(E), "present_on_disk": list(E), "hmac_valid": True,
                    "seal": {"caller": caller, "child": child, "unit": unit, "nonce_matches": True},
                    "members": members},
        "resources": {"unit_seconds": 3.2, "peak_job_commit": 52428800, "output_bytes": 20000, "log_bytes": 1000,
                      "files": 12, "disk_free_initial": 50000000000, "disk_free_min": 49000000000, "retries": 0,
                      "gpu_leases": 0, "cuda_calls": 0},
    }


def c01(o, alone=False):
    o["unit"] = "c01"
    o["custody"]["seal"]["unit"] = "c01"
    opts = ["-I"] if alone else ["-I", "-s", "-P", "-B", "-u"]
    o["creation"]["argv"] = ["@base/python.exe"] + opts + ["@source/stage1a_worker.py", "--unit", "c01"]
    o["admission"]["control_argv_options"] = opts
    o["startup"]["flags"].update(isolated=1, ignore_environment=1, hash_randomization=1, utf8_mode=0)
    if alone:
        o["startup"]["flags"]["dont_write_bytecode"] = 0
    o["startup"]["modules"]["encodings.cp1252"] = "@base/Lib/encodings/cp1252.py"
    return o


def build(p, intake):
    S = lambda unit="u01", k=0: standard(p, intake, unit, k)
    cases = {}
    def case(name, fn, unit="u01", k=0):
        o = S(unit, k)
        r = fn(o)
        cases[name] = r if r is not None else o
    case("F00_standard", lambda o: None)
    case("F01_c01_isolated", lambda o: c01(o), "c01", 2)
    def f02(o):
        o["unit"] = "c02"; o["custody"]["seal"]["unit"] = "c02"; del o["startup"]["flags"]
    case("F02_c02_flags_omitted", f02, "c02", 3)
    def f03(o, on_disk=False):
        o["unit"] = "c03"; o["custody"]["seal"]["unit"] = "c03"
        for key in ("sealed", "read"):
            o["custody"][key].remove(PAYLOAD)
        if not on_disk:
            o["custody"]["present_on_disk"].remove(PAYLOAD)
        del o["custody"]["members"][PAYLOAD]
    case("F03_c03_member_omitted", f03, "c03", 4)
    case("F04_c03_member_unsealed_on_disk", lambda o: f03(o, True), "c03", 4)
    def f05(o):
        for side in ("launch_env", "child_env"):
            del o[side]["SETUPTOOLS_USE_DISTUTILS"]
        o["startup"]["modules"]["_distutils_hack"] = "@venv/Lib/site-packages/_distutils_hack/__init__.py"
        o["startup"]["meta_path"] = ["_distutils_hack.DistutilsMetaFinder"] + o["startup"]["meta_path"]
    case("F05_old_31_key_profile", f05)
    case("F06_extra_PYTHONPATH", lambda o: o["child_env"].update(PYTHONPATH=T("@base/Lib/site-packages")))
    def f07(o):
        o["child_env"]["PYTHONWARNINGS"] = T(""); o["launch_env"]["PYTHONWARNINGS"] = T("")
    case("F07_empty_string_not_absent", f07)
    def f08(o):
        lit = p["env"]["path_register_literal"]
        o["admission"]["path_value"] = lit; o["child_env"]["PATH"] = T(lit); o["launch_env"]["PATH"] = T(lit)
    case("F08_path_literal_template", f08)
    case("F09_stray_module_origin",
         lambda o: o["startup"]["modules"].update(yaml="@venv/Lib/site-packages/yaml/__init__.py"))
    case("F10_extra_distribution", lambda o: o["metadata"]["distributions"].update(pypdf="6.16.2"))
    case("F11_base_site_on_sys_path", lambda o: o["startup"]["sys_path"].append("@base/Lib/site-packages"))
    case("F12_caller_mismatch", lambda o: o["creation"].update(caller_instance=[101, 1000]))
    case("F13_worker_instance_mismatch", lambda o: o["creation"].update(worker_instance=[200, 2999]))
    case("F14_birth_outside_call", lambda o: o["creation"].update(t_before=2008))
    case("F15_scorer_identity_mismatch",
         lambda o: o["custody"]["members"][PAYLOAD].update(scorer_identity=[9, 999]))
    case("F16_scorer_share_write",
         lambda o: o["custody"]["members"]["cut1a-metadata.json"].update(scorer_share="FILE_SHARE_READ|FILE_SHARE_WRITE"))
    case("F17_missing_supervisor_identity",
         lambda o: o["custody"]["members"][PAYLOAD].pop("supervisor_identity") and None)
    def f18(o):
        del o["startup"]["flags"]; o["metadata"]["distributions"]["pypdf"] = "6.16.2"
    case("F18_missing_with_conflict", f18)
    case("F19_worker_elevated", lambda o: o["tokens"]["worker"].update(elevated=1))
    case("F20_non_filetime_clock", lambda o: o["creation"].update(clock="perf_counter_ns"))
    def f21(o):
        v = T("C:\\Windows\\System32\\cmd.exe")
        o["supervisor_env"]["ComSpec"] = v; o["child_env"]["ComSpec"] = dict(v); o["launch_env"]["ComSpec"] = dict(v)
    case("F21_os_passthrough_drift", f21)
    case("F22_sha_chain_mismatch",
         lambda o: o["custody"]["members"]["cut1a-startup.json"].update(scorer_sha256="f" * 64))
    case("F23_hmac_invalid", lambda o: o["custody"].update(hmac_valid=False))
    case("F24_pyvenv_cfg_digest", lambda o: o["preflight"]["pyvenv_cfg"].update(sha256="0" * 64))
    case("F25_extra_pth",
         lambda o: o["preflight"]["pth_inventory"]["@venv/Lib/site-packages"].update({"evil.pth": "e" * 64}))
    case("F26_triton_present",
         lambda o: o["metadata"]["find_spec"].update(triton=T("@venv/Lib/site-packages/triton/__init__.py")))
    case("F27_extra_meta_path_finder",
         lambda o: o["startup"]["meta_path"].append("__editable___x_finder._EditableFinder"))
    case("F28_unknown_module_origin", lambda o: o["startup"]["modules"].update(_testmod=None))
    case("F29_c01_I_alone", lambda o: c01(o, alone=True), "c01", 2)
    case("F30_duplicate_sealed_key", lambda o: o["custody"]["sealed"].append("cut1a-startup.json"))
    case("F31_admission_missing", lambda o: o.pop("admission") and None)
    # route-level sets
    routes = {
        "R1_all_expected": {"u01": S("u01", 0), "u02": S("u02", 1), "c01": cases["F01_c01_isolated"],
                            "c02": cases["F02_c02_flags_omitted"], "c03": cases["F03_c03_member_omitted"]},
    }
    r2 = copy.deepcopy(routes["R1_all_expected"])
    r2["u02"]["creation"].update(returned_instance=r2["u01"]["creation"]["returned_instance"],
                                 event_instance=r2["u01"]["creation"]["returned_instance"],
                                 worker_instance=r2["u01"]["creation"]["returned_instance"])
    r2["u02"]["custody"]["seal"]["child"] = r2["u01"]["creation"]["returned_instance"]
    for m in r2["u02"]["custody"]["members"].values():
        m["writer_instance"] = r2["u01"]["creation"]["returned_instance"]
    routes["R2_reused_instance"] = r2
    r3 = copy.deepcopy(routes["R1_all_expected"])
    r3["c01"] = cases["F29_c01_I_alone"]
    routes["R3_c01_wrong_argv"] = r3
    r4 = copy.deepcopy(routes["R1_all_expected"])
    del r4["c03"]
    routes["R4_c03_unattempted"] = r4
    return cases, routes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--intake", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    p = json.loads(Path(a.profile).read_bytes())
    intake = json.loads(Path(a.intake).read_bytes())
    cases, routes = build(p, intake)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    for name, o in cases.items():
        (out / f"{name}.json").write_text(json.dumps(o, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    for rname, units in routes.items():
        d = out / rname
        d.mkdir()
        for uid, o in units.items():
            (d / f"{uid}.json").write_text(json.dumps(o, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(len(cases), "cases;", len(routes), "routes")


if __name__ == "__main__":
    main()
