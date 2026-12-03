"""eld-rd-reviewer independent Stage-1a checker (normal entry, stdlib only, offline).

    python -I -S -B check.py --profile ../expectations/profile.json --obs u01.json [--obs ...] \
        [--controls ../expectations/units.json] --out result.json

Scores NORMALIZED observation records (schema wp47-claude-obs/1, below) against the frozen
profile. It computes every atom from raw-derived fields (instances, timestamps, digests, sets);
it never reads another scorer's P/M/U labels. A missing witness gives U; a measured
disagreement gives M; obligation status is the minimum of its atoms under M < U < P; the unit
verdict is the minimum over the decision-scope obligations. Conflicts and missing atoms are
both reported in full, so a conflict never hides a missing witness or vice versa.

Observation record (all paths symbolic; tagged values {"state":"present","value":v} or
{"state":"absent"}; a missing field means unobserved):
  unit; admission{reviewed_rows, plan_artifact_sha256, recomputed_plan_artifact_sha256,
      source_files{name:sha}, path_value, os7{k:tagged}, control_argv_options}
  tokens{recorder,supervisor,worker,scorer: {integrity_rid, elevated, effective_admin}}
  creation{application, argv[], flags, inherit, caller_instance, recorder_supervisor_instance,
      caller_tid, create_tid, returned_instance, event_instance, worker_instance, same_object,
      image_sha256, clock, t_before, t_returned, t_resumed, t_worker_start, t_worker_end, t_exit,
      t_finish, suspend_count, job{limit_flags, memory_limit, member}, exit_code,
      debug_event_pids[], create_events}
  launch_env{k:tagged}; child_env{k:tagged}; supervisor_env{k:tagged} (7 OS keys)
  startup{flags{18}, executable, base_executable, orig_argv0, prefix, exec_prefix, base_prefix,
      base_exec_prefix, sys_path[], modules{name: origin|null}, meta_path[], path_hooks[]}
  metadata{distributions{norm:version}, find_spec{name:tagged}}
  preflight{pins{key:{sha256,bytes}}, wheels{wheel:{sha256,bytes}}, wheel_count,
      model_revisions[], pyvenv_cfg{sha256,bytes,home,include-system-site-packages,version},
      pth_inventory{dir:{name:sha}}, customize_entries[], underscore_pth[],
      base_site_distributions{norm:version}, roots_manifest_sha256, source_files{name:sha}}
  custody{sealed[], read[], present_on_disk[], hmac_valid, seal{caller, child, unit, nonce_matches},
      members{name:{writer_instance, disposition, share, flushed, worker_identity, worker_sha256,
      transfer_at, writer_closed_at, supervisor_identity, supervisor_held_from,
      supervisor_held_until, seal_sha256, scorer_identity, scorer_share, scorer_open_at,
      scorer_close_at, scorer_sha256, links, filesystem, write_probe_error}}}
  resources{unit_seconds, peak_job_commit, output_bytes, log_bytes, files, disk_free_initial,
      disk_free_min, retries, gpu_leases, cuda_calls}
"""
import argparse
import json
import re
from pathlib import Path

