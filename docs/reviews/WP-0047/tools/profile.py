"""Build the reviewer's frozen Stage-1a expected profile from Stage-0 sources only.

eld-rd-reviewer, independent of the observer author. Inputs: WP-0046 register-r2.json (the 105
Pi_1a rows), WP-0047 roots-commitments.json (coordinator static intake), and the explicit
amendments declared below. No observer source or peer prediction is read.

    python -I -S -B profile.py --out ../expectations/profile.json
"""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
REGISTER = REPO / "docs" / "research" / "WP-0046" / "register-r2.json"
COMMIT = REPO / "docs" / "coordination" / "WP-0047" / "roots-commitments.json"

ASTAR = ["-s", "-P", "-B", "-u"]
GUARD_KEY = "SETUPTOOLS_USE_DISTUTILS"
GUARD_VALUE = "stdlib"
# R-F3: concrete PATH proposal = worker43 env_for PATH without its first (@venv/Scripts) entry.
PATH_CONCRETE = "C:\\Windows\\System32;C:\\Windows"
OS7 = ["SystemRoot", "windir", "OS", "ComSpec", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "PATHEXT"]
META_PATH = ["_frozen_importlib.BuiltinImporter", "_frozen_importlib.FrozenImporter",
             "_frozen_importlib_external.PathFinder"]
PATH_HOOKS = ["zipimport.zipimporter",
              "_frozen_importlib_external.FileFinder.path_hook.<locals>.path_hook_for_FileFinder"]
SYS_PATH = ["@base/python312.zip", "@base/DLLs", "@base/Lib", "@base", "@venv", "@venv/Lib/site-packages"]
ALLOWED_MODULE_ROOTS = ["built-in", "frozen", "@base/Lib/", "@base/DLLs/", "@source/"]
FORBIDDEN_MODULES = ["_distutils_hack", "sitecustomize", "usercustomize", "torch", "numpy", "transformers",
                     "setuptools", "distutils", "psutil", "pypdfium2", "PIL", "safetensors", "tokenizers"]

# Groups decide which evaluator in check.py scores the row.
def group_of(key):
    if key in ("route.design", "module.coverage", "plan.static_consistency", "plan.loss_model", "plan.diagnostics"):
        return "stage0_receipt"
    if key in ("writer.scope", "limits"):
        return key
    if key.startswith("static.model.") or key.startswith("static.runtime.") or key.startswith("static.local_closure.") \
            or key.startswith("static.input."):
        return "static_pin"
    if key.startswith("static.dist.") and key not in ("static.dist.pip", "static.dist.closed_set_33",
                                                     "static.dist.triton", "static.dist.flash_attn",
                                                     "static.dist.xformers"):
        return "static_wheel_dist"
    if key in ("static.dist.triton", "static.dist.flash_attn", "static.dist.xformers"):
        return "forbidden_spec"
    if key.startswith("cpu.env.") and key not in ("cpu.env.closed_allowlist_31", "cpu.env.cache_and_os_keys_18",
                                                  "cpu.env.forbidden_absent_sentinels"):
        return "env_key"
    return key  # dedicated evaluator


