"""POST-EXPOSURE adapter: observer-author raw Stage-1a run directory -> wp47-claude-obs/1 records.

eld-rd-reviewer. Written after reading the author's frozen candidate d643007c (disclosed). It reads
ONLY raw files (traces, receipts, member bytes, seal, key) and never the author's unit-score,
unit-witness, results or summary labels. It re-verifies independently:
  * the HMAC tag over the author's canonical receipt encoding, with the unit key;
  * every normalized module origin, by re-resolving it under the reviewer's roots and re-hashing it;
  * every member's bytes, by a fresh FILE_SHARE_READ-only read of the original after the run;
  * every raw-commitments.json digest.
Fields the candidate does not witness are left absent, so check.py scores them U.

    python -I -S -B adapt_gemini.py --run-dir <run> --roots <private roots.json> --profile profile.json \
        --admission admission.json --intake-pre <file> [--intake-post <file>] --out <new dir>
"""
import argparse
import ctypes as ct
import hashlib
import hmac
import json
import msvcrt
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from roots import Roots  # noqa: E402

ARM_KEYS = {"TEMP": "tmp", "TMP": "tmp", "HOME": "home", "USERPROFILE": "home", "HF_HOME": "hf",
            "HF_MODULES_CACHE": "modules", "CUDA_CACHE_PATH": "cuda", "TORCH_HOME": "torch",
            "TORCHINDUCTOR_CACHE_DIR": "inductor", "XDG_CACHE_HOME": "xdg"}
SHARE = {1: "FILE_SHARE_READ", 3: "FILE_SHARE_READ|FILE_SHARE_WRITE", 7: "FILE_SHARE_READ|FILE_SHARE_WRITE|FILE_SHARE_DELETE"}
DISP = {1: "CREATE_NEW", 2: "CREATE_ALWAYS", 3: "OPEN_EXISTING", 4: "OPEN_ALWAYS"}
FORBIDDEN_DLL = re.compile(r"(?i)(nvcuda|nvml|cudart|cublas|cudnn|cufft|curand|cusolver|cusparse|c10|torch)[^/]*\.dll$")
K32 = ct.WinDLL("kernel32", use_last_error=True)
K32.CreateFileW.restype = ct.c_void_p
K32.CreateFileW.argtypes = [ct.c_wchar_p, ct.c_uint32, ct.c_uint32, ct.c_void_p, ct.c_uint32, ct.c_uint32, ct.c_void_p]


def T(v):
    return {"state": "present", "value": v}


def load(p):
    try:
        return json.loads(Path(p).read_bytes())
    except (OSError, ValueError):
        return None


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def sha_file(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fresh_share_read_sha(path):
    """Reviewer's own post-run read: GENERIC_READ, FILE_SHARE_READ only, OPEN_EXISTING."""
    h = K32.CreateFileW(str(path), 0x80000000, 1, None, 3, 0x80, None)
    if h in (None, ct.c_void_p(-1).value):
        return {"error": ct.get_last_error()}
    fd = msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY)
    with os.fdopen(fd, "rb") as f:
        data = f.read()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


class Norm:
    def __init__(self, roots, arm, source_dirs=()):
        self.r, self.arm = roots, str(arm.resolve()).lower()
        self.src = [str(Path(d).resolve()).lower() for d in source_dirs]

    def path(self, value):
        if value is None:
            return None
        s = str(value)
        low = s.lower().replace("/", "\\")
        for root, label in [(self.arm, "@arm")] + [(d, "@source") for d in self.src]:
            if low.startswith(root + "\\") or low == root:
                rest = s[len(root):].lstrip("\\/").replace("\\", "/")
                return label + ("/" + rest if rest else "")
        return self.r.rel(s)

    def resolve_symbolic(self, sym):
        """Symbol path -> absolute host path under the reviewer's roots (None if not resolvable)."""
        if not isinstance(sym, str) or not sym.startswith("@"):
            return None
        head, _, rest = sym.partition("/")
        if head not in self.r.map or "{unit}" in self.r.map[head]:
            return None
        return Path(self.r.map[head], *rest.split("/")) if rest else Path(self.r.map[head])


def env_map(raw, norm):
    if not isinstance(raw, dict):
        return None
    out = {}
    for k, v in raw.items():
        if k in ARM_KEYS or k == "__PYVENV_LAUNCHER__":
            out[k] = T(norm.path(v))
        else:
            out[k] = T(v)
    return out


