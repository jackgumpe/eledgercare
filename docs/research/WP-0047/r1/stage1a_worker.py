"""WP-0047 Stage 1a (r1) self-contained pure-stdlib direct-stock worker.

Separately versioned operational-glue candidate (preserving frozen v1 at
commit a60c5e399cb2dbeb774b834ef9f0ab08f653c4f7 untouched).

CRITICAL DESIGN INVARIANT (WP-0046 O2 / Stage 1a pure-stdlib boundary):
- Single-file self-contained script with ZERO sibling imports, so launching
  with `@base/python.exe -s -P -B -u @source/stage1a_worker.py` (or
  `-I -s -P -B -u` for control c01) never requires `@source` on `sys.path`.
- Imports ONLY Python 3.12.10 standard library modules. NEVER imports torch,
  transformers, numpy, PIL, pypdfium2, psutil, _distutils_hack, setuptools,
  distutils, safetensors, tokenizers, or any third-party package.
- Fixes DEFECT-V1-01: formats sys.meta_path and sys.path_hooks class/function
  qualnames accurately (CPython 3.12 sys.meta_path entries are classes, not
  instances; v1 used type(f) which yielded 'builtins.type').
- Captures sys.path_hooks, GetSystemTimePreciseAsFileTime timestamps alongside
  QPC perf_counter_ns, flushed=True, and expands FORBIDDEN_LOADED_MODULES to
  include setuptools, distutils, safetensors, and tokenizers.
"""
from __future__ import annotations

import os
import sys
import time


def _qual(obj: object) -> str:
    """Format class, function, or instance entry in sys.meta_path / sys.path_hooks."""
    if isinstance(obj, type) or type(obj).__name__ == "function":
        return f"{obj.__module__}.{obj.__qualname__}"
    t = type(obj)
    return f"{t.__module__}.{t.__qualname__}"


# =============================================================================
# CUT 1A-0: Snapshot immediate post-startup Python state BEFORE extra imports
# =============================================================================
_STARTUP_CUT_NS = time.perf_counter_ns()
_INITIAL_SYS_MODULES = dict(sys.modules)
_INITIAL_META_PATH = [_qual(f) for f in sys.meta_path]
_INITIAL_PATH_HOOKS = [_qual(h) for h in sys.path_hooks]
_INITIAL_SYS_PATH = list(sys.path)
_INITIAL_ORIG_ARGV = list(sys.orig_argv)
_INITIAL_ARGV = list(sys.argv)
_INITIAL_CWD = os.getcwd()
_INITIAL_ENVIRON = dict(os.environ)
_INITIAL_SITE_LOADED = "site" in sys.modules
_INITIAL_SITE_MOD = sys.modules.get("site")
_INITIAL_ENABLE_USER_SITE = getattr(_INITIAL_SITE_MOD, "ENABLE_USER_SITE", None)
_INITIAL_SITE_PREFIXES = list(getattr(_INITIAL_SITE_MOD, "PREFIXES", [])) if _INITIAL_SITE_MOD else None
_INITIAL_SITE_PACKAGES = (
    list(_INITIAL_SITE_MOD.getsitepackages()) if (_INITIAL_SITE_MOD and hasattr(_INITIAL_SITE_MOD, "getsitepackages")) else None
)

# Now import strictly Python 3.12.10 stdlib modules only.
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
import importlib.metadata
import importlib.util
import json
import msvcrt
from pathlib import Path
import re
import traceback
from typing import Any

# =============================================================================
# Inline minimal 64-bit Windows ctypes primitives (zero sibling imports!)
# =============================================================================
_K32 = ct.WinDLL("kernel32", use_last_error=True)
_ADV = ct.WinDLL("advapi32", use_last_error=True)
_SHELL32 = ct.WinDLL("shell32", use_last_error=True)