CLASSIFICATION_NOTES = {
    "cpu.env.closed_allowlist_31": ("contrary_under_declared_amendment",
        "Original 31-key child set. With the declared guard key the child holds 32 keys, so this row is "
        "expected M on every unit and is superseded for the decision by A2 cpu.env.closed_allowlist_32. "
        "Without the key the row would pass but cpu.import_resolution/A3 would be M (_distutils_hack "
        "imported). No Stage-1a environment satisfies the original rows jointly (preflight claim C1)."),
    "cpu.env.PATH": ("contrary_comparator_R-F3",
        "Literal '%SystemRoot%/System32;%SystemRoot%' under strict equality. CreateProcessW does not expand "
        "%VAR% references in lpEnvironment, so the child observes exactly what the supervisor passes. The row "
        "passes only if the literal template is passed (a non-functional PATH entry). Superseded for the "
        "decision by A4 cpu.env.PATH_concrete."),
    "cpu.controls.stage1a_3_live_controls": ("contrary_record_amended",
        "Register c01 record lists 3 conflict keys; -I prepended to a* changes 4 sys.flags fields "
        "(isolated too) and the interpreter-option atom. Full-record match against the register text would "
        "fail on a correct control. Amended records frozen in controls below. Route-level row."),
    "cpu.env.cache_and_os_keys_18": ("bound_relational_plus_A5",
        "8 path keys and 3 offline flags exact; 7 OS keys equal to the supervisor's own value (relational, "
        "R-F4). A5 adds the concrete values frozen at admission."),
    "static.venv.pyvenv_cfg": ("bound_by_coordinator_intake",
        "Hard item resolved: 328 bytes, sha256 351dd698...; reviewer re-read confirms home=@base, "
        "include-system-site-packages=false, version=3.12.10."),
    "static.venv.pth_inventory": ("bound_by_coordinator_intake",
        "Hard item resolved: exactly one .pth across processed site dirs: @venv/Lib/site-packages/"
        "distutils-precedence.pth (151 bytes, sha256 2638ce9e...); @venv root has none; no customize "
        "modules or ._pth files anywhere in the search space."),
    "cpu.entry.coordinator_roots_manifest": ("bound_by_commitment",
        "Hard item resolved for this route: private manifest sha256 equals the public commitment."),
    "cpu.entry.stage1a_source_pin": ("pending_candidate_freeze",
        "Hard item: binds at the author's frozen Stage-1a source and the coordinator admission."),
    "limits": ("pending_admission", "Ceilings frozen; release owner admission pending."),
    "cpu.route_rehearsal": ("pending_candidate_freeze", "Witness atoms frozen here; source pending."),
    "cpu.import_resolution": ("pending_candidate_freeze",
        "Per-origin atoms (R-F6) frozen here: sys_path.<i>, module.<name>.origin, dist.<name>."),
    "cpu.original_inventory": ("pending_candidate_freeze",
        "Member custody evaluated over I intersect E (corrigenda C3; R-F2)."),
    "static.model_revision": ("bound_static_confirmed",
        "Witness: first line of all huggingface .metadata files under @model/.cache."),
    "plan.diagnostics": ("bound_stage0_receipt",
        "Order-integrity and P3/L3 conventions (R-F8) are not exercised by Stage-1a atoms; deferred."),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    raw = REGISTER.read_bytes()
    reg = json.loads(raw)
    commit = json.loads(COMMIT.read_bytes())
    rows = [("entries", e) for e in reg["entries"]] + [("extended_obligations", e) for e in reg["extended_obligations"]]
    scope = [(src, e) for src, e in rows if str(e["direct_stock_stage"]) in ("0", "1a")]
    assert len(scope) == 105, len(scope)
    by = {e["key"]: e for _, e in scope}

    flags18 = by["cpu.hash_effective"]["expected"]["sys_flags_18_exact_typed"]
    allow31 = by["cpu.env.closed_allowlist_31"]["expected"]["exact_child_allowlist_31"]
    assert len(allow31) == 31
    env_child = {}
    for k in by:
        if k.startswith("cpu.env.") and "e_child" in by[k]["expected"]:
            env_child[k[len("cpu.env."):]] = by[k]["expected"]["e_child"]
    c18 = by["cpu.env.cache_and_os_keys_18"]["expected"]
    for grp in ("offline_flags_3", "per_unit_paths_8"):
        env_child.update(c18[grp])
    for k in OS7:
        env_child[k] = {"state": "present", "value": "@supervisor_os_value"}
    env_child[GUARD_KEY] = {"state": "present", "value": GUARD_VALUE}
    assert set(env_child) == set(allow31) | {GUARD_KEY}, sorted(set(env_child) ^ (set(allow31) | {GUARD_KEY}))
    env_launch = dict(env_child)
    env_launch["__PYVENV_LAUNCHER__"] = {"state": "present", "value": "@venv/Scripts/python.exe"}
    sentinels = by["cpu.env.forbidden_absent_sentinels"]["expected"]

    static_pins = {}
    for k, e in by.items():
        x = e["expected"]
        if k.startswith("static.model.") and k != "static.model_revision":
            static_pins[k] = {"sha256": x["sha256"], "bytes": x["bytes"]}
        elif k.startswith("static.runtime."):
            static_pins[k] = {"sha256": x["sha256"]}
        elif k.startswith("static.local_closure."):
            static_pins[k] = {"sha256": x["git_source_sha256"]}
        elif k.startswith("static.input."):
            static_pins[k] = {"sha256": x["sha256"]}
        elif k.startswith("static.python."):
            static_pins[k] = {"sha256": x["sha256"]}
    wheels = {}
    for k, e in by.items():
        x = e["expected"]
        if k.startswith("static.dist.") and "wheel" in x:
            wheels[k] = {"distribution": x["distribution"], "version": x["version"], "wheel": x["wheel"],
                         "sha256": x["wheel_sha256"], "bytes": x["wheel_size_bytes"]}
    assert len(wheels) == 32
    dists = by["static.dist.closed_set_33"]["expected"]["normalized_map_pep503"]
    assert len(dists) == 33

    live_metadata = {"static.dist.pip", "static.dist.closed_set_33", "static.dist.triton", "static.dist.flash_attn",
                     "static.dist.xformers", "static.venv.base_site_packages_inventory"}
    obligations = []
    for order, (src, e) in enumerate(scope):
        k = e["key"]
        if k in live_metadata:
            default = ("bound_static_predicted_live",
                       "Static METADATA/listing read agrees now; the child-side observation is still pending.")
        elif k.startswith("static."):
            default = ("bound_static_confirmed", "Re-hashed read-only by the reviewer; equal to the pin.")
        elif str(e["direct_stock_stage"]) == "0":
            default = ("bound_stage0_receipt", "")
        else:
            default = ("bound_live_expectation_frozen", "")
        cls, note = CLASSIFICATION_NOTES.get(k, default)
        obligations.append({"order": order, "key": k, "source": f"register-r2:{src}[{e['index']}]",
                            "stage": str(e["direct_stock_stage"]), "group": group_of(k),
                            "register_binding_status": e["binding_status"], "classification": cls,
                            "note": note,
                            "route_level": k == "cpu.controls.stage1a_3_live_controls",
                            "decision_scope": k not in ("cpu.env.closed_allowlist_31", "cpu.env.PATH",
                                                        "cpu.controls.stage1a_3_live_controls")})
    amendments = [
        ("A1", "cpu.env.SETUPTOOLS_USE_DISTUTILS",
         "Declared new launch/child key present('stdlib'). Distinct from the historical stock profile "
         "(worker43 env_for has no such key, so historical stock startup imported _distutils_hack)."),
        ("A2", "cpu.env.closed_allowlist_32",
         "Closed child key set = original 31 + SETUPTOOLS_USE_DISTUTILS (32); launch set = 32 + "
         "__PYVENV_LAUNCHER__ (33). Every other key absent."),
        ("A3", "cpu.startup.pth_branch",
         "Startup closure: _distutils_hack, sitecustomize, usercustomize absent from sys.modules; "
         "sys.meta_path and sys.path_hooks equal the stdlib closed lists; observed .pth inventory equals "
         "the bound inventory."),
        ("A4", "cpu.env.PATH_concrete",
         "R-F3: PATH equals one concrete frozen string with no '%' (proposal: worker43 PATH minus its "
         "@venv/Scripts entry)."),
        ("A5", "cpu.env.os_passthrough_frozen",
         "R-F4: the 7 OS keys equal concrete values frozen in the admission record, and equal the "
         "supervisor's own values."),
    ]
    for i, (aid, k, note) in enumerate(amendments):
        obligations.append({"order": 105 + i, "key": k, "source": f"reviewer-amendment:{aid}", "stage": "1a",
                            "group": k, "register_binding_status": None, "classification": "declared_amendment",
                            "note": note, "route_level": False, "decision_scope": True})

    profile = {
        "schema": "wp47-claude-profile/1", "author": "eld-rd-reviewer",
        "sources": {"register_r2_sha256": hashlib.sha256(raw).hexdigest(),
                    "roots_commitments_sha256": hashlib.sha256(COMMIT.read_bytes()).hexdigest()},
        "astar": ASTAR, "flags18": flags18, "guard": {"key": GUARD_KEY, "value": GUARD_VALUE},
        "env": {"child_32": env_child, "launch_33": env_launch, "original_child_31": allow31,
                "absent_child": sentinels["e_child_must_be_absent"],
                "absent_launch": sentinels["e_launch_must_be_absent"],
                "os7": OS7, "path_register_literal": by["cpu.env.PATH"]["expected"]["e_child"]["value"],
                "path_concrete_proposal": PATH_CONCRETE},
        "sys": {"executable": "@venv/Scripts/python.exe", "base_executable": "@base/python.exe",
                "orig_argv0": "@base/python.exe", "prefix": "@venv", "exec_prefix": "@venv",
                "base_prefix": "@base", "base_exec_prefix": "@base", "sys_path": SYS_PATH,
                "meta_path": META_PATH, "path_hooks": PATH_HOOKS},
        "modules": {"allowed_roots": ALLOWED_MODULE_ROOTS, "forbidden": FORBIDDEN_MODULES},
        "distributions": dists, "base_site_distributions": {"pip": "25.0.1"},
        "forbidden_specs": ["triton", "flash_attn", "xformers"],
        "static_pins": static_pins, "wheels": wheels, "wheel_count": 32,
        "model_revision": by["static.model_revision"]["expected"]["value"],
        "pyvenv_cfg": {"sha256": commit["static_q0_intake"]["pyvenv.cfg"]["sha256"],
                       "bytes": commit["static_q0_intake"]["pyvenv.cfg"]["bytes"],
                       "home": "@base", "include-system-site-packages": "false", "version": "3.12.10"},
        "pth_inventory": {"@venv": {}, "@venv/Lib/site-packages": {
            "distutils-precedence.pth": commit["static_q0_intake"]["distutils-precedence.pth"]["sha256"]}},
        "roots_manifest_sha256": commit["roles"]["claude"]["manifest_sha256"],
        "creation": {"application": "@base/python.exe", "flags": 0x08000006, "inherit": False,
                     "job_limit_flags_required": [0x2000, 0x0200], "job_memory_limit": 536870912},
        "tokens": {"integrity_rid": 8192, "elevated": 0, "effective_admin": False},
        "custody": {"expected_members": by["cpu.original_inventory"]["expected"]["expected_member_keys_per_unit"],
                    "writer_disposition": "CREATE_NEW", "writer_share": "FILE_SHARE_READ",
                    "scorer_share": "FILE_SHARE_READ", "links": 1, "filesystem": "NTFS",
                    "sharing_violation": 32},
        "limits": by["limits"]["expected"]["stage1a_pure_stdlib_ceilings"],
        "obligations": obligations,
        "counts": {"original_pi_1a": 105, "amendments": len(amendments),
                   "decision_scope": sum(o["decision_scope"] for o in obligations),
                   "superseded_or_route_level": [o["key"] for o in obligations if not o["decision_scope"]]},
    }
    Path(a.out).write_text(json.dumps(profile, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(profile["counts"]))


if __name__ == "__main__":
    main()
