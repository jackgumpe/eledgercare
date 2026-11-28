"""Inert, non-Q0 development fixture D1 (outside the five-unit count).

Builds a fresh synthetic venv in reviewer-owned scratch whose site-packages holds a .pth with the
same statement structure as Q0 distutils-precedence.pth (written here, not copied) and a synthetic
marker package named _distutils_hack that only sets attributes on sys. Launches the base CPython
directly with __PYVENV_LAUNCHER__, the frozen argv a* = (-s -P -B -u), and variants, and records
whether the guarded import ran, venv selection, flags and launcher consumption.

    python -I -S -B dev_pth_smoke.py --manifest <private roots.json> --scratch <new owned dir> --out <file>
No Q0 file is read, imported or executed.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from roots import Roots  # noqa: E402

PTH = ("import os; var = 'SETUPTOOLS_USE_DISTUTILS'; enabled = os.environ.get(var, 'local') == 'local'; "
       "enabled and __import__('_distutils_hack').add_shim(); \n")
MARKER = "import sys\nsys._wp47_marker_imported = True\ndef add_shim():\n    sys._wp47_shim_added = True\n"
PROBE = r'''
import json, os, sys
f = sys.flags
flags = {k: getattr(f, k) for k in dir(f) if not k.startswith("_")
         and k not in ("count", "index", "n_fields", "n_sequence_fields", "n_unnamed_fields")}
print(json.dumps({
  "prefix": sys.prefix, "base_prefix": sys.base_prefix, "exec_prefix": sys.exec_prefix,
  "executable": sys.executable, "base_executable": sys._base_executable, "orig_argv0": sys.orig_argv[0],
  "path": list(sys.path), "flags": flags,
  "marker_imported": bool(getattr(sys, "_wp47_marker_imported", False)),
  "shim_added": bool(getattr(sys, "_wp47_shim_added", False)),
  "distutils_hack_in_modules": "_distutils_hack" in sys.modules,
  "meta_path": [type(m).__module__ + "." + type(m).__qualname__ if not isinstance(m, type) else m.__module__ + "." + m.__qualname__ for m in sys.meta_path],
  "launcher_in_child_env": "__PYVENV_LAUNCHER__" in os.environ,
  "key_in_child_env": os.environ.get("SETUPTOOLS_USE_DISTUTILS"),
  "site_loaded": "site" in sys.modules}, sort_keys=True))
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    r = Roots(a.manifest)
    base = r.path("@base")
    scratch = Path(a.scratch)
    scratch.mkdir(parents=False, exist_ok=False)
    venv = scratch / "synvenv"
    sp = venv / "Lib" / "site-packages"
    (sp / "_distutils_hack").mkdir(parents=True)
    (venv / "Scripts").mkdir()
    (venv / "pyvenv.cfg").write_text(f"home = {base}\ninclude-system-site-packages = false\nversion = 3.12.10\n",
                                     encoding="utf-8")
    (sp / "synthetic-precedence.pth").write_text(PTH, encoding="utf-8")
    (sp / "_distutils_hack" / "__init__.py").write_text(MARKER, encoding="utf-8")
    probe_dir = scratch / "probe"
    probe_dir.mkdir()
    probe = probe_dir / "probe.py"
    probe.write_text(PROBE, encoding="utf-8")
    launcher = str(venv / "Scripts" / "python.exe")  # file intentionally absent: path is only a selector
    common = {k: os.environ[k] for k in ("SystemRoot", "windir", "OS", "ComSpec", "NUMBER_OF_PROCESSORS",
                                         "PROCESSOR_ARCHITECTURE", "PATHEXT") if k in os.environ}
    common.update(PYTHONHASHSEED="0", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1",
                  PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1", TEMP=str(scratch), TMP=str(scratch),
                  __PYVENV_LAUNCHER__=launcher)
    astar = ["-s", "-P", "-B", "-u"]
    variants = [
        ("V1_old_profile_no_key", astar, None),
        ("V2_key_stdlib", astar, "stdlib"),
        ("V3_c01_I_key_stdlib", ["-I"] + astar, "stdlib"),
        ("V4_c01_I_no_key", ["-I"] + astar, None),
        ("V5_key_empty", astar, ""),
        ("V6_key_local", astar, "local"),
        ("V7_key_STDLIB_case", astar, "STDLIB"),
    ]
    results = {}
    for name, args, key in variants:
        env = dict(common)
        if key is not None:
            env["SETUPTOOLS_USE_DISTUTILS"] = key
        p = subprocess.run([str(base / "python.exe")] + args + [str(probe)], env=env, cwd=str(probe_dir),
                           capture_output=True, text=True, encoding="utf-8", timeout=30)
        rec = {"argv_flags": args, "key": key, "exit": p.returncode, "stderr_bytes": len(p.stderr)}
        if p.returncode == 0:
            o = json.loads(p.stdout)
            def sym(x):
                s = str(x)
                for root, tag in ((str(venv), "<synvenv>"), (str(probe_dir), "<probe>"), (str(base), "@base")):
                    if s.lower().startswith(root.lower()):
                        return tag + s[len(root):].replace("\\", "/")
                return "<other>"
            for k in ("prefix", "base_prefix", "exec_prefix", "executable", "base_executable", "orig_argv0"):
                o[k] = sym(o[k])
            o["path"] = [sym(x) for x in o["path"]]
            rec.update(o)
        else:
            rec["stderr_tail"] = p.stderr[-400:]
        results[name] = rec
    out = {"schema": "wp47-claude-dev-fixture-D1/1", "outside_five_unit_count": True, "q0_touched": False,
           "pth_text": PTH, "results": results}
    Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    for k, v in results.items():
        print(k, v.get("exit"), "marker", v.get("marker_imported"), "prefix", v.get("prefix"),
              "exe", v.get("executable"), "launcher_env", v.get("launcher_in_child_env"))


if __name__ == "__main__":
    main()
