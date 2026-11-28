"""Extract a git-archive tar of the peer freeze into a NEW private directory and verify bytes.

eld-rd-reviewer. Verifies (a) every file named in the peer source-manifest.json matches its
sha256 and (b) every exported docs/research/WP-0047 file equals its Git blob at the commit.
    python -I -S -B export_peer.py --tar <private tar> --dst <new private dir> --commit <sha>
"""
import argparse
import hashlib
import json
import subprocess
import tarfile
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tar", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    dst = Path(a.dst)
    dst.mkdir(exist_ok=False)
    with tarfile.open(a.tar) as t:
        t.extractall(dst, filter="data")
    w = dst / "docs" / "research" / "WP-0047"
    m = json.loads((w / "source-manifest.json").read_bytes())
    bad = [f for f, v in m["files"].items() if hashlib.sha256((w / f).read_bytes()).hexdigest() != v["sha256"]]
    diffs = []
    for p in sorted(w.iterdir()):
        blob = subprocess.run(["git", "hash-object", str(p)], capture_output=True, text=True).stdout.strip()
        want = subprocess.run(["git", "rev-parse", f"{a.commit}:docs/research/WP-0047/{p.name}"],
                              capture_output=True, text=True).stdout.strip()
        if blob != want:
            diffs.append(p.name)
    out = {"commit": a.commit, "files": len(list(w.iterdir())), "manifest_mismatches": bad, "blob_mismatches": diffs,
           "source_manifest_sha256": hashlib.sha256((w / "source-manifest.json").read_bytes()).hexdigest()}
    print(json.dumps(out))
    return 0 if not bad and not diffs else 1


if __name__ == "__main__":
    raise SystemExit(main())
