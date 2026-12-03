"""POST-EXPOSURE synthetic raw Stage-1a runs in the r2 (fb7d5a4f / 2dc63e2a) file formats.

eld-rd-reviewer. Written after reading r2; not blind. raw_fixtures.py (v1 formats) is unchanged.
No process is launched and nothing under Q0 is written; stdlib files are only read and hashed.

Variants (one cause each, applied to u01 unless stated):
  r2_repaired          the five units as r2 should record them
  r2_wrongcause        c01 also carries PYTHONPATH; c03 omits cut1a-metadata.json instead of the payload
  r2_old_profile_u01   u01 without SETUPTOOLS_USE_DISTUTILS and with _distutils_hack loaded
  r2_birth_outside     u01 worker edge: call_filetime later than the child birth
  r2_suspend0          u01 worker edge: resume_previous_suspend_count 0
  r2_probe0            u01 scorer write probe on rehearsal-payload.bin returned 0 (opened)
  r2_extra_hook        u01 path_hooks_initial carries a third hook
  r2_no_release        u01 supervisor-release.json absent
  r2_late_scorer_read  u01 scorer read of cut1a-startup.json closes after the supervisor released its views

    python -I -S -B raw_fixtures_r2.py --roots <roots.json> --export <dir> --source-rel <rel> --variant <v> --out <new dir>
"""
import argparse
import hashlib
import hmac
import json
import os
import secrets
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from roots import Roots  # noqa: E402
from raw_fixtures import (OS7, SUBS, MEMBERS, STD_FLAGS, META_OK, HOOKS_OK, FILES0, FILES1,  # noqa: E402
                          canonical, dump, sha, mod_records)

VARIANTS = ["r2_repaired", "r2_wrongcause", "r2_old_profile_u01", "r2_birth_outside", "r2_suspend0", "r2_probe0",
            "r2_extra_hook", "r2_no_release", "r2_late_scorer_read"]


