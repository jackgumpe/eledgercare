"""Freeze a reviewer-computed hash manifest of a raw run directory (read-only) and compare it with the
collector's own private-commitments.json and every per-unit raw-commitments.json.

eld-rd-reviewer, post-run. Each file is read through a fresh FILE_SHARE_READ-only handle, so a file
still open for writing would fail rather than be hashed.
    python -I -S -B raw_manifest.py --run-dir <run> --out <private file>
Output paths are relative to the run directory; the private output stays outside Git.
"""
import argparse
import ctypes as ct
import datetime as dt
import hashlib
import json
import msvcrt
import os
from pathlib import Path

K32 = ct.WinDLL("kernel32", use_last_error=True)
K32.CreateFileW.restype = ct.c_void_p
K32.CreateFileW.argtypes = [ct.c_wchar_p, ct.c_uint32, ct.c_uint32, ct.c_void_p, ct.c_uint32, ct.c_uint32, ct.c_void_p]


def read_share_read(p):
    h = K32.CreateFileW(str(p), 0x80000000, 1, None, 3, 0x80, None)
    if h in (None, ct.c_void_p(-1).value):
        raise OSError(ct.get_last_error(), str(p))
    with os.fdopen(msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY), "rb") as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    run = Path(a.run_dir)
    files = {}
    for p in sorted(run.rglob("*")):
        if p.is_file():
            b = read_share_read(p)
            files[p.relative_to(run).as_posix()] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    pc = json.loads((run / "private-commitments.json").read_bytes())
    pc_diff = sorted(k for k in set(pc) | set(files) if k != "private-commitments.json"
                     and (k not in pc or k not in files or pc[k] != files[k]["sha256"]))
    unit_diff = {}
    for rc in sorted(run.glob("*/raw-commitments.json")):
        arm = rc.parent
        doc = json.loads(rc.read_bytes())
        rel = arm.name
        bad = sorted(k for k, v in doc.items() if files.get(f"{rel}/{k}", {}).get("sha256") != v)
        later = sorted(k[len(rel) + 1:] for k in files if k.startswith(rel + "/") and k[len(rel) + 1:] not in doc
                       and k[len(rel) + 1:] != "raw-commitments.json")
        unit_diff[rel] = {"committed": len(doc), "mismatch": bad, "written_after_commitment": later}
    out = {"schema": "wp47-claude-raw-manifest/1", "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
           "files": files, "file_count": len(files), "total_bytes": sum(v["bytes"] for v in files.values()),
           "private_commitments_differences": pc_diff, "unit_commitments": unit_diff}
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    Path(a.out).write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"files": len(files), "bytes": out["total_bytes"], "pc_diff": pc_diff,
                      "unit": {k: [v["committed"], v["mismatch"], v["written_after_commitment"]] for k, v in unit_diff.items()},
                      "manifest_sha256": hashlib.sha256(text.encode()).hexdigest()}))


if __name__ == "__main__":
    main()