RANK = {"M": 0, "U": 1, "P": 2}
MISSING = object()
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def same(a, b):
    """Typed strict equality: bool != int, dict/list recursive."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def get(d, path):
    cur = d
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return MISSING
        cur = cur[part]
    return cur


class Atoms:
    def __init__(self):
        self.a = {}

    def put(self, name, status, exp=None, obs=None):
        rec = {"s": status}
        if status != "P":
            rec["exp"], rec["obs"] = exp, (None if obs is MISSING else obs)
        self.a[name] = rec

    def eq(self, name, exp, obs):
        if obs is MISSING:
            self.put(name, "U", exp, obs)
        else:
            self.put(name, "P" if same(exp, obs) else "M", exp, obs)

    def true(self, name, cond, inputs):
        """cond is a callable over inputs; any missing input gives U."""
        if any(x is MISSING for x in inputs):
            self.put(name, "U", "witness", [None if x is MISSING else x for x in inputs])
        else:
            ok = bool(cond(*inputs))
            self.put(name, "P" if ok else "M", "true", [x for x in inputs])

    def le(self, name, bound, obs):
        if obs is MISSING:
            self.put(name, "U", bound, obs)
        else:
            self.put(name, "P" if isinstance(obs, (int, float)) and not isinstance(obs, bool) and obs <= bound
                     else "M", {"<=": bound}, obs)

    def ge(self, name, bound, obs):
        if obs is MISSING:
            self.put(name, "U", bound, obs)
        else:
            self.put(name, "P" if isinstance(obs, (int, float)) and not isinstance(obs, bool) and obs >= bound
                     else "M", {">=": bound}, obs)


def tagged(d, key):
    """Return a tagged value for key in an observed env-like map, MISSING if the map is missing."""
    if d is MISSING:
        return MISSING
    return d.get(key, {"state": "absent"})


def keyset(d):
    return MISSING if d is MISSING else sorted(k for k, v in d.items() if v.get("state") == "present")


def ordered(seq):
    return all(seq[i] <= seq[i + 1] for i in range(len(seq) - 1))


# ---------------------------------------------------------------- evaluators
def ev_stage0_receipt(key, o, p, A):
    adm = get(o, "admission")
    rows, dig, rec = get(o, "admission.reviewed_rows"), get(o, "admission.plan_artifact_sha256"), \
        get(o, "admission.recomputed_plan_artifact_sha256")
    A.true("receipt.reviewed_plan_digest",
           lambda r, d, x: key in r and isinstance(d, str) and bool(HEX64.match(d)) and d == x,
           [rows, dig, rec] if adm is not MISSING else [MISSING])


def ev_writer_scope(key, o, p, A):
    ev_stage0_receipt(key, o, p, A)
    for role in ("recorder", "supervisor", "worker", "scorer"):
        A.eq(f"token.{role}", p["tokens"], get(o, f"tokens.{role}"))
    A.eq("handle_inheritance", False, get(o, "creation.inherit"))


def ev_limits(key, o, p, A):
    ev_stage0_receipt(key, o, p, A)
    L = p["limits"]
    A.le("unit_seconds", L["per_unit_s"], get(o, "resources.unit_seconds"))
    A.eq("job.memory_limit", L["host_job_commit_bytes"], get(o, "creation.job.memory_limit"))
    A.le("peak_job_commit", L["host_job_commit_bytes"], get(o, "resources.peak_job_commit"))
    A.le("output_bytes", L["output_bytes"], get(o, "resources.output_bytes"))
    A.le("log_bytes", L["log_bytes"], get(o, "resources.log_bytes"))
    A.le("files", L["files"], get(o, "resources.files"))
    A.ge("disk_free_initial", L["disk_free_initial_bytes"], get(o, "resources.disk_free_initial"))
    A.ge("disk_free_min", L["disk_free_during_bytes"], get(o, "resources.disk_free_min"))
    A.eq("retries", L["retries"], get(o, "resources.retries"))
    A.eq("gpu_leases", L["gpu_leases"], get(o, "resources.gpu_leases"))
    A.eq("cuda_calls", L["cuda_calls"], get(o, "resources.cuda_calls"))
    mods = get(o, "startup.modules")
    A.true("torch_imports_zero", lambda m: not any(n == "torch" or n.startswith("torch.") for n in m), [mods])


def interpreter_options(argv):
    opts = []
    for tok in argv[1:]:
        if not tok.startswith("-"):
            break
        opts.append(tok)
    return opts, (argv[1 + len(opts)] if len(argv) > 1 + len(opts) else MISSING)


def ev_route(key, o, p, A):
    c = p["creation"]
    A.eq("creation.application", c["application"], get(o, "creation.application"))
    A.eq("creation.image_sha256", p["static_pins"]["static.python.base_exe"]["sha256"], get(o, "creation.image_sha256"))
    A.eq("creation.flags", c["flags"], get(o, "creation.flags"))
    A.eq("creation.inherit", c["inherit"], get(o, "creation.inherit"))
    argv = get(o, "creation.argv")
    if argv is MISSING:
        A.put("interpreter_options", "U", p["astar"], MISSING)
        A.put("entry_script", "U", "@source/*.py", MISSING)
        A.put("argv0", "U", c["application"], MISSING)
    else:
        opts, script = interpreter_options(argv)
        A.eq("argv0", c["application"], argv[0] if argv else MISSING)
        A.eq("interpreter_options", p["astar"], opts)
        A.true("entry_script", lambda s: isinstance(s, str) and s.startswith("@source/") and s.endswith(".py"), [script])
    g = lambda f: get(o, "creation." + f)
    A.true("caller", lambda ci, ri, ct, kt: same(ci, ri) and ct == kt,
           [g("caller_instance"), g("recorder_supervisor_instance"), g("caller_tid"), g("create_tid")])
    A.true("child_join", lambda r, e, w, so: same(r, e) and same(e, w) and so is True,
           [g("returned_instance"), g("event_instance"), g("worker_instance"), g("same_object")])
    clock = g("clock")
    birth = MISSING if g("returned_instance") is MISSING else g("returned_instance")[1]
    # Post-exposure amendment (pre-run review of d643007c): an explicit FILETIME pair taken around the
    # CreateProcess call (ft_before, ft_returned) is an alternative same-clock witness for the bracket.
    # It adds a witness source and relaxes nothing; without it the frozen rule below applies unchanged.
    if g("ft_before") is not MISSING or g("ft_returned") is not MISSING:
        A.true("order.call_brackets_birth", lambda b, x, r: b <= x <= r, [g("ft_before"), birth, g("ft_returned")])
    elif clock is not MISSING and clock != "filetime_100ns":
        A.put("order.call_brackets_birth", "U", "filetime_100ns clock", clock)
    else:
        A.true("order.call_brackets_birth", lambda b, x, r: b <= x <= r, [g("t_before"), birth, g("t_returned")])
    A.true("order.sequence", lambda *t: ordered(list(t)),
           [g("t_returned"), g("t_resumed"), g("t_worker_start"), g("t_worker_end"), g("t_exit"), g("t_finish")])
    A.eq("suspend_count", 1, g("suspend_count"))
    A.true("job.limit_flags", lambda f: all(f & b == b for b in c["job_limit_flags_required"]), [g("job.limit_flags")])
    A.eq("job.member", True, g("job.member"))
    A.eq("exit_code", 0, g("exit_code"))
    A.true("debug_scope", lambda pids, n, r: n == 1 and all(x == r[0] for x in pids),
           [g("debug_event_pids"), g("create_events"), g("returned_instance")])
    mods = get(o, "startup.modules")
    A.true("zero_torch", lambda m: "torch" not in m, [mods])


def ev_static_pin(key, o, p, A):
    exp = p["static_pins"][key]
    obs = get(o, "preflight.pins")
    obs = MISSING if obs is MISSING else obs.get(key, MISSING)
    for f, v in exp.items():
        A.eq(f, v, MISSING if obs is MISSING else obs.get(f, MISSING))


def ev_base_exe(key, o, p, A):
    ev_static_pin(key, o, p, A)
    A.eq("creation_image", p["static_pins"][key]["sha256"], get(o, "creation.image_sha256"))


def ev_venv_launcher(key, o, p, A):
    ev_static_pin(key, o, p, A)
    A.true("not_executed_as_redirector", lambda app: app != "@venv/Scripts/python.exe", [get(o, "creation.application")])


def ev_wheel_dist(key, o, p, A):
    w = p["wheels"][key]
    obs = get(o, "preflight.wheels")
    obs = MISSING if obs is MISSING else obs.get(w["wheel"], MISSING)
    A.eq("wheel.sha256", w["sha256"], MISSING if obs is MISSING else obs.get("sha256", MISSING))
    A.eq("wheel.bytes", w["bytes"], MISSING if obs is MISSING else obs.get("bytes", MISSING))
    d = get(o, "metadata.distributions")
    A.eq("installed.version", w["version"], MISSING if d is MISSING else d.get(w["distribution"], {"state": "absent"}))


def ev_model_revision(key, o, p, A):
    A.eq("revision_witness", [p["model_revision"]], get(o, "preflight.model_revisions"))


def ev_forbidden_spec(key, o, p, A):
    name = key.rsplit(".", 1)[1]
    fs = get(o, "metadata.find_spec")
    A.eq("find_spec", {"state": "absent"}, MISSING if fs is MISSING else fs.get(name, MISSING))


def ev_pip(key, o, p, A):
    d = get(o, "metadata.distributions")
    A.eq("version", "25.0.1", MISSING if d is MISSING else d.get("pip", {"state": "absent"}))


def ev_closed_33(key, o, p, A):
    d = get(o, "metadata.distributions")
    for n, v in sorted(p["distributions"].items()):
        A.eq(f"dist.{n}", v, MISSING if d is MISSING else d.get(n, {"state": "absent"}))
    if d is MISSING:
        A.put("dist.closed", "U", 33, MISSING)
    else:
        for extra in sorted(set(d) - set(p["distributions"])):
            A.put(f"dist.extra.{extra}", "M", {"state": "absent"}, d[extra])
        A.eq("dist.count", 33, len(d))


def ev_wheelhouse(key, o, p, A):
    A.eq("wheel_count", p["wheel_count"], get(o, "preflight.wheel_count"))
    w = get(o, "preflight.wheels")
    A.eq("wheel_names", sorted(x["wheel"] for x in p["wheels"].values()), MISSING if w is MISSING else sorted(w))


def ev_pyvenv(key, o, p, A):
    cfg = get(o, "preflight.pyvenv_cfg")
    for f, v in p["pyvenv_cfg"].items():
        A.eq(f, v, MISSING if cfg is MISSING else cfg.get(f, MISSING))


def ev_pth(key, o, p, A):
    inv = get(o, "preflight.pth_inventory")
    for d, files in p["pth_inventory"].items():
        A.eq(f"pth.{d}", files, MISSING if inv is MISSING else inv.get(d, MISSING))
    if inv is not MISSING:
        for d in sorted(set(inv) - set(p["pth_inventory"])):
            if inv[d]:
                A.put(f"pth.extra_dir.{d}", "M", {}, inv[d])
    A.eq("customize_entries", [], get(o, "preflight.customize_entries"))
    A.eq("underscore_pth", [], get(o, "preflight.underscore_pth"))


def ev_base_site(key, o, p, A):
    A.eq("inventory", p["base_site_distributions"], get(o, "preflight.base_site_distributions"))
    A.true("excluded_from_sys_path", lambda sp: "@base/Lib/site-packages" not in sp, [get(o, "startup.sys_path")])


def ev_source_pin(key, o, p, A):
    A.true("source_files", lambda a, b: bool(a) and same(a, b),
           [get(o, "admission.source_files"), get(o, "preflight.source_files")])


def ev_roots_manifest(key, o, p, A):
    A.eq("manifest_sha256", p["roots_manifest_sha256"], get(o, "preflight.roots_manifest_sha256"))


def ev_env_key(key, o, p, A):
    name = key[len("cpu.env."):]
    exp = p["env"]["child_32"][name]
    if name == "PATH":
        exp = {"state": "present", "value": p["env"]["path_register_literal"]}
    A.eq("e_launch", exp, tagged(get(o, "launch_env"), name))
    A.eq("e_child", exp, tagged(get(o, "child_env"), name))


def keyset_atoms(A, prefix, expected_keys, observed_map):
    ks = keyset(observed_map)
    if ks is MISSING:
        A.put(prefix + ".closed", "U", sorted(expected_keys), MISSING)
        return
    for k in sorted(set(ks) - set(expected_keys)):
        A.put(f"{prefix}.extra.{k}", "M", {"state": "absent"}, observed_map[k])
    for k in sorted(set(expected_keys) - set(ks)):
        A.put(f"{prefix}.missing_key.{k}", "M", {"state": "present"}, {"state": "absent"})
    if set(ks) == set(expected_keys):
        A.put(prefix + ".closed", "P")


def ev_allowlist_31(key, o, p, A):
    orig = p["env"]["original_child_31"]
    keyset_atoms(A, "child", orig, get(o, "child_env"))
    keyset_atoms(A, "launch", orig + ["__PYVENV_LAUNCHER__"], get(o, "launch_env"))


def ev_allowlist_32(key, o, p, A):
    keyset_atoms(A, "child", list(p["env"]["child_32"]), get(o, "child_env"))
    keyset_atoms(A, "launch", list(p["env"]["launch_33"]), get(o, "launch_env"))


def ev_cache_os_18(key, o, p, A):
    ch, la, su = get(o, "child_env"), get(o, "launch_env"), get(o, "supervisor_env")
    for name, exp in p["env"]["child_32"].items():
        if name in p["env"]["os7"]:
            A.true(f"{name}.child_equals_supervisor", lambda c, s: same(c, s), [tagged(ch, name), tagged(su, name)])
            A.true(f"{name}.launch_equals_supervisor", lambda c, s: same(c, s), [tagged(la, name), tagged(su, name)])
        elif name in ("HF_HUB_DISABLE_TELEMETRY", "HF_HUB_DISABLE_XET", "PIP_NO_INDEX", "TEMP", "TMP", "HOME",
                      "USERPROFILE", "CUDA_CACHE_PATH", "TORCH_HOME", "TORCHINDUCTOR_CACHE_DIR", "XDG_CACHE_HOME"):
            A.eq(f"{name}.e_child", exp, tagged(ch, name))
            A.eq(f"{name}.e_launch", exp, tagged(la, name))


def ev_sentinels(key, o, p, A):
    for k in p["env"]["absent_child"]:
        A.eq(f"child.{k}", {"state": "absent"}, tagged(get(o, "child_env"), k))
    for k in p["env"]["absent_launch"]:
        A.eq(f"launch.{k}", {"state": "absent"}, tagged(get(o, "launch_env"), k))


def ev_hash_effective(key, o, p, A):
    fl = get(o, "startup.flags")
    for f, v in sorted(p["flags18"].items()):
        A.eq(f"flags.{f}", v, MISSING if fl is MISSING else fl.get(f, MISSING))
    exp = {"state": "present", "value": "0"}
    A.eq("e_launch.PYTHONHASHSEED", exp, tagged(get(o, "launch_env"), "PYTHONHASHSEED"))
    A.eq("e_child.PYTHONHASHSEED", exp, tagged(get(o, "child_env"), "PYTHONHASHSEED"))


def module_atoms(A, p, mods):
    if mods is MISSING:
        A.put("modules.inventory", "U", "sys.modules origin map", MISSING)
        return
    roots = p["modules"]["allowed_roots"]
    for name in sorted(mods):
        origin = mods[name]
        if origin is None:
            A.put(f"module.{name}.origin", "U", roots, None)
        elif origin in ("built-in", "frozen") or any(r.endswith("/") and origin.startswith(r) for r in roots):
            A.put(f"module.{name}.origin", "P")
        else:
            A.put(f"module.{name}.origin", "M", roots, origin)


def ev_import_resolution(key, o, p, A):
    s = p["sys"]
    for f in ("executable", "base_executable", "orig_argv0", "prefix", "exec_prefix", "base_prefix", "base_exec_prefix"):
        A.eq(f"sys.{f}", s[f], get(o, "startup." + f))
    sp = get(o, "startup.sys_path")
    if sp is MISSING:
        A.put("sys_path", "U", s["sys_path"], MISSING)
    else:
        for i in range(max(len(sp), len(s["sys_path"]))):
            A.eq(f"sys_path.{i}", s["sys_path"][i] if i < len(s["sys_path"]) else {"state": "absent"},
                 sp[i] if i < len(sp) else {"state": "absent"})
    mods = get(o, "startup.modules")
    module_atoms(A, p, mods)
    for f in ("sitecustomize", "usercustomize", "torch"):
        A.true(f"module.{f}.absent", lambda m: f not in m, [mods])


def ev_inventory(key, o, p, A):
    E = p["custody"]["expected_members"]
    I, R = get(o, "custody.sealed"), get(o, "custody.read")
    disk = get(o, "custody.present_on_disk")
    if I is MISSING:
        A.put("inventory.sealed", "U", E, MISSING)
    else:
        for k in sorted(set(E) - set(I)):
            A.put(f"inventory.omit.{k}", "M", "sealed", "not sealed")
            if disk is not MISSING and k in disk:
                A.put(f"inventory.unsealed.{k}", "M", "absent or sealed", "present on disk, unsealed")
        for k in sorted(set(I) - set(E)):
            A.put(f"inventory.extra.{k}", "M", "not expected", "sealed")
        if len(set(I)) != len(I):
            A.put("inventory.duplicate_keys", "M", "unique", sorted(I))
    if R is MISSING or I is MISSING:
        A.put("read.list", "U", "scorer read list", MISSING)
    else:
        for k in sorted(set(I) - set(R)):
            A.put(f"read.missing.{k}", "M", "read", "not read")
        for k in sorted(set(R) - set(I)):
            A.put(f"read.extra.{k}", "M", "not read", "read")
    A.eq("seal.hmac", True, get(o, "custody.hmac_valid"))
    seal = get(o, "custody.seal")
    A.true("seal.binding", lambda sc, sh, su, n, ci, ch, u: same(sc, ci) and same(sh, ch) and su == u and n is True,
           [get(o, "custody.seal.caller"), get(o, "custody.seal.child"), get(o, "custody.seal.unit"),
            get(o, "custody.seal.nonce_matches"), get(o, "creation.caller_instance"),
            get(o, "creation.returned_instance"), get(o, "unit")] if seal is not MISSING else [MISSING])
    scope = [] if I is MISSING else sorted(set(I) & set(E))   # corrigenda C3: custody over I intersect E
    child = get(o, "creation.returned_instance")
    C = p["custody"]
    idents = []
    for k in scope:
        m = get(o, "custody.members")
        m = MISSING if m is MISSING else m.get(k, MISSING)
        f = (lambda x: MISSING if m is MISSING else m.get(x, MISSING))
        pre = f"member.{k}."
        A.true(pre + "writer", lambda w, c: same(w, c), [f("writer_instance"), child])
        A.eq(pre + "disposition", C["writer_disposition"], f("disposition"))
        A.eq(pre + "share", C["writer_share"], f("share"))
        A.eq(pre + "flushed", True, f("flushed"))
        A.true(pre + "view_before_close", lambda t, c: t <= c, [f("transfer_at"), f("writer_closed_at")])
        A.true(pre + "identity_chain", lambda a, b, c: same(a, b) and same(b, c),
               [f("worker_identity"), f("supervisor_identity"), f("scorer_identity")])
        A.eq(pre + "scorer_share", C["scorer_share"], f("scorer_share"))
        A.true(pre + "overlap", lambda a, b, c, d: a <= b <= c <= d,
               [f("supervisor_held_from"), f("scorer_open_at"), f("scorer_close_at"), f("supervisor_held_until")])
        A.eq(pre + "links", C["links"], f("links"))
        A.eq(pre + "filesystem", C["filesystem"], f("filesystem"))
        A.true(pre + "sha_chain", lambda a, b, c: isinstance(a, str) and bool(HEX64.match(a)) and a == b == c,
               [f("worker_sha256"), f("seal_sha256"), f("scorer_sha256")])
        A.eq(pre + "write_denied", C["sharing_violation"], f("write_probe_error"))
        if f("worker_identity") is not MISSING:
            idents.append(json.dumps(f("worker_identity")))
    if len(idents) != len(set(idents)):
        A.put("physical.unique_objects", "M", "distinct", idents)
    elif scope:
        A.put("physical.unique_objects", "P")


def ev_guard_key(key, o, p, A):
    exp = {"state": "present", "value": p["guard"]["value"]}
    A.eq("e_launch", exp, tagged(get(o, "launch_env"), p["guard"]["key"]))
    A.eq("e_child", exp, tagged(get(o, "child_env"), p["guard"]["key"]))


def ev_pth_branch(key, o, p, A):
    mods = get(o, "startup.modules")
    for f in ("_distutils_hack", "sitecustomize", "usercustomize"):
        A.true(f"module.{f}.absent", lambda m: f not in m, [mods])
    A.true("forbidden_modules.absent", lambda m: not any(n.split(".")[0] in p["modules"]["forbidden"] for n in m), [mods])
    A.eq("meta_path", p["sys"]["meta_path"], get(o, "startup.meta_path"))
    A.eq("path_hooks", p["sys"]["path_hooks"], get(o, "startup.path_hooks"))
    inv = get(o, "preflight.pth_inventory")
    if inv is not MISSING and not all(d in inv for d in p["pth_inventory"]):
        inv = MISSING
    A.eq("pth_inventory", p["pth_inventory"], MISSING if inv is MISSING else {d: inv[d] for d in p["pth_inventory"]})


def ev_path_concrete(key, o, p, A):
    v = get(o, "admission.path_value")
    A.true("frozen_concrete", lambda x: isinstance(x, str) and bool(x) and "%" not in x, [v])
    exp = MISSING if v is MISSING else {"state": "present", "value": v}
    for side in ("launch_env", "child_env"):
        obs = tagged(get(o, side), "PATH")
        if exp is MISSING:
            A.put(f"{side}.PATH", "U", "admission path_value", obs)
        else:
            A.eq(f"{side}.PATH", exp, obs)


def ev_os_frozen(key, o, p, A):
    fr = get(o, "admission.os7")
    for name in p["env"]["os7"]:
        e = MISSING if fr is MISSING else fr.get(name, MISSING)
        for side in ("child_env", "supervisor_env"):
            obs = tagged(get(o, side), name)
            if e is MISSING:
                A.put(f"{name}.{side}", "U", "admission os7 value", obs)
            else:
                A.eq(f"{name}.{side}", e, obs)


EVAL = {
    "stage0_receipt": ev_stage0_receipt, "writer.scope": ev_writer_scope, "limits": ev_limits,
    "cpu.route_rehearsal": ev_route, "static_pin": ev_static_pin, "static.python.base_exe": ev_base_exe,
    "static.python.venv_launcher": ev_venv_launcher, "static_wheel_dist": ev_wheel_dist,
    "static.model_revision": ev_model_revision, "forbidden_spec": ev_forbidden_spec,
    "static.dist.pip": ev_pip, "static.dist.closed_set_33": ev_closed_33,
    "static.wheelhouse.32_wheels": ev_wheelhouse, "static.venv.pyvenv_cfg": ev_pyvenv,
    "static.venv.pth_inventory": ev_pth, "static.venv.base_site_packages_inventory": ev_base_site,
    "cpu.entry.stage1a_source_pin": ev_source_pin, "cpu.entry.coordinator_roots_manifest": ev_roots_manifest,
    "env_key": ev_env_key, "cpu.env.closed_allowlist_31": ev_allowlist_31,
    "cpu.env.cache_and_os_keys_18": ev_cache_os_18, "cpu.env.forbidden_absent_sentinels": ev_sentinels,
    "cpu.hash_effective": ev_hash_effective, "cpu.import_resolution": ev_import_resolution,
    "cpu.original_inventory": ev_inventory,
    "cpu.env.SETUPTOOLS_USE_DISTUTILS": ev_guard_key, "cpu.env.closed_allowlist_32": ev_allowlist_32,
    "cpu.startup.pth_branch": ev_pth_branch, "cpu.env.PATH_concrete": ev_path_concrete,
    "cpu.env.os_passthrough_frozen": ev_os_frozen,
}


def worst(statuses):
    return min(statuses, key=RANK.__getitem__) if statuses else "P"


def score_unit(o, p):
    obligations, conflicts, missing, findings = {}, [], [], []
    for ob in p["obligations"]:
        if ob["route_level"]:
            obligations[ob["key"]] = {"status": "route_level"}
            continue
        A = Atoms()
        EVAL[ob["group"]](ob["key"], o, p, A)
        st = worst([x["s"] for x in A.a.values()])
        obligations[ob["key"]] = {"status": st, "decision_scope": ob["decision_scope"], "atoms": A.a}
        if ob["decision_scope"]:
            for name in sorted(A.a):
                full = f"{ob['key']}::{name}"
                if A.a[name]["s"] == "M":
                    conflicts.append(full)
                    findings.append(full)
                elif A.a[name]["s"] == "U":
                    missing.append(full)
                    findings.append(full)
    dec = [v["status"] for k, v in obligations.items() if v.get("decision_scope")]
    orig = [v["status"] for ob, v in zip(p["obligations"], obligations.values())
            if ob["source"].startswith("register-r2") and not ob["route_level"]]
    return {"unit": get(o, "unit"), "verdict": worst(dec), "verdict_original_register_rows": worst(orig),
            "decision_obligations": len(dec), "status_counts": {s: dec.count(s) for s in "PMU"},
            "conflict_keys": conflicts, "missing_keys": missing,
            "first_conflict": conflicts[0] if conflicts else None,
            # plan.diagnostics: first_finding = min over (X union U) in obligation order, then atom name.
            # (Fixed after selftest-01: the frozen code returned the first conflict whenever one existed.)
            "first_finding": findings[0] if findings else None,
            "original_register_nonP": {ob["key"]: obligations[ob["key"]]["status"] for ob in p["obligations"]
                                       if ob["source"].startswith("register-r2") and not ob["route_level"]
                                       and obligations[ob["key"]]["status"] != "P"},
            "obligations": obligations}


def route_summary(units, controls):
    out = {}
    by = {u["unit"]: u for u in units}
    inst = [json.dumps(u["_child"]) for u in units if u["_child"] is not MISSING]
    out["distinct_process_instances"] = ("U" if len(inst) < len(units) else
                                         ("P" if len(set(inst)) == len(inst) else "M"))
    objs = [json.dumps(x) for u in units for x in u["_objects"]]
    out["distinct_original_objects"] = "P" if len(set(objs)) == len(objs) else "M"
    if controls:
        match = {}
        for uid, rec in controls.items():
            u = by.get(uid)
            if u is None:
                match[uid] = {"status": "U", "reason": "unit not attempted"}
                continue
            c, m = set(u["conflict_keys"]), set(u["missing_keys"])
            must_c, may_c = set(rec.get("must_conflicts", [])), set(rec.get("may_conflicts", []))
            must_m = set(rec.get("must_missing", []))
            ok = (u["verdict"] == rec["verdict"] and must_c <= c and c <= must_c | may_c and m == must_m)
            match[uid] = {"status": "P" if ok else "M", "verdict": u["verdict"],
                          "unexpected_conflicts": sorted(c - must_c - may_c),
                          "absent_required_conflicts": sorted(must_c - c),
                          "missing_diff": sorted(m ^ must_m)}
        out["control_records"] = match
        out["stage1a_route_verdict"] = worst([match[k]["status"] for k in match] +
                                             [out["distinct_process_instances"], out["distinct_original_objects"]])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--obs", action="append", required=True)
    ap.add_argument("--controls", help="units.json with frozen per-unit records")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    p = json.loads(Path(a.profile).read_bytes())
    results = []
    for f in a.obs:
        o = json.loads(Path(f).read_bytes())
        r = score_unit(o, p)
        r["_child"] = get(o, "creation.returned_instance")
        r["_objects"] = [m.get("worker_identity") for m in (get(o, "custody.members") or {}).values()
                         if isinstance(m, dict) and "worker_identity" in m] if get(o, "custody.members") is not MISSING else []
        results.append(r)
    controls = None
    if a.controls:
        controls = json.loads(Path(a.controls).read_bytes())["units"]
    summary = route_summary(results, controls)
    for r in results:
        r.pop("_child"), r.pop("_objects")
    out = {"schema": "wp47-claude-check/1", "profile_sources": p["sources"], "units": results, "route": summary}
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({r["unit"]: [r["verdict"], len(r["conflict_keys"]), len(r["missing_keys"])] for r in results}),
          json.dumps({k: v for k, v in summary.items() if k != "control_records"}))


if __name__ == "__main__":
    main()