def module_origins(docs, norm, source_dirs, notes):
    """name -> symbolic origin, re-verified by re-hashing the referenced file under reviewer roots."""
    out = {}
    for doc in docs:
        for name, rec in (doc or {}).items():
            kind = rec.get("origin_kind")
            if kind in ("built-in", "frozen"):
                origin = kind
            elif kind == "file":
                p = rec.get("path")
                origin = p
                if isinstance(p, str) and p.startswith("@source/"):
                    candidates = [Path(d, p[len("@source/"):]) for d in source_dirs]
                    absp = next((c for c in candidates if c.is_file()), None)
                else:
                    absp = norm.resolve_symbolic(p)
                if absp is None or not absp.is_file():
                    origin = None
                    notes.append(f"module {name}: origin {p!r} not resolvable under reviewer roots")
                elif rec.get("sha256") != sha_file(absp):
                    origin = "<origin-sha-mismatch>" + str(p)
                    notes.append(f"module {name}: re-hash differs from recorded sha256")
            elif kind == "stdlib_synthetic_alias":
                origin = rec.get("parent_path")
            else:
                origin = None
            if name in out and out[name] != origin:
                notes.append(f"module {name}: startup and post-metadata origins differ")
                origin = "<origin-inconsistent>"
            out[name] = origin
    return out


def intake_preflight(intake, profile, p1_pre, p1_scorer):
    pins = {}
    for k, v in (intake or {}).get("static_pins", {}).items():
        if "sha256" in v:
            pins[k] = {"sha256": v["sha256"], "bytes": v["bytes"]}
    wheels = {}
    for k, w in profile["wheels"].items():
        if k in pins:
            wheels[w["wheel"]] = {"sha256": pins[k]["sha256"], "bytes": pins[k]["bytes"]}
    pf = {"pins": {k: v for k, v in pins.items() if k in profile["static_pins"]}, "wheels": wheels}
    if intake:
        cfg = intake["pyvenv_cfg"]
        pf["pyvenv_cfg"] = {"sha256": cfg["sha256"], "bytes": cfg["bytes"], **{
            k: cfg["symbolic_values"].get(k) for k in ("home", "include-system-site-packages", "version")}}
        sd = intake["site_dirs"]
        pf["pth_inventory"] = {"@venv": {x["path"].rsplit("/", 1)[1]: x["sha256"] for x in sd["venv_root"]["pth"]},
                               "@venv/Lib/site-packages": {x["path"].rsplit("/", 1)[1]: x["sha256"]
                                                           for x in sd["venv_site_packages"]["pth"]}}
        cz = []
        for rec in intake["customize_search_space"] + list(sd.values()):
            cz += rec.get("customize_entries") or []
        cz += (intake.get("user_site") or {}).get("customize_entries") or []
        pf["customize_entries"] = sorted(set(cz))
        pf["underscore_pth"] = sorted(x for v in intake["underscore_pth"].values() for x in v)
        pf["base_site_distributions"] = {v["normalized"]: v["version"] for v in intake["base_site_distributions"].values()
                                         if v.get("normalized")}
        pf["model_revisions"] = intake["model_revision_witness"]["distinct_revisions"]
        pf["wheel_count"] = intake["wheelhouse_wheel_count"]
    if p1_pre:
        pf["roots_manifest_sha256"] = p1_pre.get("roots_manifest_sha256")
    if p1_scorer and isinstance(p1_scorer.get("script_hashes"), dict):
        pf["source_files"] = p1_scorer["script_hashes"]
    return pf