_H, _D, _P, _B, _W = wt.HANDLE, wt.DWORD, ct.c_void_p, wt.BOOL, wt.LPCWSTR
_GENERIC_READ = 0x80000000
_GENERIC_WRITE = 0x40000000
_FILE_SHARE_READ = 0x00000001
_FILE_SHARE_WRITE = 0x00000002
_CREATE_NEW = 1
_OPEN_EXISTING = 3
_FILE_ATTRIBUTE_NORMAL = 0x00000080
_SELF = -1
_INVALID_HANDLE = ct.c_void_p(-1).value


def _bind(lib: Any, name: str, result: Any, *params: Any) -> Any:
    fn = getattr(lib, name)
    fn.restype = result
    fn.argtypes = params
    return fn


_close = _bind(_K32, "CloseHandle", _B, _H)
_create_file = _bind(_K32, "CreateFileW", _H, _W, _D, _D, _P, _D, _D, _H)
_reopen_file = _bind(_K32, "ReOpenFile", _H, _H, _D, _D, _D)
_file_info = _bind(_K32, "GetFileInformationByHandle", _B, _H, _P)
_write_file = _bind(_K32, "WriteFile", _B, _H, _P, _D, _P, _P)
_flush_file = _bind(_K32, "FlushFileBuffers", _B, _H)
_proc_times = _bind(_K32, "GetProcessTimes", _B, _H, _P, _P, _P, _P)
_sys_time_precise = _bind(_K32, "GetSystemTimePreciseAsFileTime", None, _P)
_proc_id = _bind(_K32, "GetProcessId", _D, _H)
_get_env_strings = _bind(_K32, "GetEnvironmentStringsW", ct.c_void_p)
_free_env_strings = _bind(_K32, "FreeEnvironmentStringsW", _B, ct.c_void_p)
_open_token = _bind(_ADV, "OpenProcessToken", _B, _H, _D, _P)
_token_info = _bind(_ADV, "GetTokenInformation", _B, _H, _D, _P, _D, _P)
_sid_count = _bind(_ADV, "GetSidSubAuthorityCount", ct.POINTER(ct.c_ubyte), _P)
_sid_val = _bind(_ADV, "GetSidSubAuthority", ct.POINTER(_D), _P, _D)
_is_admin = _bind(_SHELL32, "IsUserAnAdmin", _B)


def _filetime_100ns() -> int:
    ft = ct.c_ulonglong()
    _sys_time_precise(ct.byref(ft))
    return int(ft.value)


_STARTUP_CUT_FT = _filetime_100ns()

SYS_FLAGS_18_NAMES = [
    "bytes_warning",
    "debug",
    "dev_mode",
    "dont_write_bytecode",
    "hash_randomization",
    "ignore_environment",
    "inspect",
    "int_max_str_digits",
    "interactive",
    "isolated",
    "no_site",
    "no_user_site",
    "optimize",
    "quiet",
    "safe_path",
    "utf8_mode",
    "verbose",
    "warn_default_encoding",
]

RUNTIME_5_RELPATHS = [
    "transformers/cache_utils.py",
    "torch/_torch_docs.py",
    "torch/version.py",
    "torch/lib/cudart64_13.dll",
    "torch/cuda/streams.py",
]

FORBIDDEN_SPECS = ["flash_attn", "triton", "xformers"]
FORBIDDEN_LOADED_MODULES = [
    "_distutils_hack",
    "PIL",
    "distutils",
    "numpy",
    "psutil",
    "pypdfium2",
    "safetensors",
    "setuptools",
    "sitecustomize",
    "tokenizers",
    "torch",
    "torchvision",
    "transformers",
    "usercustomize",
]


def _checked(val: Any) -> Any:
    if not val:
        raise ct.WinError(ct.get_last_error())
    return val