def build(a):
    r = Roots(a.roots)
    src = Path(a.export) / a.source_rel
    schema = json.loads((src / "expected-live-schema.json").read_bytes())
    manifest = json.loads((src / "source-manifest.json").read_bytes())
    pins = schema["static_pins"]
    base = Path(r.map["@base"]).resolve()
    base_exe = base / "python.exe"
    venv = Path(r.map["@venv"]).resolve()
    run = Path(a.out).resolve()
    run.mkdir(exist_ok=False)
    v = a.variant
    osv = {k: os.environ.get(k) for k in OS7}
    sr = osv["SystemRoot"].rstrip("\\/")
    path_val = f"{sr}\\System32;{sr}"
    dump(run / "os-passthrough-receipt.json", {"schema": "wp0047-stage1a-os-passthrough-private/1",
                                               "os_passthrough_7": osv, "expanded_stage1a_path": path_val})
    guarded = {f: m["sha256"] for f, m in manifest["files"].items()}
    dump(run / "preflight.json", {"schema": "wp0047-stage1a-preflight/2", "all_static_pins_matched": True,
                                  "failed_static_keys": [], "roots_manifest_sha256": r.digest,
                                  "guarded_sources": guarded, "elapsed_s": 9.5,
                                  "pinned_model_revision": pins["pinned_model_revision"],
                                  "model_revision_witness": {"metadata_files": 18,
                                                             "distinct_revisions": [pins["pinned_model_revision"]],
                                                             "matches_pin": True}})
    P1 = [1000, 133900000000000000]
    token = {"integrity_rid": 8192, "elevated": 0, "effective_admin": False}
    specs = [("u01", ["-s", "-P", "-B", "-u"], True, []), ("u02", ["-s", "-P", "-B", "-u"], True, []),
             ("c01", ["-I", "-s", "-P", "-B", "-u"], True, []), ("c02", ["-s", "-P", "-B", "-u"], False, []),
             ("c03", ["-s", "-P", "-B", "-u"], True, ["rehearsal-payload.bin"])]
    timings = []
    for k, (uid, flags, cap_flags, omit) in enumerate(specs):
        if v == "r2_wrongcause" and uid == "c03":
            omit = ["cut1a-metadata.json"]
        hit = uid == "u01"
        arm = run / uid
        arm.mkdir()
        (arm / "members").mkdir()
        for s in SUBS:
            (arm / s).mkdir()
        b = 10_000_000 * (k + 1)
        ft0 = 133900000000000000 + 100_000_000 * (k + 1)
        F = lambda q: ft0 + (q - b)            # one consistent mapping QPC -> FILETIME per unit
        P2 = [2000 + k, F(b + 5)]
        P3 = [3000 + k, F(b + 205)]
        child = {kk: vv for kk, vv in osv.items() if vv is not None}
        child.update({"PATH": path_val, "TEMP": str(arm / "tmp"), "TMP": str(arm / "tmp"), "HOME": str(arm / "home"),
                      "USERPROFILE": str(arm / "home"), "HF_HOME": str(arm / "hf"), "HF_MODULES_CACHE": str(arm / "modules"),
                      "CUDA_CACHE_PATH": str(arm / "cuda"), "TORCH_HOME": str(arm / "torch"),
                      "TORCHINDUCTOR_CACHE_DIR": str(arm / "inductor"), "XDG_CACHE_HOME": str(arm / "xdg"),
                      "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "HF_HUB_DISABLE_TELEMETRY": "1",
                      "HF_HUB_DISABLE_XET": "1", "PIP_NO_INDEX": "1", "CUDA_DEVICE_ORDER": "PCI_BUS_ID",
                      "CUDA_VISIBLE_DEVICES": "", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1",
                      "PYTHONHASHSEED": "0", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1",
                      "SETUPTOOLS_USE_DISTUTILS": "stdlib"})
        if v == "r2_old_profile_u01" and hit:
            del child["SETUPTOOLS_USE_DISTUTILS"]
        if v == "r2_wrongcause" and uid == "c01":
            child["PYTHONPATH"] = str(base / "Lib" / "site-packages")
        launch = dict(child, __PYVENV_LAUNCHER__=str(venv / "Scripts" / "python.exe"))
        payload_hex = hashlib.sha256(f"wp0047-stage1a-inert-payload-{uid}".encode("ascii")).hexdigest()[:32]
        dump(arm / "unit-request.json", {"schema": "wp0047-stage1a-unit-request/2", "unit_id": uid, "worker_flags": flags,
                                         "capture_sys_flags": cap_flags, "omit_members": omit, "expected_members": MEMBERS,
                                         "payload_hex": payload_hex, "run_root": str(run), "roots": r.map})
        fl = dict(STD_FLAGS)
        if uid == "c01":
            fl.update(isolated=1, ignore_environment=1, hash_randomization=1, utf8_mode=0)
        meta_names = list(META_OK)
        extra0 = None
        if v == "r2_old_profile_u01" and hit:
            dh = venv / "Lib" / "site-packages" / "_distutils_hack" / "__init__.py"
            extra0 = {"_distutils_hack": {"origin_kind": "file", "origin_root": "@venv/Lib/site-packages",
                                          "path": "@venv/Lib/site-packages/_distutils_hack/__init__.py",
                                          "sha256": sha(dh), "bytes": dh.stat().st_size}}
            meta_names = ["_distutils_hack.DistutilsMetaFinder"] + meta_names
        hooks = list(HOOKS_OK) + (["sneaky.hook"] if v == "r2_extra_hook" and hit else [])
        m0 = mod_records(base, src, FILES0, extra=extra0)
        m1 = mod_records(base, src, {**FILES0, **FILES1}, alias=True, extra=extra0)
        upper = {kk.upper(): vv for kk, vv in child.items()}
        forb = ["_distutils_hack", "PIL", "distutils", "numpy", "psutil", "pypdfium2", "safetensors", "setuptools",
                "sitecustomize", "tokenizers", "torch", "torchvision", "transformers", "usercustomize"]
        startup = {"schema": "wp0047-stage1a-cut1a-startup/2", "unit_id": uid, "startup_cut_ns": b + 300,
                   "startup_cut_ft": F(b + 300), "worker_instance": P3, "token": token, "python_version_info": [3, 12, 10],
                   "command": {"cwd": "@arm", "argv": ["@source/stage1a_worker.py"],
                               "orig_argv": ["@base/python.exe"] + flags + ["@source/stage1a_worker.py"],
                               "script_path": "@source/stage1a_worker.py",
                               "script_sha256": manifest["files"]["stage1a_worker.py"]["sha256"]},
                   "resolution": {"executable": "@venv/Scripts/python.exe", "_base_executable": "@base/python.exe",
                                  "prefix": "@venv", "exec_prefix": "@venv", "base_prefix": "@base",
                                  "base_exec_prefix": "@base", "sys_path": schema["expected_sys_path_6"],
                                  "site_loaded": True, "enable_user_site": False},
                   "sys_flags": {"state": "present", "values": fl} if cap_flags else {"state": "unobserved"},
                   "environment": {"os_environ_upper_keys": sorted(upper), "os_environ_count": len(upper),
                                   "os_environ_raw": dict(sorted(upper.items())), "win32_raw_keys": sorted(child),
                                   "win32_raw_count": len(child), "win32_raw_env": dict(sorted(child.items()))},
                   "meta_path_initial": meta_names, "path_hooks_initial": hooks, "modules_initial_count": len(m0),
                   "modules_initial": m0,
                   "forbidden_loaded_initial": {x: (x == "_distutils_hack" and extra0 is not None) for x in forb},
                   "startup_record_cut_ns": b + 310, "startup_record_cut_ft": F(b + 310)}
        dists = {n: {"name": n, "normalized_name": n, "version": ver,
                     "origin": f"@venv/Lib/site-packages/{n}-{ver}.dist-info", "origin_root": "@venv/Lib/site-packages"}
                 for n, ver in pins["closed_33_distributions_pep503"].items()}
        cfg = pins["pyvenv_cfg"]
        meta = {"schema": "wp0047-stage1a-cut1a-metadata/2", "unit_id": uid, "metadata_cut_ns": b + 350,
                "metadata_cut_ft": F(b + 350), "distributions_count": len(dists), "distributions": dists,
                "duplicate_distributions": [],
                "forbidden_specs": {n: {"state": "absent", "origin": None} for n in ("flash_attn", "triton", "xformers")},
                "customize_specs": {n: {"state": "absent", "origin": None} for n in ("sitecustomize", "usercustomize")},
                "runtime_files_5": {rel: {"state": "present", "sha256": s, "bytes": 1} for rel, s in pins["runtime_5_sha256"].items()},
                "pyvenv_cfg": {"state": "present", "sha256": cfg["sha256"], "bytes": cfg["bytes"],
                               "include_system_site_packages": "false", "version": "3.12.10"},
                "venv_pth_files": pins["venv_pth_inventory"], "base_pth_files": {},
                "base_site_packages_dists": pins["base_site_packages_dists"], "meta_path_post_metadata": meta_names,
                "path_hooks_post_metadata": hooks, "modules_post_metadata_count": len(m1), "modules_post_metadata": m1,
                "forbidden_loaded_post_metadata": dict(startup["forbidden_loaded_initial"]), "torch_imported": False,
                "distutils_hack_imported": extra0 is not None}
        payloads = {"cut1a-startup.json": (json.dumps(startup, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode(),
                    "cut1a-metadata.json": (json.dumps(meta, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode(),
                    "rehearsal-payload.bin": bytes.fromhex(payload_hex)}
        wmembers, smembers, rmembers, views, hmembers, fresh, guards, probes = {}, {}, {}, {}, {}, {}, {}, {}
        written = [m for m in MEMBERS if m not in omit]
        released = b + 1400
        for i, m in enumerate(written):
            data = payloads[m]
            (arm / "members" / m).write_bytes(data)
            obj = [22, 100 * k + i]
            t = b + 400 + 50 * i
            d = hashlib.sha256(data).hexdigest()
            wm = {"writer_handle": 0x200 + i, "view_handle": 0x300 + i, "created_object": obj, "view_object": obj,
                  "n_links": 1, "size": len(data), "sha256": d, "flushed": True, "requested_access": 0xC0000000, "share": 1,
                  "disposition": 1, "duplicated_access": 0x80000000, "view_share_mode": 1,
                  "handoff_mechanism": "ReOpenFile_two_step_readonly_exclusive", "inherit": False}
            for j, name in enumerate(("start", "created", "written", "bridge_opened", "closed", "duplicated", "bridge_closed")):
                wm[name + "_ns"], wm[name + "_ft"] = t + j, F(t + j)
            wmembers[m] = wm
            smembers[m] = {"view_handle": 0x400 + i, "object": obj, "n_links": 1, "desired": 0x80000000,
                           "pulled_ns": b + 800 + i, "pulled_ft": F(b + 800 + i)}
            views[m] = {"view_handle": 0x400 + i, "object": obj, "n_links": 1}
            rmembers[m] = {"object": obj, "n_links": 1, "size": len(data), "sha256": d, "filesystem": "NTFS",
                           "write_probe_error": 32}
            hmembers[m] = {"view_handle": 0x500 + i, "object": obj, "n_links": 1, "desired": 0x80000000,
                           "pulled_ns": b + 1100 + i, "pulled_ft": F(b + 1100 + i)}
            o_ns, c_ns = b + 1200 + 2 * i, b + 1201 + 2 * i
            if v == "r2_late_scorer_read" and hit and m == "cut1a-startup.json":
                c_ns = released + 20          # read closes after the supervisor's release
            fresh[m] = {"object": obj, "n_links": 1, "file_size": len(data), "filesystem": "NTFS", "share_mode": 1,
                        "requested_access": 0x80000000, "size": len(data), "sha256": d, "eof": True,
                        "open_ns": o_ns, "close_ns": c_ns, "open_ft": F(o_ns), "close_ft": F(c_ns), "at": c_ns}
            guards[m] = {"object": obj, "n_links": 1, "at": b + 1300 + i, "at_ft": F(b + 1300 + i)}
            err = 0 if (v == "r2_probe0" and hit and m == "rehearsal-payload.bin") else 32
            probes[m] = {"error": err, "requested_access": 0x40000000, "share": 7, "at": b + 1250 + i, "at_ft": F(b + 1250 + i)}
        dump(arm / "worker.json", {"schema": "wp0047-stage1a-worker-handoff/2", "unit_id": uid, "instance": P3, "token": token,
                                   "startup_cut_ns": b + 300, "startup_cut_ft": F(b + 300),
                                   "written_member_keys": sorted(wmembers), "members": wmembers,
                                   "published_ns": b + 700, "published_ft": F(b + 700)})
        dump(arm / "supervisor-held.json", {"schema": "wp0047-stage1a-supervisor-held/2", "from_instance": P3,
                                            "pulled_ns": b + 810, "pulled_ft": F(b + 810), "members": smembers})
        receipt = {"schema": "wp0047-stage1a-inventory-receipt/2", "unit_id": uid, "nonce": secrets.token_hex(16),
                   "supervisor_instance": P2, "worker_instance": P3, "sealed_keys": sorted(rmembers), "members": rmembers}
        key = secrets.token_bytes(32)
        (arm / "key.bin").write_bytes(key)
        dump(arm / "supervisor.json", {"schema": "wp0047-stage1a-supervisor-handoff/2", "unit_id": uid, "instance": P2,
                                       "token": token, "supervisor_os_7": osv,
                                       "snapshot": {"startup_cut_ns": b + 100, "startup_cut_ft": F(b + 100), "isolated": 1,
                                                    "no_site": 1, "dont_write_bytecode": 1, "site_loaded": False},
                                       "views": views, "receipt": receipt,
                                       "mac": hmac.digest(key, canonical(receipt), "sha256").hex(),
                                       "signed_ns": b + 1000, "signed_ft": F(b + 1000)})
        dump(arm / "scorer-held.json", {"schema": "wp0047-stage1a-scorer-held/2", "from_instance": P2,
                                        "pulled_ns": b + 1110, "pulled_ft": F(b + 1110), "members": hmembers})
        if not (v == "r2_no_release" and hit):
            dump(arm / "supervisor-release.json", {"schema": "wp0047-stage1a-supervisor-release/1", "unit_id": uid,
                                                   "released_ns": released, "released_ft": F(released),
                                                   "closed_after_ns": released + 5, "closed_after_ft": F(released + 5)})

        def trace(t0, caller, argv, env, ret_inst, pid, tid, exit_q):
            img = {"event_instance": ret_inst, "returned_same_object": True, "image_path": str(base_exe), "member": True,
                   "event_tid": tid, "event_pid": pid, "event_file": 0x10, "event_process": 0x14, "event_thread": 0x18,
                   "at": t0 + 40, "at_ft": F(t0 + 40), "object": [11, 999], "n_links": 1, "sha256": pins["base_python_sha256"]}
            return {"clock": "filetime_100ns", "policy": 0x2200, "job_commit_limit_bytes": 536870912, "argv": argv,
                    "cwd": str(arm), "environment": env, "flags": 0x08000006, "inherit_handles": False, "caller": caller,
                    "caller_tid": 7000 + k, "command_line": " ".join(argv), "application": str(base_exe),
                    "call_filetime": F(t0), "call_ft_coarse": F(t0), "call_ft_precise": F(t0) + 1, "call": t0,
                    "loaded_dll_paths": [], "exceptions": [{"code": 0x80000003, "at": t0 + 45}],
                    "debug_event_pids": [pid] * 4, "create_events": 1, "returned": t0 + 10,
                    "returned_filetime": F(t0 + 10), "returned_ft_precise": F(t0 + 10), "returned_ft_coarse": F(t0 + 9),
                    "handle": 0x100, "child_tid": tid, "child_pid": pid, "returned_instance": ret_inst, "caller_after": caller,
                    "caller_tid_after": 7000 + k, "assigned": t0 + 20, "assigned_ft": F(t0 + 20),
                    "resume_previous_suspend_count": 1, "suspend_count": 1, "resumed": t0 + 30, "resumed_ft": F(t0 + 30),
                    "events": [[3, pid, tid, t0 + 40], [6, pid, tid, t0 + 42], [1, pid, tid, t0 + 45], [5, pid, tid, exit_q]],
                    "image": img, "creation_continue": t0 + 50, "creation_continue_ft": F(t0 + 50),
                    "exit": [0, exit_q], "exit_ft": F(exit_q), "job_total_processes": 1,
                    "peak_process_commit_bytes": 30 << 20, "peak_job_commit_bytes": 40 << 20,
                    "finish_ns": exit_q + 5, "finish_ft": F(exit_q + 5)}
        ch = trace(b + 200, P2, [str(base_exe)] + flags + [str(src / "stage1a_worker.py")], launch, P3, 3000 + k, 9000 + k, b + 900)
        if v == "r2_birth_outside" and hit:
            ch["call_filetime"] = P3[1] + 1
        if v == "r2_suspend0" and hit:
            ch["resume_previous_suspend_count"] = ch["suspend_count"] = 0
        sup_env = {kk: vv for kk, vv in osv.items() if vv is not None}
        sup_env.update(PATH=path_val, TEMP=str(arm / "tmp"), TMP=str(arm / "tmp"), PYTHONDONTWRITEBYTECODE="1")
        ou = trace(b, P1, [str(base_exe), "-I", "-S", "-B", str(src / "stage1a_supervisor.py"), "_unit_supervisor"],
                   sup_env, P2, 2000 + k, 8000 + k, b + 1500)
        dump(arm / "child-call.json", ch)
        dump(arm / "supervisor-call.json", ou)
        sc = {"schema": "wp0047-stage1a-scorer-capture/3", "unit_id": uid, "initial_image_object": [11, 999],
              "script_hashes": guarded, "outer_token": token,
              "worker_loaded_dlls_normalized": ["@base/python312.dll", "@system_root/System32/KERNEL32.DLL",
                                                "@base/DLLs/_ctypes.pyd"],
              "authentic": True, "verified_ns": b + 1150, "verified_ft": F(b + 1150), "read_keys": sorted(fresh),
              "fresh_reads": fresh, "write_probes": probes, "end_guards": guards}
        dump(arm / "scorer.json", sc)
        comm = {p.relative_to(arm).as_posix(): sha(p) for p in sorted(arm.rglob("*")) if p.is_file()}
        dump(arm / "raw-commitments.json", comm)
        timings.append({"unit_id": uid, "elapsed_s": 4.0 + k / 10})
    dump(run / "capacities.json", {"schema": "wp0047-stage1a-capacities/3", "unit_timings": timings,
                                   "output_bytes_before_cap": 2_000_000, "log_bytes": 2000,
                                   "files_final_including_cap_and_commitments": 90,
                                   "disk_free_initial_bytes": 41 << 30, "disk_free_min_bytes": 40 << 30,
                                   "disk_free_end_bytes": 40 << 30})
    print(json.dumps({"variant": v}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", required=True)
    ap.add_argument("--export", required=True)
    ap.add_argument("--source-rel", required=True)
    ap.add_argument("--variant", required=True, choices=VARIANTS)
    ap.add_argument("--out", required=True)
    build(ap.parse_args())


if __name__ == "__main__":
    main()
