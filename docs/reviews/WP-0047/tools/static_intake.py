"""Read-only static intake of every Q0 startup input reachable before a Stage-1a worker script.

eld-rd-reviewer, independent of the observer author. Stdlib only; run as
    python -I -S -B static_intake.py --manifest <private roots.json> --out <file> [--skip-large]

It never imports, executes or writes anything under Q0 or the base installation. Files are
opened for reading only, streamed through SHA-256, and parsed with ast (no evaluation).
Output paths are symbolic (@base, @venv, ...); host paths never appear in the output.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import stat
import sys
import time
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from roots import Roots, REPO  # noqa: E402

STAGE0 = REPO / "docs" / "research" / "WP-0046" / "register-r2.json"
CHUNK = 4 << 20


def digest(path):
    h = hashlib.sha256()
    n = 0
    with open(path, "rb") as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            n += len(b)
            h.update(b)
    return h.hexdigest(), n


def hidden(path):
    try:
        return bool(os.stat(path).st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN)
    except (AttributeError, OSError):
        return None


def summarize_exec_line(line):
    """Static AST summary of a .pth line that site.addpackage would exec()."""
    try:
        tree = ast.parse(line, mode="exec")
    except SyntaxError as exc:
        return {"parse": "syntax_error", "detail": str(exc)}
    imports, calls, env_reads, compares = [], [], [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            imports.append(node.module)
        elif isinstance(node, ast.Call):
            f = node.func
            name = ast.unparse(f)
            args = [ast.unparse(a) for a in node.args]
            calls.append({"func": name, "args": args})
            if name == "__import__" and node.args and isinstance(node.args[0], ast.Constant):
                imports.append("dynamic:" + node.args[0].value)
            if name.endswith("environ.get"):
                env_reads.append(args)
        elif isinstance(node, ast.Compare):
            compares.append(ast.unparse(node))
    # Guard structure: is every dynamic import call the right operand of an `and` whose
    # left operand is a name? (short-circuit evaluation then skips it when the name is falsy)
    guarded = []
    for node in ast.walk(tree):
        if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
            left = node.values[0]
            for right in node.values[1:]:
                for sub in ast.walk(right):
                    if isinstance(sub, ast.Call) and ast.unparse(sub.func) == "__import__":
                        guarded.append({"guard": ast.unparse(left), "guarded_call": ast.unparse(right)})
    assigns = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            assigns[node.targets[0].id] = ast.unparse(node.value)
    return {"parse": "ok", "statements": len(tree.body), "imports": imports, "calls": calls,
            "environ_get_args": env_reads, "compares": compares, "assignments": assigns,
            "short_circuit_guards": guarded, "unparsed": ast.unparse(tree)}


def pth_record(roots, path):
    sha, n = digest(path)
    raw = path.read_bytes()
    lines = []
    for i, text in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
        if text.startswith("#"):
            kind = "comment"
        elif not text.strip():
            kind = "blank"
        elif text.startswith(("import ", "import\t")):
            kind = "exec"
        else:
            kind = "path"
        rec = {"line": i, "kind": kind}
        if kind == "exec":
            rec["ast"] = summarize_exec_line(text)
        elif kind == "path":
            rec["path_entry"] = text.rstrip()
        lines.append(rec)
    return {"path": roots.rel(path), "bytes": n, "sha256": sha, "hidden": hidden(path), "lines": lines}


def list_dir(path):
    try:
        return sorted(os.listdir(path), key=str.lower)
    except FileNotFoundError:
        return None


def customize_scan(roots, directory):
    names = list_dir(directory)
    if names is None:
        return {"dir": roots.rel(directory), "exists": False}
    hits = [n for n in names if n.lower().startswith(("sitecustomize", "usercustomize"))]
    pth = [n for n in names if n.lower().endswith(".pth")]
    return {"dir": roots.rel(directory), "exists": True, "customize_entries": hits, "pth_files": pth}


def site_py_rules(path):
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    def body(name):
        return ast.unparse(funcs[name]) if name in funcs else None
    addpackage = body("addpackage") or ""
    getsite = body("getsitepackages") or ""
    main = body("main") or ""
    return {
        "addpackage_exec_rule": 'line.startswith(("import ", "import\\t"))' in addpackage
        or "startswith(('import ', 'import\\t'))" in addpackage,
        "addpackage_exec_call": "exec(line)" in addpackage,
        "addpackage_skips_hidden": "FILE_ATTRIBUTE_HIDDEN" in addpackage,
        "addsitedir_sorts_pth": "sorted(names)" in (body("addsitedir") or "") or "names.sort()" in (body("addsitedir") or ""),
        "getsitepackages_windows_adds_prefix_root": "libdirs" in getsite and "os.sep == '/'" in getsite,
        "main_calls": [n for n in ("venv", "addusersitepackages", "addsitepackages", "execsitecustomize",
                                    "execusercustomize", "enablerlcompleter") if n + "(" in main],
        "venv_reads_include_system_site_packages": "include-system-site-packages" in (body("venv") or ""),
    }


def distutils_hack_rules(path):
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    out = {"functions": sorted(n.name for n in tree.body if isinstance(n, ast.FunctionDef))}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in ("enabled", "add_shim", "do_override", "insert_shim"):
            out[n.name] = ast.unparse(n)
    out["module_scope_imports"] = [ast.unparse(n) for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    return out


def dist_inventory(directory):
    names = list_dir(directory) or []
    dists = {}
    for n in names:
        if n.lower().endswith(".dist-info"):
            meta = Path(directory, n, "METADATA")
            name = version = None
            if meta.is_file():
                with open(meta, "rb") as f:
                    for raw in f:
                        line = raw.decode("utf-8", "replace").rstrip("\r\n")
                        if not line:
                            break
                        if line.startswith("Name: ") and name is None:
                            name = line[6:].strip()
                        elif line.startswith("Version: ") and version is None:
                            version = line[9:].strip()
            norm = None if name is None else re.sub(r"[-_.]+", "-", name).lower()
            dists[n] = {"name": name, "normalized": norm, "version": version}
        elif n.lower().endswith((".egg-info", ".egg-link")) or n.lower().startswith("__editable__"):
            dists[n] = {"other_metadata_or_editable": True}
    return dists


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-large", action="store_true", help="skip files >= 64 MiB")
    a = ap.parse_args()
    t0 = time.monotonic()
    r = Roots(a.manifest)
    reg = json.loads(STAGE0.read_bytes())
    rows = {e["key"]: e for e in reg["entries"] + reg["extended_obligations"]}
    base, venv = r.path("@base"), r.path("@venv")
    site_pk = venv / "Lib" / "site-packages"
    out = {"schema": "wp47-claude-static-intake/1", "author": "eld-rd-reviewer",
           "manifest_sha256": r.digest, "mode": "read-only; no import/exec of inspected files",
           "interpreter_used_for_inspection": {"flags_isolated": sys.flags.isolated, "no_site": sys.flags.no_site,
                                               "version": sys.version.split()[0]}}

    # pyvenv.cfg
    cfg = venv / "pyvenv.cfg"
    sha, n = digest(cfg)
    kv = {}
    for line in cfg.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            kv[k.strip()] = v.strip()
    sym = {k: (r.rel(v) if k in ("home", "executable") else v) for k, v in kv.items()}
    if "command" in kv:
        sym["command"] = " ".join(r.rel(tok) if ("\\" in tok or "/" in tok) else tok for tok in kv["command"].split())
    out["pyvenv_cfg"] = {"bytes": n, "sha256": sha, "matches_coordinator_intake":
                         {"bytes": n == r.static_intake["pyvenv.cfg"]["bytes"],
                          "sha256": sha == r.static_intake["pyvenv.cfg"]["sha256"]},
                         "keys": sorted(kv), "symbolic_values": sym,
                         "home_equals_base": kv.get("home", "").rstrip("\\/").lower() == str(base).lower()}

    # every site directory site.py would process for the venv (Windows: prefix root and Lib/site-packages)
    out["site_dirs"] = {}
    for label, d in (("venv_root", venv), ("venv_site_packages", site_pk),
                     ("base_site_packages_excluded", base / "Lib" / "site-packages")):
        scan = customize_scan(r, d)
        scan["pth"] = [pth_record(r, Path(d, p)) for p in scan.get("pth_files", [])]
        out["site_dirs"][label] = scan
    dpth = site_pk / "distutils-precedence.pth"
    if dpth.is_file():
        s2, n2 = digest(dpth)
        out["distutils_precedence_matches_coordinator_intake"] = {
            "bytes": n2 == r.static_intake["distutils-precedence.pth"]["bytes"],
            "sha256": s2 == r.static_intake["distutils-precedence.pth"]["sha256"]}
    appdata = os.environ.get("APPDATA")
    if appdata:
        user_site = Path(appdata, "Python", "Python312", "site-packages")
        names = list_dir(user_site)
        out["user_site"] = {"symbol": "<APPDATA>/Python/Python312/site-packages", "exists": names is not None,
                            "entry_count": None if names is None else len(names),
                            "pth_files": None if names is None else [x for x in names if x.lower().endswith(".pth")],
                            "customize_entries": None if names is None else
                            [x for x in names if x.lower().startswith(("sitecustomize", "usercustomize"))]}

    # sys.path dirs predicted for the venv launch (ordered_sys_path_relation_O2) — customize search space
    predicted = [base / "python312.zip", base / "DLLs", base / "Lib", base, venv, site_pk]
    out["customize_search_space"] = []
    for d in predicted:
        if d.suffix == ".zip":
            rec = {"dir": r.rel(d), "exists": d.is_file()}
            if d.is_file():
                with zipfile.ZipFile(d) as z:
                    rec["customize_entries"] = [x for x in z.namelist()
                                                if Path(x).name.lower().startswith(("sitecustomize", "usercustomize"))]
            out["customize_search_space"].append(rec)
        else:
            out["customize_search_space"].append(customize_scan(r, d))

    # ._pth files that would switch the interpreter into isolated/ignore-pyvenv mode
    out["underscore_pth"] = {}
    for d in (base, venv / "Scripts"):
        names = list_dir(d) or []
        out["underscore_pth"][r.rel(d)] = [x for x in names if x.lower().endswith("._pth")]

    # Windows registry PythonPath subkeys (read-only query) that getpath may append to sys.path
    try:
        import winreg
        reg_out = {}
        for hive_name, hive in (("HKCU", winreg.HKEY_CURRENT_USER), ("HKLM", winreg.HKEY_LOCAL_MACHINE)):
            key_name = r"Software\Python\PythonCore\3.12\PythonPath"
            try:
                with winreg.OpenKey(hive, key_name, 0, winreg.KEY_READ) as k:
                    subs, i = [], 0
                    while True:
                        try:
                            subs.append(winreg.EnumKey(k, i)); i += 1
                        except OSError:
                            break
                    try:
                        default = winreg.QueryValueEx(k, "")[0]
                    except OSError:
                        default = None
                    reg_out[hive_name] = {"exists": True, "subkeys": subs,
                                          "default_entries": None if default is None else
                                          [r.rel(x) for x in str(default).split(";") if x]}
            except FileNotFoundError:
                reg_out[hive_name] = {"exists": False}
        out["registry_pythonpath"] = reg_out
    except ImportError:
        out["registry_pythonpath"] = "winreg unavailable"

    # base site.py rules (static)
    site_py = base / "Lib" / "site.py"
    s3, n3 = digest(site_py)
    out["base_site_py"] = {"sha256": s3, "bytes": n3, "rules": site_py_rules(site_py)}

    # _distutils_hack and setuptools entry (static)
    dh = site_pk / "_distutils_hack" / "__init__.py"
    if dh.is_file():
        s4, n4 = digest(dh)
        out["distutils_hack"] = {"path": r.rel(dh), "sha256": s4, "bytes": n4, "rules": distutils_hack_rules(dh)}
        ov = site_pk / "_distutils_hack" / "override.py"
        if ov.is_file():
            s5, n5 = digest(ov)
            out["distutils_hack"]["override_py"] = {"sha256": s5, "bytes": n5,
                                                     "text": ov.read_text(encoding="utf-8")}
    st = site_pk / "setuptools" / "__init__.py"
    if st.is_file():
        tree = ast.parse(st.read_text(encoding="utf-8"))
        s6, n6 = digest(st)
        out["setuptools_init"] = {"sha256": s6, "bytes": n6, "module_scope_imports":
                                  [ast.unparse(x) for x in tree.body if isinstance(x, (ast.Import, ast.ImportFrom))][:12]}
    out["stdlib_distutils_present"] = {"Lib/distutils": (base / "Lib" / "distutils").exists()}

    # distribution inventories (static METADATA headers only)
    out["venv_distributions"] = dist_inventory(site_pk)
    out["base_site_distributions"] = dist_inventory(base / "Lib" / "site-packages")

    # static pins from register-r2 (Pi_1a)
    pins = {}
    def pin(key, path, exp_sha, exp_bytes=None):
        if a.skip_large and path.is_file() and path.stat().st_size >= 64 << 20:
            pins[key] = {"path": r.rel(path), "skipped_large": True}
            return
        if not path.is_file():
            pins[key] = {"path": r.rel(path), "state": "absent"}
            return
        t = time.monotonic()
        s, nb = digest(path)
        rec = {"path": r.rel(path), "sha256_match": s == exp_sha, "seconds": round(time.monotonic() - t, 3)}
        if exp_bytes is not None:
            rec["bytes_match"] = nb == exp_bytes
        if s != exp_sha:
            rec["observed_sha256"] = s
        # Added for the pre-run adapter (WP-0047 pre-run review): always keep the observed values.
        rec["sha256"], rec["bytes"] = s, nb
        pins[key] = rec
    pin("static.python.base_exe", base / "python.exe", rows["static.python.base_exe"]["expected"]["sha256"])
    pin("static.python.venv_launcher", venv / "Scripts" / "python.exe",
        rows["static.python.venv_launcher"]["expected"]["sha256"])
    model = r.path("@model")
    for k, e in rows.items():
        if k.startswith("static.model.") and k != "static.model_revision":
            pin(k, model / k[len("static.model."):], e["expected"]["sha256"], e["expected"]["bytes"])
        elif k.startswith("static.runtime."):
            pin(k, site_pk / e["expected"]["relative_path"], e["expected"]["sha256"])
        elif k.startswith("static.local_closure."):
            pin(k, REPO / e["expected"]["repo_path"], e["expected"]["git_source_sha256"])
        elif k.startswith("static.input."):
            pin(k, REPO / e["expected"]["path"], e["expected"]["sha256"])
        elif k.startswith("static.dist.") and "wheel" in e["expected"]:
            pin(k, r.path("@wheelhouse") / e["expected"]["wheel"], e["expected"]["wheel_sha256"],
                e["expected"]["wheel_size_bytes"])
    # model revision witness: first line of every huggingface download .metadata file under @model/.cache
    revs, nmeta = set(), 0
    for root_dir, _dirs, files in os.walk(model / ".cache"):
        for f in files:
            if f.endswith(".metadata"):
                nmeta += 1
                with open(Path(root_dir, f), "rb") as fh:
                    revs.add(fh.readline().strip().decode("ascii", "replace"))
    exp_rev = rows["static.model_revision"]["expected"]["value"]
    out["model_revision_witness"] = {"metadata_files": nmeta, "distinct_revisions": sorted(revs),
                                     "matches_pin": revs == {exp_rev}}
    # OS pass-through values visible to this inspection session (prediction input for R-F4)
    out["os_passthrough_this_session"] = {k: os.environ.get(k) for k in (
        "SystemRoot", "windir", "OS", "ComSpec", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "PATHEXT")}
    out["static_pins"] = pins
    out["static_pin_summary"] = {
        "total": len(pins),
        "sha256_match": sum(1 for v in pins.values() if v.get("sha256_match") is True),
        "sha256_mismatch": sorted(k for k, v in pins.items() if v.get("sha256_match") is False),
        "bytes_mismatch": sorted(k for k, v in pins.items() if v.get("bytes_match") is False),
        "absent": sorted(k for k, v in pins.items() if v.get("state") == "absent"),
        "skipped": sorted(k for k, v in pins.items() if v.get("skipped_large"))}
    out["wheelhouse_wheel_count"] = len([x for x in (list_dir(r.path("@wheelhouse")) or []) if x.endswith(".whl")])
    import datetime
    import shutil
    out["utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    out["disk_free_bytes_speed_root"] = shutil.disk_usage(r.path("@speed_root")).free
    out["elapsed_seconds"] = round(time.monotonic() - t0, 3)

    text = json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    for root in r.map.values():
        if "{unit}" not in root and root.lower() in text.lower():
            raise RuntimeError("host path leaked into output; refusing to write")
    Path(a.out).write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps(out["static_pin_summary"]), out["elapsed_seconds"])


if __name__ == "__main__":
    main()
