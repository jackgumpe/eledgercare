"""Extract a git-archive tar of the peer freeze into a NEW private directory and verify bytes.

eld-rd-reviewer. Verifies (a) every file named in the source-manifest.json under --source-rel
matches its sha256 and (b) every exported file under docs/research/WP-0047 (recursively) equals
its Git blob at the commit.
    python -I -S -B export_peer.py --tar <private tar> --dst <new private dir> --commit <sha> [--source-rel <rel>]
Change after the d643007c review (disclosed): --source-rel (default docs/research/WP-0047, the
original behaviour) and a recursive blob check, so r2/ subdirectories are verified as well.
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
    ap.add_argument("--source-rel", default="docs/research/WP-0047")
    a = ap.parse_args()
    dst = Path(a.dst)
    dst.mkdir(exist_ok=False)
    with tarfile.open(a.tar) as t:
        t.extractall(dst, filter="data")
    src = dst / a.source_rel
    m = json.loads((src / "source-manifest.json").read_bytes())
    bad = [f for f, v in m["files"].items() if hashlib.sha256((src / f).read_bytes()).hexdigest() != v["sha256"]]
    w = dst / "docs" / "research" / "WP-0047"
    files = sorted(p for p in w.rglob("*") if p.is_file())
    diffs = []
    for p in files:
        rel = p.relative_to(dst).as_posix()
        blob = subprocess.run(["git", "hash-object", str(p)], capture_output=True, text=True).stdout.strip()
        want = subprocess.run(["git", "rev-parse", f"{a.commit}:{rel}"], capture_output=True, text=True).stdout.strip()
        if blob != want:
            diffs.append(rel)
    out = {"commit": a.commit, "source_rel": a.source_rel, "files_checked_against_git": len(files),
           "manifest_files": len(m["files"]), "manifest_mismatches": bad, "blob_mismatches": diffs,
           "source_manifest_sha256": hashlib.sha256((src / "source-manifest.json").read_bytes()).hexdigest()}
    print(json.dumps(out))
    return 0 if not bad and not diffs else 1


if __name__ == "__main__":
    raise SystemExit(main())