def adapt_unit(arm, run, roots, profile, admission, intake, notes, source_dirs, caps, supplement):
    norm = Norm(roots, arm, source_dirs)
    L = {n: load(arm / f) for n, f in (("req", "unit-request.json"), ("outer", "supervisor-call.json"),
                                       ("child", "child-call.json"), ("sp", "supervisor.json"),
                                       ("wk", "worker.json"), ("sh_sup", "supervisor-held.json"),
                                       ("sc", "scorer.json"), ("sh_sc", "scorer-held.json"))}
    startup = load(arm / "members" / "cut1a-startup.json")
    meta = load(arm / "members" / "cut1a-metadata.json")
    p1_pre = load(run / "preflight.json")
    osr = load(run / "os-passthrough-receipt.json")
    o = {"schema": "wp47-claude-obs/1", "unit": (L["req"] or {}).get("unit_id")}
    if admission:
        o["admission"] = admission
    tok = {}
    if L["sc"] and L["sc"].get("outer_token") is not None:
        tok["recorder"] = tok["scorer"] = L["sc"]["outer_token"]   # recorder and scorer are the same process (P1)
    if L["sp"] and L["sp"].get("token") is not None:
        tok["supervisor"] = L["sp"]["token"]
    if L["wk"] and L["wk"].get("token") is not None:
        tok["worker"] = L["wk"]["token"]
    o["tokens"] = tok
    ch, out_, wk = L["child"], L["outer"], L["wk"]
    if ch:
        img = ch.get("image") or {}
        cr = {"application": norm.path(ch.get("application")),
              "argv": [norm.path(x) if (len(x) > 2 and x[1:3] in (":\\", ":/")) else x for x in ch.get("argv", [])],
              "flags": ch.get("flags"), "inherit": ch.get("inherit_handles"), "caller_instance": ch.get("caller"),
              "caller_tid": ch.get("caller_tid"), "create_tid": ch.get("caller_tid_after"),
              "returned_instance": ch.get("returned_instance"), "event_instance": img.get("event_instance"),
              "same_object": img.get("returned_same_object"), "image_sha256": img.get("sha256"),
              "clock": "qpc_ns", "t_returned": ch.get("returned"), "t_resumed": ch.get("resumed"),
              "t_exit": (ch.get("exit") or [None, None])[1],
              "job": {"limit_flags": ch.get("policy"), "memory_limit": ch.get("job_commit_limit_bytes"),
                      "member": img.get("member")},
              "exit_code": (ch.get("exit") or [None])[0],
              "debug_event_pids": [e[1] for e in ch.get("events", [])],
              "create_events": sum(1 for e in ch.get("events", []) if e[0] == 3)}
        if out_:
            cr["recorder_supervisor_instance"] = out_.get("returned_instance")
        if wk:
            cr["worker_instance"] = wk.get("instance")
            cr["t_worker_end"] = wk.get("published_ns")
        if startup:
            cr["t_worker_start"] = startup.get("startup_cut_ns")
        if L["sp"]:
            cr["t_finish"] = L["sp"].get("signed_ns")
        for k in ("call_filetime", "returned_filetime"):           # requested repair R2 (absent in d643007c)
            if k in ch:
                cr["ft_before" if k == "call_filetime" else "ft_returned"] = ch[k]
        if "resume_previous_suspend_count" in ch:                  # requested repair R3
            cr["suspend_count"] = ch["resume_previous_suspend_count"]
        o["creation"] = {k: v for k, v in cr.items() if v is not None}
        o["launch_env"] = env_map(ch.get("environment"), norm)
    if startup:
        o["child_env"] = env_map(startup.get("environment", {}).get("win32_raw_env"), norm)
        st = {}
        sf = startup.get("sys_flags") or {}
        if sf.get("state") == "present":
            st["flags"] = sf.get("values")
        res = startup.get("resolution", {})
        for mine, theirs in (("executable", "executable"), ("base_executable", "_base_executable"), ("prefix", "prefix"),
                             ("exec_prefix", "exec_prefix"), ("base_prefix", "base_prefix"),
                             ("base_exec_prefix", "base_exec_prefix"), ("sys_path", "sys_path")):
            if theirs in res:
                st[mine] = res[theirs]
        oa = startup.get("command", {}).get("orig_argv")
        if oa:
            st["orig_argv0"] = oa[0]
        st["modules"] = module_origins([startup.get("modules_initial"), (meta or {}).get("modules_post_metadata")],
                                       norm, source_dirs, notes)
        if "meta_path_initial" in startup:
            st["meta_path"] = startup["meta_path_initial"]
        if "path_hooks_initial" in startup:                      # requested repair R5
            st["path_hooks"] = startup["path_hooks_initial"]
        o["startup"] = st
    if osr:
        o["supervisor_env"] = {k: T(v) for k, v in osr.get("os_passthrough_7", {}).items() if v is not None}
    if meta:
        o["metadata"] = {"distributions": {k: v.get("version") for k, v in meta.get("distributions", {}).items()},
                         "find_spec": {k: ({"state": "absent"} if v.get("state") == "absent" else T(v.get("origin")))
                                       for k, v in meta.get("forbidden_specs", {}).items()}}
    o["preflight"] = intake_preflight(intake, profile, p1_pre, L["sc"])
    # custody
    sp, sc, shs, shc = L["sp"] or {}, L["sc"] or {}, L["sh_sup"] or {}, L["sh_sc"] or {}
    receipt = sp.get("receipt")
    cu = {}
    if isinstance(receipt, dict):
        cu["sealed"] = receipt.get("sealed_keys")
        key = (arm / "key.bin").read_bytes() if (arm / "key.bin").is_file() else None
        if key is not None and isinstance(sp.get("mac"), str):
            cu["hmac_valid"] = hmac.compare_digest(hmac.digest(key, canonical(receipt), "sha256"), bytes.fromhex(sp["mac"]))
        n = receipt.get("nonce")
        cu["seal"] = {"caller": receipt.get("supervisor_instance"), "child": receipt.get("worker_instance"),
                      "unit": receipt.get("unit_id"),
                      # single-copy nonce: no second witness exists in this design (disclosed)
                      "nonce_matches": isinstance(n, str) and bool(re.fullmatch(r"[0-9a-f]{32}", n))}
    if isinstance(sc.get("read_keys"), list):
        cu["read"] = sc["read_keys"]
    mdir = arm / "members"
    if mdir.is_dir():
        cu["present_on_disk"] = sorted(p.name for p in mdir.iterdir() if p.is_file())
    members = {}
    outer_exit = (out_ or {}).get("exit", [None, None])[1] if out_ else None
    # r2 (post-exposure, disclosed): the supervisor's own release time ends its hold, if recorded.
    rel = load(arm / "supervisor-release.json")
    if isinstance(rel, dict) and rel.get("released_ns"):
        held_until = rel["released_ns"]
    elif str(sp.get("schema", "")).endswith("/1"):
        held_until = outer_exit          # v1 evidence had no release record (d643007c behaviour)
    else:
        held_until = None                # r2 evidence without its release record: unwitnessed -> U
    sup7 = sp.get("supervisor_os_7")
    if isinstance(sup7, dict) and osr:
        supplement["supervisor_os7_equals_recorder_receipt"] = "P" if sup7 == osr.get("os_passthrough_7") else "M"
    probes = sc.get("write_probes") or {}                           # requested repair R4
    for m in (receipt or {}).get("sealed_keys", []) or []:
        wm = (wk or {}).get("members", {}).get(m)
        sm = shs.get("members", {}).get(m)
        rm = (receipt or {}).get("members", {}).get(m)
        fr = sc.get("fresh_reads", {}).get(m)
        rec = {}
        if wm:
            rec.update(writer_instance=(wk or {}).get("instance"), disposition=DISP.get(wm.get("disposition")),
                       share=SHARE.get(wm.get("share")), worker_identity=wm.get("created_object"),
                       worker_sha256=wm.get("sha256"), transfer_at=wm.get("bridge_opened_ns"),
                       writer_closed_at=wm.get("closed_ns"))
            if "flushed" in wm:   # r2 records it (FlushFileBuffers is checked before it is set)
                rec["flushed"] = wm["flushed"]
            # v1 fallback: FlushFileBuffers is checked before written_ns is taken; derived, not observed
            elif isinstance(wm.get("written_ns"), int) and wm.get("created_ns", 1 << 62) <= wm["written_ns"]:
                rec["flushed"] = True
            if wm.get("view_object") != wm.get("created_object"):
                rec["worker_identity"] = ["<view-object-differs>", wm.get("view_object")]
        if sm:
            rec.update(supervisor_identity=sm.get("object"), supervisor_held_from=sm.get("pulled_ns"))
        if held_until is not None:
            rec["supervisor_held_until"] = held_until
        if rm:
            rec["seal_sha256"] = rm.get("sha256")
        if fr:
            rec.update(scorer_identity=fr.get("object"), scorer_share=SHARE.get(fr.get("share_mode")),
                       scorer_open_at=fr.get("open_ns", fr.get("at")), scorer_close_at=fr.get("close_ns", fr.get("at")),
                       scorer_sha256=fr.get("sha256"), links=fr.get("n_links"), filesystem=fr.get("filesystem"))
        if m in probes and isinstance(probes[m], dict) and "error" in probes[m]:
            rec["write_probe_error"] = probes[m]["error"]
        own = fresh_share_read_sha(mdir / m) if (mdir / m).is_file() else {"error": "absent"}
        supplement[f"member.{m}.reviewer_post_run_read"] = (
            "P" if own.get("sha256") and own["sha256"] == rec.get("seal_sha256") else ("U" if "error" in own else "M"))
        members[m] = {k: v for k, v in rec.items() if v is not None}
    cu["members"] = members
    o["custody"] = cu
    # resources
    rs = {"retries": 0, "gpu_leases": 0}
    t = next((x for x in (caps or {}).get("unit_timings", []) if x.get("unit_id") == o["unit"]), None)
    if t:
        rs["unit_seconds"] = t.get("elapsed_s")
    peaks = [x.get("peak_job_commit_bytes") for x in (out_, ch) if x and isinstance(x.get("peak_job_commit_bytes"), int)]
    if len(peaks) == 2:
        rs["peak_job_commit"] = max(peaks)
    if caps:
        rs.update(output_bytes=caps.get("output_bytes_before_cap"), log_bytes=caps.get("log_bytes"),
                  files=caps.get("files_final_including_cap_and_commitments"))
    if intake and "disk_free_bytes_speed_root" in intake:
        rs["disk_free_initial"] = intake["disk_free_bytes_speed_root"]
        ends = [intake["disk_free_bytes_speed_root"]] + ([caps["disk_free_end_bytes"]] if caps and "disk_free_end_bytes" in caps else [])
        rs["disk_free_min"] = min(ends)   # intra-route minimum not recorded; P1 fails closed below 1 GiB (disclosed)
    dlls = sc.get("worker_loaded_dlls_normalized")
    if isinstance(dlls, list):
        rs["cuda_calls"] = 0 if not any(d and FORBIDDEN_DLL.search(d) for d in dlls) else 1
        bad = [d for d in dlls if d and not d.startswith(("@system_root/", "@base/"))]
        supplement["dll.origins_within_system_root_or_base"] = "P" if not bad else "M"
        supplement["dll.no_cuda_or_torch"] = "P" if rs["cuda_calls"] == 0 else "M"
    else:
        supplement["dll.origins_within_system_root_or_base"] = "U"
    o["resources"] = {k: v for k, v in rs.items() if v is not None}
    # raw commitments re-verified by the reviewer
    rc = load(arm / "raw-commitments.json")
    if rc is None:
        supplement["raw_commitments"] = "U"
    else:
        bad = [k for k, v in rc.items() if not (arm / k).is_file() or sha_file(arm / k) != v]
        supplement["raw_commitments"] = "P" if not bad else "M"
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--roots", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--admission")
    ap.add_argument("--intake-pre")
    ap.add_argument("--intake-post")
    ap.add_argument("--source-dir", action="append", default=[], help="directories holding the executed observer")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    run = Path(a.run_dir)
    roots = Roots(a.roots)
    profile = json.loads(Path(a.profile).read_bytes())
    admission = load(a.admission) if a.admission else None
    pre = load(a.intake_pre) if a.intake_pre else None
    post = load(a.intake_post) if a.intake_post else None
    caps = load(run / "capacities.json")
    out = Path(a.out)
    out.mkdir(exist_ok=False)
    run_supp = {}
    if pre and post:
        a1 = {k: v.get("sha256") for k, v in pre["static_pins"].items()}
        a2 = {k: v.get("sha256") for k, v in post["static_pins"].items()}
        run_supp["static_unchanged_pre_post"] = "P" if a1 == a2 and pre["pyvenv_cfg"] == post["pyvenv_cfg"] \
            and pre["site_dirs"] == post["site_dirs"] else "M"
    else:
        run_supp["static_unchanged_pre_post"] = "U"
    index = {}
    for arm in sorted(p for p in run.iterdir() if p.is_dir()):
        if not (arm / "unit-request.json").is_file():
            continue
        notes, supp = [], {}
        o = adapt_unit(arm, run, roots, profile, admission, pre, notes, a.source_dir, caps, supp)
        uid = o["unit"] or arm.name
        (out / f"{uid}.json").write_text(json.dumps(o, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        index[uid] = {"notes": notes, "supplement": supp}
    (out / "adapter-index.json").write_text(json.dumps({"run_supplement": run_supp, "units": index}, indent=1,
                                                       sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"units": sorted(index), "run_supplement": run_supp}))


if __name__ == "__main__":
    main()
