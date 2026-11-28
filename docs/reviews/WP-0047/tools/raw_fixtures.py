"""POST-EXPOSURE synthetic raw Stage-1a run directories in the observer author's file formats.

eld-rd-reviewer. Constructed from reading the frozen candidate d643007c (disclosed; not blind). The
files mimic what stage1a_supervisor/worker would write for an inert run, so that the author's
normal entry `stage1a_scorer.py score-run` and the reviewer's adapter+check.py can be compared on
identical inputs before any live unit. No process is launched; nothing under Q0 is written.
Stdlib files under @base/Lib are only read and hashed, so the module re-hash can be verified.

Variants:
  as_frozen        what d643007c would record: meta_path via type(f) ('builtins.type' x3), and no
                   R2-R5 witness fields
  repaired         correct meta_path names plus the R2-R5 fields proposed in the pre-run review
  wrongcause       repaired, but c01 also carries an extra PYTHONPATH and c03 omits the wrong member
  old_profile_u01  repaired, but u01 starts without SETUPTOOLS_USE_DISTUTILS and _distutils_hack loaded

    python -I -S -B raw_fixtures.py --roots <private roots.json> --export <dir> --variant <v> --out <new run dir>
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

OS7 = ["ComSpec", "NUMBER_OF_PROCESSORS", "OS", "PATHEXT", "PROCESSOR_ARCHITECTURE", "SystemRoot", "windir"]
SUBS = ("tmp", "home", "hf", "modules", "cuda", "torch", "inductor", "xdg")
MEMBERS = ["cut1a-metadata.json", "cut1a-startup.json", "rehearsal-payload.bin"]
STD_FLAGS = {"bytes_warning": 0, "debug": 0, "dev_mode": False, "dont_write_bytecode": 1, "hash_randomization": 0,
             "ignore_environment": 0, "inspect": 0, "int_max_str_digits": 4300, "interactive": 0, "isolated": 0,
             "no_site": 0, "no_user_site": 1, "optimize": 0, "quiet": 0, "safe_path": True, "utf8_mode": 1,
             "verbose": 0, "warn_default_encoding": 0}
META_OK = ["_frozen_importlib.BuiltinImporter", "_frozen_importlib.FrozenImporter", "_frozen_importlib_external.PathFinder"]
HOOKS_OK = ["zipimport.zipimporter", "_frozen_importlib_external.FileFinder.path_hook.<locals>.path_hook_for_FileFinder"]
BUILTIN = ["sys", "builtins", "_imp", "_thread", "_warnings", "_weakref", "nt", "_io", "marshal", "winreg", "time",
           "_codecs", "_abc", "_stat", "_signal"]
FROZEN = ["_frozen_importlib", "_frozen_importlib_external", "zipimport"]
FILES0 = {"os": "os.py", "site": "site.py", "stat": "stat.py", "codecs": "codecs.py", "io": "io.py", "abc": "abc.py",
          "_collections_abc": "_collections_abc.py", "ntpath": "ntpath.py", "genericpath": "genericpath.py",
          "_sitebuiltins": "_sitebuiltins.py", "encodings": "encodings/__init__.py",
          "encodings.aliases": "encodings/aliases.py", "encodings.utf_8": "encodings/utf_8.py"}
FILES1 = {"json": "json/__init__.py", "hashlib": "hashlib.py", "ctypes": "ctypes/__init__.py",
          "importlib.metadata": "importlib/metadata/__init__.py", "typing": "typing.py",
          "email": "email/__init__.py", "zipfile": "zipfile/__init__.py", "csv": "csv.py", "re": "re/__init__.py",
          "pathlib": "pathlib.py"}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def dump(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n",
                       encoding="utf-8", newline="\n")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def mod_records(base, source_dir, names, alias=False, extra=None):
    recs = {}
    for n in BUILTIN:
        recs[n] = {"origin_kind": "built-in", "origin_root": "built-in"}
    for n in FROZEN:
        recs[n] = {"origin_kind": "frozen", "origin_root": "frozen"}
    for n, rel in names.items():
        p = base / "Lib" / rel
        if p.is_file():
            recs[n] = {"origin_kind": "file", "origin_root": "@base/Lib", "path": f"@base/Lib/{rel}",
                       "sha256": sha(p), "bytes": p.stat().st_size}
    w = source_dir / "stage1a_worker.py"
    recs["__main__"] = {"origin_kind": "file", "origin_root": "@source", "path": "@source/stage1a_worker.py",
                        "sha256": sha(w), "bytes": w.stat().st_size}
    if alias:
        for n in ("typing.io", "typing.re"):
            recs[n] = {"origin_kind": "stdlib_synthetic_alias", "origin_root": "stdlib_synthetic_alias:@base/Lib",
                       "parent_path": "@base/Lib/typing.py"}
    if extra:
        recs.update(extra)
    return recs


def build(a):
    r = Roots(a.roots)
    src = Path(a.export) / "docs" / "research" / "WP-0047"
    schema = json.loads((src / "expected-live-schema.json").read_bytes())
    manifest = json.loads((src / "source-manifest.json").read_bytes())
    pins = schema["static_pins"]
    base = Path(r.map["@base"]).resolve()
    base_exe = base / "python.exe"
    venv = Path(r.map["@venv"]).resolve()
    run = Path(a.out).resolve()
    run.mkdir(exist_ok=False)
    v = a.variant
    repaired = v != "as_frozen"
    osv = {k: os.environ.get(k) for k in OS7}
    sr = osv["SystemRoot"].rstrip("\\/")
    path_val = f"{sr}\\System32;{sr}"
    dump(run / "os-passthrough-receipt.json", {"schema": "wp0047-stage1a-os-passthrough-private/1",
                                               "os_passthrough_7": osv, "expanded_stage1a_path": path_val})
    guarded = {f: m["sha256"] for f, m in manifest["files"].items()}
    dump(run / "preflight.json", {"schema": "wp0047-stage1a-preflight/1", "all_static_pins_matched": True,
                                  "failed_static_keys": [], "roots_manifest_sha256": r.digest,
                                  "guarded_sources": guarded, "elapsed_s": 9.5})
    P1 = [1000, 133900000000000000]
    token = {"integrity_rid": 8192, "elevated": 0, "effective_admin": False}
    specs = [("u01", ["-s", "-P", "-B", "-u"], True, []), ("u02", ["-s", "-P", "-B", "-u"], True, []),
             ("c01", ["-I", "-B", "-u"], True, []), ("c02", ["-s", "-P", "-B", "-u"], False, []),
             ("c03", ["-s", "-P", "-B", "-u"], True, ["rehearsal-payload.bin"])]
    timings = []
    for k, (uid, flags, cap_flags, omit) in enumerate(specs):
        if v == "wrongcause" and uid == "c03":
            omit = ["cut1a-metadata.json"]
        arm = run / uid
        arm.mkdir()
        (arm / "members").mkdir()
        for s in SUBS:
            (arm / s).mkdir()
        b = 10_000_000 * (k + 1)
        ft = 133900000000000000 + 1_000_000 * (k + 1)
        P2 = [2000 + k, ft + 5]
        P3 = [3000 + k, ft + 505]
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
        if v == "old_profile_u01" and uid == "u01":
            del child["SETUPTOOLS_USE_DISTUTILS"]
        if v == "wrongcause" and uid == "c01":
            child["PYTHONPATH"] = str(base / "Lib" / "site-packages")
        launch = dict(child, __PYVENV_LAUNCHER__=str(venv / "Scripts" / "python.exe"))
        payload_hex = hashlib.sha256(f"wp0047-stage1a-inert-payload-{uid}".encode("ascii")).hexdigest()[:32]
        dump(arm / "unit-request.json", {"schema": "wp0047-stage1a-unit-request/1", "unit_id": uid,
                                         "worker_flags": flags, "capture_sys_flags": cap_flags, "omit_members": omit,
                                         "expected_members": MEMBERS, "payload_hex": payload_hex,
                                         "run_root": str(run), "roots": r.map})
        fl = dict(STD_FLAGS)
        if uid == "c01":
            fl.update(isolated=1, ignore_environment=1, hash_randomization=1, utf8_mode=0)
        meta_names = META_OK if repaired else ["builtins.type"] * 3
        extra0 = None
        if v == "old_profile_u01" and uid == "u01":
            dh = venv / "Lib" / "site-packages" / "_distutils_hack" / "__init__.py"
            extra0 = {"_distutils_hack": {"origin_kind": "file", "origin_root": "@venv/Lib/site-packages",
                                          "path": "@venv/Lib/site-packages/_distutils_hack/__init__.py",
                                          "sha256": sha(dh), "bytes": dh.stat().st_size}}
            meta_names = ["_distutils_hack.DistutilsMetaFinder"] + meta_names
        m0 = mod_records(base, src, FILES0, extra=extra0)
        m1 = mod_records(base, src, {**FILES0, **FILES1}, alias=True, extra=extra0)
        upper = {kk.upper(): vv for kk, vv in child.items()}
        startup = {"schema": "wp0047-stage1a-cut1a-startup/1", "unit_id": uid, "startup_cut_ns": b + 300,
                   "worker_instance": P3, "token": token, "python_version_info": [3, 12, 10],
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
                   "meta_path_initial": meta_names, "modules_initial_count": len(m0), "modules_initial": m0,
                   "forbidden_loaded_initial": {x: (x == "_distutils_hack" and extra0 is not None) for x in
                                                ["_distutils_hack", "PIL", "numpy", "psutil", "pypdfium2", "sitecustomize",
                                                 "torch", "torchvision", "transformers", "usercustomize"]},
                   "startup_record_cut_ns": b + 310}
        if repaired:
            startup["path_hooks_initial"] = HOOKS_OK
        dists = {n: {"name": n, "normalized_name": n, "version": ver,
                     "origin": f"@venv/Lib/site-packages/{n}-{ver}.dist-info", "origin_root": "@venv/Lib/site-packages"}
                 for n, ver in pins["closed_33_distributions_pep503"].items()}
        cfg = pins["pyvenv_cfg"]
        meta = {"schema": "wp0047-stage1a-cut1a-metadata/1", "unit_id": uid, "metadata_cut_ns": b + 350,
                "distributions_count": len(dists), "distributions": dists, "duplicate_distributions": [],
                "forbidden_specs": {n: {"state": "absent", "origin": None} for n in ("flash_attn", "triton", "xformers")},
                "customize_specs": {n: {"state": "absent", "origin": None} for n in ("sitecustomize", "usercustomize")},
                "runtime_files_5": {rel: {"state": "present", "sha256": s, "bytes": 1} for rel, s in pins["runtime_5_sha256"].items()},
                "pyvenv_cfg": {"state": "present", "sha256": cfg["sha256"], "bytes": cfg["bytes"],
                               "include_system_site_packages": "false", "version": "3.12.10"},
                "venv_pth_files": pins["venv_pth_inventory"], "base_pth_files": {},
                "base_site_packages_dists": pins["base_site_packages_dists"], "meta_path_post_metadata": meta_names,
                "modules_post_metadata_count": len(m1), "modules_post_metadata": m1,
                "forbidden_loaded_post_metadata": dict(startup["forbidden_loaded_initial"]), "torch_imported": False,
                "distutils_hack_imported": extra0 is not None}
        payloads = {"cut1a-startup.json": (json.dumps(startup, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode(),
                    "cut1a-metadata.json": (json.dumps(meta, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode(),
                    "rehearsal-payload.bin": bytes.fromhex(payload_hex)}
        wmembers, smembers, rmembers, views, hmembers, fresh, guards, probes = {}, {}, {}, {}, {}, {}, {}, {}
        written = [m for m in MEMBERS if m not in omit]
        for i, m in enumerate(written):
            data = payloads[m]
            (arm / "members" / m).write_bytes(data)
            obj = [22, 100 * k + i]
            t = b + 400 + 50 * i
            d = hashlib.sha256(data).hexdigest()
            wmembers[m] = {"writer_handle": 0x200 + i, "view_handle": 0x300 + i, "created_object": obj, "view_object": obj,
                           "n_links": 1, "size": len(data), "sha256": d, "requested_access": 0xC0000000, "share": 1,
                           "disposition": 1, "duplicated_access": 0x80000000, "view_share_mode": 1,
                           "handoff_mechanism": "ReOpenFile_two_step_readonly_exclusive", "inherit": False,
                           "start_ns": t, "created_ns": t + 1, "written_ns": t + 2, "bridge_opened_ns": t + 3,
                           "closed_ns": t + 4, "duplicated_ns": t + 5, "bridge_closed_ns": t + 6}
            smembers[m] = {"view_handle": 0x400 + i, "object": obj, "n_links": 1, "desired": 0x80000000, "pulled_ns": b + 800 + i}
            views[m] = {"view_handle": 0x400 + i, "object": obj, "n_links": 1}
            rmembers[m] = {"object": obj, "n_links": 1, "size": len(data), "sha256": d, "filesystem": "NTFS"}
            hmembers[m] = {"view_handle": 0x500 + i, "object": obj, "n_links": 1, "desired": 0x80000000, "pulled_ns": b + 1100 + i}
            fresh[m] = {"object": obj, "n_links": 1, "file_size": len(data), "filesystem": "NTFS", "share_mode": 1,
                        "requested_access": 0x80000000, "size": len(data), "sha256": d, "eof": True, "at": b + 1200 + i}
            guards[m] = {"object": obj, "n_links": 1, "at": b + 1300 + i}
            probes[m] = {"error": 32, "requested_access": 0x40000000, "at": b + 1250 + i}
        dump(arm / "worker.json", {"schema": "wp0047-stage1a-worker-handoff/1", "unit_id": uid, "instance": P3, "token": token,
                                   "startup_cut_ns": b + 300, "written_member_keys": sorted(wmembers),
                                   "members": wmembers, "published_ns": b + 700})
        dump(arm / "supervisor-held.json", {"schema": "wp0047-stage1a-supervisor-held/1", "from_instance": P3,
                                            "pulled_ns": b + 810, "members": smembers})
        receipt = {"schema": "wp0047-stage1a-inventory-receipt/1", "unit_id": uid, "nonce": secrets.token_hex(16),
                   "supervisor_instance": P2, "worker_instance": P3, "sealed_keys": sorted(rmembers), "members": rmembers}
        key = secrets.token_bytes(32)
        (arm / "key.bin").write_bytes(key)
        dump(arm / "supervisor.json", {"schema": "wp0047-stage1a-supervisor-handoff/1", "unit_id": uid, "instance": P2,
                                       "token": token, "snapshot": {"startup_cut_ns": b + 100, "isolated": 1, "no_site": 1,
                                                                    "dont_write_bytecode": 1, "site_loaded": False},
                                       "views": views, "receipt": receipt,
                                       "mac": hmac.digest(key, canonical(receipt), "sha256").hex(), "signed_ns": b + 1000})
        dump(arm / "scorer-held.json", {"schema": "wp0047-stage1a-scorer-held/1", "from_instance": P2,
                                        "pulled_ns": b + 1110, "members": hmembers})

        def trace(t0, caller, argv, env, ret_inst, pid, tid, fts):
            img = {"event_instance": ret_inst, "returned_same_object": True, "image_path": str(base_exe), "member": True,
                   "event_tid": tid, "event_pid": pid, "event_file": 0x10, "event_process": 0x14, "event_thread": 0x18,
                   "at": t0 + 40, "object": [11, 999], "n_links": 1, "sha256": pins["base_python_sha256"]}
            tr = {"policy": 0x2200, "job_commit_limit_bytes": 536870912, "argv": argv, "cwd": str(arm), "environment": env,
                  "flags": 0x08000006, "inherit_handles": False, "caller": caller, "caller_tid": 7000 + k,
                  "command_line": " ".join(argv), "application": str(base_exe), "call": t0, "loaded_dll_paths": [],
                  "exceptions": [{"code": 0x80000003, "at": t0 + 45}], "returned": t0 + 10, "handle": 0x100,
                  "child_tid": tid, "child_pid": pid, "returned_instance": ret_inst, "caller_after": caller,
                  "caller_tid_after": 7000 + k, "assigned": t0 + 20, "resumed": t0 + 30,
                  "events": [[3, pid, tid, t0 + 40], [6, pid, tid, t0 + 42], [1, pid, tid, t0 + 45], [5, pid, tid, t0 + 900]],
                  "image": img, "creation_continue": t0 + 50, "exit": [0, None], "job_total_processes": 1,
                  "peak_process_commit_bytes": 30 << 20, "peak_job_commit_bytes": 40 << 20}
            if repaired:
                tr.update(call_filetime=fts[0], returned_filetime=fts[1], resume_previous_suspend_count=1)
            return tr
        ch = trace(b + 200, P2, [str(base_exe)] + flags + [str(src / "stage1a_worker.py")], launch, P3, 3000 + k, 9000 + k,
                   (ft + 500, ft + 510))
        ch["exit"] = [0, b + 900]
        sup_env = {kk: vv for kk, vv in osv.items() if vv is not None}
        sup_env.update(PATH=path_val, TEMP=str(arm / "tmp"), TMP=str(arm / "tmp"), PYTHONDONTWRITEBYTECODE="1")
        ou = trace(b, P1, [str(base_exe), "-I", "-S", "-B", str(src / "stage1a_supervisor.py"), "_unit_supervisor"],
                   sup_env, P2, 2000 + k, 8000 + k, (ft, ft + 10))
        ou["exit"] = [0, b + 1500]
        ou["events"][-1][3] = b + 1500
        dump(arm / "child-call.json", ch)
        dump(arm / "supervisor-call.json", ou)
        sc = {"schema": "wp0047-stage1a-scorer-capture/1", "unit_id": uid, "initial_image_object": [11, 999],
              "script_hashes": guarded, "outer_token": token,
              "worker_loaded_dlls_normalized": ["@base/python312.dll", "@system_root/System32/KERNEL32.DLL",
                                                "@base/DLLs/_ctypes.pyd"],
              "authentic": True, "verified_ns": b + 1150, "read_keys": sorted(fresh), "fresh_reads": fresh,
              "end_guards": guards}
        if repaired:
            sc["write_probes"] = probes
        dump(arm / "scorer.json", sc)
        comm = {p.relative_to(arm).as_posix(): sha(p) for p in sorted(arm.rglob("*")) if p.is_file()}
        dump(arm / "raw-commitments.json", comm)
        timings.append({"unit_id": uid, "elapsed_s": 4.0 + k / 10})
    dump(run / "capacities.json", {"schema": "wp0047-stage1a-capacities/1", "unit_timings": timings,
                                   "output_bytes_before_cap": 2_000_000, "log_bytes": 2000,
                                   "files_final_including_cap_and_commitments": 80, "disk_free_end_bytes": 40 << 30})
    print(json.dumps({"variant": v, "units": [s[0] for s in specs]}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", required=True)
    ap.add_argument("--export", required=True)
    ap.add_argument("--variant", required=True, choices=["as_frozen", "repaired", "wrongcause", "old_profile_u01"])
    ap.add_argument("--out", required=True)
    build(ap.parse_args())


if __name__ == "__main__":
    main()