def _ordinary_token() -> dict[str, Any]:
    token = _H()
    needed = _D()
    elevated = _D()
    _checked(_open_token(_SELF, 8, ct.byref(token)))
    try:
        _checked(_token_info(token, 20, ct.byref(elevated), 4, ct.byref(needed)))
        label = ct.create_string_buffer(256)
        _checked(_token_info(token, 25, label, len(label), ct.byref(needed)))
        sid = _P.from_buffer(label).value
        rid = int(_sid_val(sid, _sid_count(sid)[0] - 1)[0])
        admin = bool(_is_admin())
        if elevated.value != 0 or admin or rid != 8192:
            raise PermissionError(
                f"worker requires medium non-elevated token; elevated={elevated.value}, RID={rid}, admin={admin}"
            )
        return {"integrity_rid": rid, "elevated": int(elevated.value), "effective_admin": admin}
    finally:
        _checked(_close(token))


def _self_instance() -> list[int]:
    vals = [ct.c_ulonglong() for _ in range(4)]
    _checked(_proc_times(_SELF, *(ct.byref(x) for x in vals)))
    return [int(_checked(_proc_id(_SELF))), int(vals[0].value)]


def _raw_env_pairs() -> dict[str, str]:
    ptr = _get_env_strings()
    if not ptr:
        raise ct.WinError(ct.get_last_error())
    out: dict[str, str] = {}
    try:
        addr = int(ptr)
        while True:
            entry = ct.wstring_at(addr)
            if not entry:
                break
            addr += (len(entry.encode("utf-16-le")) // 2 + 1) * 2
            if entry.startswith("="):
                continue
            k, sep, v = entry.partition("=")
            if sep:
                out[k] = v
    finally:
        _checked(_free_env_strings(ptr))
    return out


def _file_identity_links(handle: int) -> dict[str, Any]:
    fields = (_D * 13)()
    _checked(_file_info(handle, fields))
    return {
        "object": [int(fields[7]), (int(fields[11]) << 32) + int(fields[12])],
        "n_links": int(fields[10]),
        "file_size": (int(fields[8]) << 32) + int(fields[9]),
    }


def _sha256_file_readonly(path: Path) -> tuple[str, int]:
    h = _create_file(str(path), _GENERIC_READ, _FILE_SHARE_READ, None, _OPEN_EXISTING, _FILE_ATTRIBUTE_NORMAL, None)
    if h == _INVALID_HANDLE:
        raise ct.WinError(ct.get_last_error())
    fd = msvcrt.open_osfhandle(int(h), os.O_RDONLY | os.O_BINARY)
    hsh = hashlib.sha256()
    total = 0
    with os.fdopen(fd, "rb") as stream:
        while True:
            chunk = stream.read(1 << 20)
            if not chunk:
                break
            total += len(chunk)
            hsh.update(chunk)
    return hsh.hexdigest(), total


def _write_new_protected(path: Path, payload: bytes) -> tuple[int, dict[str, Any]]:
    start_ns = time.perf_counter_ns()
    start_ft = _filetime_100ns()
    writer = _create_file(
        str(path),
        _GENERIC_READ | _GENERIC_WRITE,
        _FILE_SHARE_READ,
        None,
        _CREATE_NEW,
        _FILE_ATTRIBUTE_NORMAL,
        None,
    )
    if writer == _INVALID_HANDLE:
        raise ct.WinError(ct.get_last_error())
    created_ns = time.perf_counter_ns()
    created_ft = _filetime_100ns()
    bridge = _INVALID_HANDLE
    try:
        meta = _file_identity_links(int(writer))
        total = 0
        mv = memoryview(payload)
        while total < len(payload):
            chunk = bytes(mv[total : total + (1 << 20)])
            n_written = _D()
            _checked(_write_file(writer, chunk, len(chunk), ct.byref(n_written), None))
            if n_written.value == 0:
                raise OSError("short write: 0 bytes")
            total += int(n_written.value)
        _checked(_flush_file(writer))
        written_ns = time.perf_counter_ns()
        written_ft = _filetime_100ns()
        if total != len(payload):
            raise OSError(f"short write: {total} != {len(payload)}")
        # TOCTOU-free ReOpenFile step 1: read-only bridge FILE_OBJECT while writer still open
        bridge = _reopen_file(writer, _GENERIC_READ, _FILE_SHARE_READ | _FILE_SHARE_WRITE, 0)
        if bridge == _INVALID_HANDLE:
            raise ct.WinError(ct.get_last_error())
        bridge_opened_ns = time.perf_counter_ns()
        bridge_opened_ft = _filetime_100ns()
    finally:
        _checked(_close(writer))
    closed_ns = time.perf_counter_ns()
    closed_ft = _filetime_100ns()

    try:
        # TOCTOU-free ReOpenFile step 2: strict FILE_SHARE_READ-only FILE_OBJECT (no write/delete share!)
        view = _reopen_file(bridge, _GENERIC_READ, _FILE_SHARE_READ, 0)
        if view == _INVALID_HANDLE:
            raise ct.WinError(ct.get_last_error())
        duplicated_ns = time.perf_counter_ns()
        duplicated_ft = _filetime_100ns()
    finally:
        if bridge != _INVALID_HANDLE:
            _checked(_close(bridge))
    bridge_closed_ns = time.perf_counter_ns()
    bridge_closed_ft = _filetime_100ns()

    view_meta = _file_identity_links(int(view))
    return int(view), {
        "writer_handle": int(writer),
        "view_handle": int(view),
        "created_object": meta["object"],
        "view_object": view_meta["object"],
        "n_links": view_meta["n_links"],
        "size": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "flushed": True,
        "requested_access": _GENERIC_READ | _GENERIC_WRITE,
        "share": _FILE_SHARE_READ,
        "disposition": _CREATE_NEW,
        "duplicated_access": _GENERIC_READ,
        "view_share_mode": _FILE_SHARE_READ,
        "handoff_mechanism": "ReOpenFile_two_step_readonly_exclusive",
        "inherit": False,
        "start_ns": start_ns,
        "created_ns": created_ns,
        "written_ns": written_ns,
        "bridge_opened_ns": bridge_opened_ns,
        "closed_ns": closed_ns,
        "duplicated_ns": duplicated_ns,
        "bridge_closed_ns": bridge_closed_ns,
        "start_ft": start_ft,
        "created_ft": created_ft,
        "written_ft": written_ft,
        "bridge_opened_ft": bridge_opened_ft,
        "closed_ft": closed_ft,
        "duplicated_ft": duplicated_ft,
        "bridge_closed_ft": bridge_closed_ft,
    }


def _normalize_pep503(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _build_root_pairs(roots: dict[str, str], arm_dir: Path, run_root: Path, script_dir: Path, system_root: str | None) -> list[tuple[Path, str]]:
    pairs: list[tuple[Path, str]] = [
        (arm_dir.resolve(), "@arm"),
        (run_root.resolve(), "@run_root"),
        (script_dir.resolve(), "@source"),
    ]
    for label in ("@source", "@worktree", "@repo", "@model", "@wheelhouse", "@venv", "@q0_root", "@base", "@speed_root"):
        raw = roots.get(label)
        if raw and "{unit}" not in raw:
            pairs.append((Path(raw).resolve(), label))
    if system_root:
        pairs.append((Path(system_root).resolve(), "@system_root"))
    appdata = os.environ.get("APPDATA")
    if appdata:
        pairs.append((Path(appdata) / "Python" / "Python312" / "site-packages", "@user_site"))
    dedup: dict[str, tuple[Path, str]] = {}
    for p, lbl in pairs:
        k = os.path.normcase(str(p))
        if k not in dedup:
            dedup[k] = (p, lbl)
    return sorted(dedup.values(), key=lambda x: (len(x[0].parts), len(str(x[0]))), reverse=True)


def _norm_path(val: str | Path, pairs: list[tuple[Path, str]]) -> str:
    p = Path(val)
    try:
        resolved = p.resolve()
    except OSError:
        resolved = p.absolute()
    norm_res = os.path.normcase(str(resolved))
    for root, label in pairs:
        norm_root = os.path.normcase(str(root))
        if norm_res == norm_root:
            return label
        pref = norm_root + os.sep
        if norm_res.startswith(pref):
            rel = str(resolved)[len(str(root)) + 1 :].replace("\\", "/")
            return f"{label}/{rel}"
    return str(val).replace("\\", "/")


def _classify_origin_root(norm_origin: str) -> str:
    if norm_origin in ("built-in", "frozen", "namespace_or_none"):
        return norm_origin
    for prefix in (
        "@venv/Lib/site-packages",
        "@base/Lib/site-packages",
        "@user_site",
        "@base/DLLs",
        "@base/Lib",
        "@source",
        "@base",
        "@venv",
    ):
        if norm_origin == prefix or norm_origin.startswith(prefix + "/"):
            return prefix
    return "external_unknown"


def _audit_modules(mod_map: dict[str, Any], pairs: list[tuple[Path, str]]) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    for name in sorted(mod_map):
        mod = mod_map[name]
        if mod is None:
            records[name] = {"origin_kind": "none_entry", "origin_root": "namespace_or_none"}
            continue
        spec = getattr(mod, "__spec__", None)
        spec_origin = getattr(spec, "origin", None)
        mod_file = getattr(mod, "__file__", None)
        is_real_file = isinstance(mod_file, str) and bool(mod_file) and not (mod_file.startswith("<") and mod_file.endswith(">"))
        if spec_origin in ("built-in", "frozen") and not is_real_file:
            records[name] = {"origin_kind": spec_origin, "origin_root": spec_origin}
        elif is_real_file:
            norm = _norm_path(mod_file, pairs)
            root_class = _classify_origin_root(norm)
            p = Path(mod_file)
            sha = None
            size = None
            if p.is_file():
                sha, size = _sha256_file_readonly(p)
            records[name] = {
                "origin_kind": "file",
                "origin_root": root_class,
                "path": norm,
                "sha256": sha,
                "bytes": size,
            }
        elif name in ("typing.io", "typing.re") and spec is None and mod_file is None:
            parent_mod = mod_map.get("typing")
            parent_file = getattr(parent_mod, "__file__", None)
            parent_norm = _norm_path(parent_file, pairs) if isinstance(parent_file, str) and parent_file else None
            parent_root = _classify_origin_root(parent_norm) if parent_norm else "external_unknown"
            records[name] = {
                "origin_kind": "stdlib_synthetic_alias",
                "origin_root": f"stdlib_synthetic_alias:{parent_root}",
                "parent_path": parent_norm,
            }
        else:
            records[name] = {
                "origin_kind": str(spec_origin or "unknown_no_file"),
                "origin_root": _classify_origin_root(str(spec_origin or "namespace_or_none")),
            }
    return records


def _publish_atomic(path: Path, data: Any) -> None:
    tmp = path.with_suffix(path.suffix + ".pending")
    text = json.dumps(data, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"
    with tmp.open("xb") as out:
        out.write(text.encode("utf-8"))
    tmp.rename(path)


def _wait_for(path: Path, timeout_s: float = 30.0) -> None:
    end = time.monotonic() + timeout_s
    while not path.is_file():
        if time.monotonic() >= end:
            raise TimeoutError(f"worker timeout waiting for {path.name}")
        time.sleep(0.005)


def _parse_pyvenv_cfg(path: Path) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k, _, v = line.partition("=")
            parsed[k.strip().lower()] = v.strip()
    return parsed


def main() -> int:
    token = _ordinary_token()
    arm_dir = Path.cwd().resolve()
    script_dir = Path(__file__).resolve().parent
    req = json.loads((arm_dir / "unit-request.json").read_bytes().decode("utf-8"))
    roots = req["roots"]
    run_root = Path(req["run_root"]).resolve()
    unit_id = req["unit_id"]
    capture_sys_flags = bool(req.get("capture_sys_flags", True))
    omit_members = set(req.get("omit_members", []))
    expected_members = list(req["expected_members"])
    payload_bytes = bytes.fromhex(req["payload_hex"])

    raw_env = _raw_env_pairs()
    sys_root = raw_env.get("SystemRoot") or _INITIAL_ENVIRON.get("SYSTEMROOT")
    pairs = _build_root_pairs(roots, arm_dir, run_root, script_dir, sys_root)

    # 1. Build cut1a-startup.json (pure startup evidence; respects capture_sys_flags for c02)
    if capture_sys_flags:
        sys_flags_block: dict[str, Any] = {
            "state": "present",
            "values": {k: getattr(sys.flags, k) for k in SYS_FLAGS_18_NAMES},
        }
    else:
        sys_flags_block = {"state": "unobserved"}

    initial_modules_audit = _audit_modules(_INITIAL_SYS_MODULES, pairs)
    startup_doc = {
        "schema": "wp0047-stage1a-cut1a-startup/2",
        "unit_id": unit_id,
        "startup_cut_ns": _STARTUP_CUT_NS,
        "startup_cut_ft": _STARTUP_CUT_FT,
        "worker_instance": _self_instance(),
        "token": token,
        "python_version": sys.version,
        "python_version_info": list(sys.version_info[:3]),
        "command": {
            "cwd": _norm_path(_INITIAL_CWD, pairs),
            "argv": [_norm_path(x, pairs) if Path(x).is_absolute() else x for x in _INITIAL_ARGV],
            "orig_argv": [_norm_path(x, pairs) if Path(x).is_absolute() else x for x in _INITIAL_ORIG_ARGV],
            "script_path": _norm_path(Path(__file__).resolve(), pairs),
            "script_sha256": _sha256_file_readonly(Path(__file__).resolve())[0],
        },
        "resolution": {
            "executable": _norm_path(sys.executable, pairs),
            "_base_executable": _norm_path(sys._base_executable, pairs),
            "prefix": _norm_path(sys.prefix, pairs),
            "exec_prefix": _norm_path(sys.exec_prefix, pairs),
            "base_prefix": _norm_path(sys.base_prefix, pairs),
            "base_exec_prefix": _norm_path(sys.base_exec_prefix, pairs),
            "sys_path": [_norm_path(p, pairs) for p in _INITIAL_SYS_PATH],
            "site_loaded": _INITIAL_SITE_LOADED,
            "enable_user_site": _INITIAL_ENABLE_USER_SITE,
            "site_prefixes": [_norm_path(p, pairs) for p in _INITIAL_SITE_PREFIXES] if _INITIAL_SITE_PREFIXES is not None else None,
            "site_packages": [_norm_path(p, pairs) for p in _INITIAL_SITE_PACKAGES] if _INITIAL_SITE_PACKAGES is not None else None,
        },
        "sys_flags": sys_flags_block,
        "environment": {
            "os_environ_upper_keys": sorted(_INITIAL_ENVIRON.keys()),
            "os_environ_count": len(_INITIAL_ENVIRON),
            "os_environ_raw": dict(sorted(_INITIAL_ENVIRON.items())),
            "win32_raw_keys": sorted(raw_env.keys()),
            "win32_raw_count": len(raw_env),
            "win32_raw_env": dict(sorted(raw_env.items())),
        },
        "meta_path_initial": _INITIAL_META_PATH,
        "path_hooks_initial": _INITIAL_PATH_HOOKS,
        "modules_initial_count": len(initial_modules_audit),
        "modules_initial": initial_modules_audit,
        "forbidden_loaded_initial": {m: (m in _INITIAL_SYS_MODULES) for m in FORBIDDEN_LOADED_MODULES},
        "startup_record_cut_ns": time.perf_counter_ns(),
        "startup_record_cut_ft": _filetime_100ns(),
    }

    # 2. Build cut1a-metadata.json (pure stdlib importlib.metadata + find_spec + read-only disk hashes)
    venv_dir = Path(roots["@venv"]).resolve()
    venv_sp = venv_dir / "Lib" / "site-packages"
    base_dir = Path(roots["@base"]).resolve()
    base_sp = base_dir / "Lib" / "site-packages"

    distributions: dict[str, dict[str, Any]] = {}
    duplicate_dists: list[dict[str, Any]] = []
    for dist in importlib.metadata.distributions():
        raw_name = dist.metadata.get("Name") or ""
        norm_name = _normalize_pep503(raw_name)
        ver = dist.version
        dist_path = getattr(dist, "_path", None)
        origin_norm = _norm_path(dist_path, pairs) if dist_path is not None else "unknown"
        rec = {
            "name": raw_name,
            "normalized_name": norm_name,
            "version": ver,
            "origin": origin_norm,
            "origin_root": _classify_origin_root(origin_norm),
        }
        if norm_name in distributions:
            duplicate_dists.append(rec)
        else:
            distributions[norm_name] = rec

    forbidden_specs: dict[str, dict[str, Any]] = {}
    for mod_name in FORBIDDEN_SPECS:
        spec = importlib.util.find_spec(mod_name)
        if spec is None:
            forbidden_specs[mod_name] = {"state": "absent", "origin": None}
        else:
            forbidden_specs[mod_name] = {
                "state": "present",
                "origin": _norm_path(spec.origin, pairs) if spec.origin else str(spec.origin),
            }

    customize_specs: dict[str, dict[str, Any]] = {}
    for cname in ("sitecustomize", "usercustomize"):
        spec = importlib.util.find_spec(cname)
        if spec is None:
            customize_specs[cname] = {"state": "absent", "origin": None}
        else:
            customize_specs[cname] = {
                "state": "present",
                "origin": _norm_path(spec.origin, pairs) if spec.origin else str(spec.origin),
            }

    runtime_files: dict[str, dict[str, Any]] = {}
    for rel in RUNTIME_5_RELPATHS:
        fp = venv_sp / rel
        if fp.is_file():
            sha, sz = _sha256_file_readonly(fp)
            runtime_files[rel] = {"state": "present", "sha256": sha, "bytes": sz}
        else:
            runtime_files[rel] = {"state": "absent", "sha256": None, "bytes": None}

    pyvenv_cfg_path = venv_dir / "pyvenv.cfg"
    if pyvenv_cfg_path.is_file():
        cfg_sha, cfg_sz = _sha256_file_readonly(pyvenv_cfg_path)
        cfg_parsed = _parse_pyvenv_cfg(pyvenv_cfg_path)
        cfg_norm = {}
        for k, v in cfg_parsed.items():
            if k in ("home", "executable"):
                cfg_norm[k] = _norm_path(v, pairs)
            elif k == "command":
                cfg_norm[k] = " ".join(_norm_path(tok, pairs) if ("\\" in tok or "/" in tok) else tok for tok in v.split())
            else:
                cfg_norm[k] = v
        pyvenv_cfg_rec = {
            "state": "present",
            "sha256": cfg_sha,
            "bytes": cfg_sz,
            "include_system_site_packages": cfg_parsed.get("include-system-site-packages"),
            "version": cfg_parsed.get("version"),
            "normalized_fields": cfg_norm,
        }
    else:
        pyvenv_cfg_rec = {"state": "absent"}

    venv_pth_files: dict[str, dict[str, Any]] = {}
    for pth in sorted(venv_dir.rglob("*.pth")):
        if pth.is_file():
            psha, psz = _sha256_file_readonly(pth)
            venv_pth_files[pth.relative_to(venv_dir).as_posix()] = {"sha256": psha, "bytes": psz}

    base_pth_files: dict[str, dict[str, Any]] = {}
    for pat in ("*.pth", "*._pth"):
        for pth in sorted(base_dir.rglob(pat)):
            if pth.is_file():
                psha, psz = _sha256_file_readonly(pth)
                base_pth_files[pth.relative_to(base_dir).as_posix()] = {"sha256": psha, "bytes": psz}

    base_site_dists: dict[str, dict[str, Any]] = {}
    if base_sp.is_dir():
        for dinfo in sorted(base_sp.glob("*.dist-info")):
            meta_file = dinfo / "METADATA"
            dname = dver = None
            if meta_file.is_file():
                for line in meta_file.read_text(encoding="utf-8", errors="replace").splitlines():
                    if line.startswith("Name: "):
                        dname = line[6:].strip()
                    elif line.startswith("Version: "):
                        dver = line[9:].strip()
                    if dname and dver:
                        break
            if dname:
                base_site_dists[_normalize_pep503(dname)] = {"name": dname, "version": dver, "dir": dinfo.name}

    post_modules_audit = _audit_modules(dict(sys.modules), pairs)
    metadata_doc = {
        "schema": "wp0047-stage1a-cut1a-metadata/2",
        "unit_id": unit_id,
        "metadata_cut_ns": time.perf_counter_ns(),
        "metadata_cut_ft": _filetime_100ns(),
        "distributions_count": len(distributions),
        "distributions": dict(sorted(distributions.items())),
        "duplicate_distributions": duplicate_dists,
        "forbidden_specs": forbidden_specs,
        "customize_specs": customize_specs,
        "runtime_files_5": runtime_files,
        "pyvenv_cfg": pyvenv_cfg_rec,
        "venv_pth_files": venv_pth_files,
        "base_pth_files": base_pth_files,
        "base_site_packages_dists": base_site_dists,
        "meta_path_post_metadata": [_qual(f) for f in sys.meta_path],
        "path_hooks_post_metadata": [_qual(h) for h in sys.path_hooks],
        "modules_post_metadata_count": len(post_modules_audit),
        "modules_post_metadata": post_modules_audit,
        "forbidden_loaded_post_metadata": {m: (m in sys.modules) for m in FORBIDDEN_LOADED_MODULES},
        "torch_imported": "torch" in sys.modules,
        "distutils_hack_imported": "_distutils_hack" in sys.modules,
    }

    # 3. Write all non-omitted protected original members via CREATE_NEW + FILE_SHARE_READ
    member_payloads: dict[str, bytes] = {
        "cut1a-startup.json": (
            json.dumps(startup_doc, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"
        ).encode("utf-8"),
        "cut1a-metadata.json": (
            json.dumps(metadata_doc, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"
        ).encode("utf-8"),
        "rehearsal-payload.bin": payload_bytes,
    }

    members_dir = arm_dir / "members"
    held_views: list[int] = []
    member_records: dict[str, dict[str, Any]] = {}
    try:
        for member_name in expected_members:
            if member_name in omit_members:
                continue
            view_h, mrec = _write_new_protected(members_dir / member_name, member_payloads[member_name])
            held_views.append(view_h)
            member_records[member_name] = mrec

        worker_msg = {
            "schema": "wp0047-stage1a-worker-handoff/2",
            "unit_id": unit_id,
            "instance": _self_instance(),
            "token": token,
            "startup_cut_ns": _STARTUP_CUT_NS,
            "startup_cut_ft": _STARTUP_CUT_FT,
            "written_member_keys": sorted(member_records.keys()),
            "members": member_records,
            "published_ns": time.perf_counter_ns(),
            "published_ft": _filetime_100ns(),
        }
        _publish_atomic(arm_dir / "worker.json", worker_msg)
        _wait_for(arm_dir / "supervisor-held.json", timeout_s=30.0)
    finally:
        for vh in held_views:
            try:
                _close(vh)
            except OSError:
                pass

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BaseException:
        try:
            err_path = Path.cwd() / "error-worker.json"
            if not err_path.exists():
                _publish_atomic(err_path, {"error": traceback.format_exc(), "at_ns": time.perf_counter_ns()})
        except BaseException:
            pass
        raise
