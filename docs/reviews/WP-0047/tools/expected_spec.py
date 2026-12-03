"""Hand-specified expectations (data only). Imports no checker code and runs nothing.

eld-rd-reviewer. Writes ../fixtures/expected.json and ../expectations/units.json.
Each entry is the reviewer's reasoning about the exact atoms a one-cause perturbation must change.
    python -I -S -B expected_spec.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = "cpu.hash_effective::flags."
FLAGS = ["bytes_warning", "debug", "dev_mode", "dont_write_bytecode", "hash_randomization", "ignore_environment",
         "inspect", "int_max_str_digits", "interactive", "isolated", "no_site", "no_user_site", "optimize", "quiet",
         "safe_path", "utf8_mode", "verbose", "warn_default_encoding"]
FL = [F + f for f in FLAGS]
PAY = "rehearsal-payload.bin"
INV = "cpu.original_inventory::"
C01 = [F + "hash_randomization", F + "ignore_environment", F + "isolated", F + "utf8_mode",
       "cpu.route_rehearsal::interpreter_options"]
OS7 = ["SystemRoot", "windir", "OS", "ComSpec", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "PATHEXT"]
STAGE0 = ["route.design", "writer.scope", "module.coverage", "limits", "plan.static_consistency", "plan.loss_model",
          "plan.diagnostics"]


def E(verdict, conflicts=(), missing=(), orig=None):
    rec = {"verdict": verdict, "conflict_keys": sorted(conflicts), "missing_keys": sorted(missing)}
    if orig is not None:
        rec["original_register_nonP"] = orig
    return rec


CASES = {
    "F00_standard": E("P", orig={"cpu.env.closed_allowlist_31": "M", "cpu.env.PATH": "M"}),
    "F01_c01_isolated": E("M", C01),
    "F02_c02_flags_omitted": E("U", missing=FL),
    "F03_c03_member_omitted": E("M", [INV + "inventory.omit." + PAY]),
    "F04_c03_member_unsealed_on_disk": E("M", [INV + "inventory.omit." + PAY, INV + "inventory.unsealed." + PAY]),
    "F05_old_31_key_profile": E("M", [
        "cpu.env.SETUPTOOLS_USE_DISTUTILS::e_child", "cpu.env.SETUPTOOLS_USE_DISTUTILS::e_launch",
        "cpu.env.closed_allowlist_32::child.missing_key.SETUPTOOLS_USE_DISTUTILS",
        "cpu.env.closed_allowlist_32::launch.missing_key.SETUPTOOLS_USE_DISTUTILS",
        "cpu.import_resolution::module._distutils_hack.origin", "cpu.startup.pth_branch::forbidden_modules.absent",
        "cpu.startup.pth_branch::meta_path", "cpu.startup.pth_branch::module._distutils_hack.absent"],
        orig={"cpu.env.PATH": "M", "cpu.import_resolution": "M"}),
    "F06_extra_PYTHONPATH": E("M", ["cpu.env.closed_allowlist_32::child.extra.PYTHONPATH",
                                    "cpu.env.forbidden_absent_sentinels::child.PYTHONPATH"]),
    "F07_empty_string_not_absent": E("M", [
        "cpu.env.closed_allowlist_32::child.extra.PYTHONWARNINGS", "cpu.env.closed_allowlist_32::launch.extra.PYTHONWARNINGS",
        "cpu.env.forbidden_absent_sentinels::child.PYTHONWARNINGS",
        "cpu.env.forbidden_absent_sentinels::launch.PYTHONWARNINGS"]),
    "F08_path_literal_template": E("M", ["cpu.env.PATH_concrete::frozen_concrete"],
                                   orig={"cpu.env.closed_allowlist_31": "M"}),
    "F09_stray_module_origin": E("M", ["cpu.import_resolution::module.yaml.origin"]),
    "F10_extra_distribution": E("M", ["static.dist.closed_set_33::dist.count",
                                      "static.dist.closed_set_33::dist.extra.pypdf"]),
    "F11_base_site_on_sys_path": E("M", ["cpu.import_resolution::sys_path.6",
                                         "static.venv.base_site_packages_inventory::excluded_from_sys_path"]),
    "F12_caller_mismatch": E("M", ["cpu.route_rehearsal::caller", INV + "seal.binding"]),
    "F13_worker_instance_mismatch": E("M", ["cpu.route_rehearsal::child_join"]),
    "F14_birth_outside_call": E("M", ["cpu.route_rehearsal::order.call_brackets_birth"]),
    "F15_scorer_identity_mismatch": E("M", [INV + "member." + PAY + ".identity_chain"]),
    "F16_scorer_share_write": E("M", [INV + "member.cut1a-metadata.json.scorer_share"]),
    "F17_missing_supervisor_identity": E("U", missing=[INV + "member." + PAY + ".identity_chain"]),
    "F18_missing_with_conflict": E("M", ["static.dist.closed_set_33::dist.count",
                                         "static.dist.closed_set_33::dist.extra.pypdf"], FL),
    "F19_worker_elevated": E("M", ["writer.scope::token.worker"]),
    "F20_non_filetime_clock": E("U", missing=["cpu.route_rehearsal::order.call_brackets_birth"]),
    "F21_os_passthrough_drift": E("M", ["cpu.env.os_passthrough_frozen::ComSpec.child_env",
                                        "cpu.env.os_passthrough_frozen::ComSpec.supervisor_env"]),
    "F22_sha_chain_mismatch": E("M", [INV + "member.cut1a-startup.json.sha_chain"]),
    "F23_hmac_invalid": E("M", [INV + "seal.hmac"]),
    "F24_pyvenv_cfg_digest": E("M", ["static.venv.pyvenv_cfg::sha256"]),
    "F25_extra_pth": E("M", ["static.venv.pth_inventory::pth.@venv/Lib/site-packages", "cpu.startup.pth_branch::pth_inventory"]),
    "F26_triton_present": E("M", ["static.dist.triton::find_spec"]),
    "F27_extra_meta_path_finder": E("M", ["cpu.startup.pth_branch::meta_path"]),
    "F28_unknown_module_origin": E("U", missing=["cpu.import_resolution::module._testmod.origin"]),
    "F29_c01_I_alone": E("M", C01 + [F + "dont_write_bytecode"]),
    "F30_duplicate_sealed_key": E("M", [INV + "inventory.duplicate_keys"]),
    "F31_admission_missing": E("U", missing=[k + "::receipt.reviewed_plan_digest" for k in STAGE0] + [
        "cpu.entry.stage1a_source_pin::source_files", "cpu.env.PATH_concrete::frozen_concrete",
        "cpu.env.PATH_concrete::child_env.PATH", "cpu.env.PATH_concrete::launch_env.PATH"] +
        [f"cpu.env.os_passthrough_frozen::{k}.{s}" for k in OS7 for s in ("child_env", "supervisor_env")]),
}
ALLP = {"u01": "P", "u02": "P", "c01": "P", "c02": "P", "c03": "P"}
ROUTES = {
    "R1_all_expected": {"distinct_process_instances": "P", "distinct_original_objects": "P", "controls": ALLP,
                        "stage1a_route_verdict": "P"},
    "R2_reused_instance": {"distinct_process_instances": "M", "distinct_original_objects": "P", "controls": ALLP,
                           "stage1a_route_verdict": "M"},
    "R3_c01_wrong_argv": {"distinct_process_instances": "P", "distinct_original_objects": "P",
                          "controls": dict(ALLP, c01="M"), "stage1a_route_verdict": "M"},
    "R4_c03_unattempted": {"distinct_process_instances": "P", "distinct_original_objects": "P",
                           "controls": dict(ALLP, c03="U"), "stage1a_route_verdict": "U"},
}
UNITS = {
    "u01": {"verdict": "P", "must_conflicts": [], "may_conflicts": [], "must_missing": []},
    "u02": {"verdict": "P", "must_conflicts": [], "may_conflicts": [], "must_missing": []},
    "c01": {"verdict": "M", "must_conflicts": sorted(C01), "may_conflicts": [], "must_missing": []},
    "c02": {"verdict": "U", "must_conflicts": [], "may_conflicts": [], "must_missing": sorted(FL)},
    "c03": {"verdict": "M", "must_conflicts": [INV + "inventory.omit." + PAY],
            "may_conflicts": [INV + "inventory.unsealed." + PAY], "must_missing": []},
}


def main():
    fx = {"schema": "wp47-claude-fixture-expected/1", "author": "eld-rd-reviewer", "frozen_before_execution": True,
          "status": "Hand-specified from the profile and the fixture perturbations before any run of check.py. "
                    "Blind to the observer author's sources and predictions.", "cases": CASES, "routes": ROUTES}
    (HERE.parent / "fixtures" / "expected.json").write_text(json.dumps(fx, indent=1, sort_keys=True) + "\n",
                                                           encoding="utf-8", newline="\n")
    units = {"schema": "wp47-claude-unit-records/1", "author": "eld-rd-reviewer", "frozen_before_exposure": True,
             "assumptions": {"c01_argv_options": ["-I", "-s", "-P", "-B", "-u"], "c03_omitted_member": PAY,
                             "c02_omission": "the startup receipt carries no sys.flags field",
                             "PATH": "one concrete string without % (A4); proposal C:\\Windows\\System32;C:\\Windows",
                             "guard_key": "SETUPTOOLS_USE_DISTUTILS=stdlib in launch and child env",
                             "evidence": "the observer emits every raw field of wp47-claude-obs/1; an absent "
                                         "witness yields U (plan.md section 4)"},
             "units": UNITS}
    (HERE.parent / "expectations" / "units.json").write_text(json.dumps(units, indent=1, sort_keys=True) + "\n",
                                                             encoding="utf-8", newline="\n")
    print(len(CASES), "cases", len(ROUTES), "routes", len(UNITS), "units")


if __name__ == "__main__":
    main()
