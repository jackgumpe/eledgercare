"""Verify branch ancestry, immutable report authorship and every public WP-0050 byte."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
from urllib.parse import quote

BASE = "597c007f9d54a3dbd41a45d6426b8838542a39fa"
BRANCHES = ("coordination/bootstrap", "research/wp-0050-located-fields", "review/wp-0050-located-fields")
SLOTS = {"001": "eld-owner-probe", "002": "eld-rd-reviewer", "003": "eld-coordinator"}
previous = Path(__file__).resolve().parents[1] / "WP-0049/verify_publication.py"
spec = importlib.util.spec_from_file_location("prior_receipt", previous)
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)
git = transport.git


def heads():
    lines = git("ls-remote", "--exit-code", "origin", *["refs/heads/" + b for b in BRANCHES]).decode().splitlines()
    result = {ref.removeprefix("refs/heads/"): h for h, ref in map(str.split, lines)}
    if set(result) != set(BRANCHES):
        raise ValueError("Missing publication branch")
    return result


def verify(head):
    remote = heads()
    if head != remote[BRANCHES[0]]:
        raise ValueError("The requested verification target differs from the live integration")
    for ancestor in (BASE, *remote.values()):
        git("merge-base", "--is-ancestor", ancestor, head)
    files = git("diff", "--name-only", "--no-renames", BASE, head).decode().splitlines()
    areas = tuple(f"docs/{area}/WP-0050/" for area in ("coordination", "research", "reviews"))
    reports = {}
    for sequence, role in SLOTS.items():
        match = [f for f in files if f.startswith(f"docs/agent-reports/{role}/WP-0050/{sequence}_")]
        if len(match) != 1:
            raise ValueError(f"Unexpected report inventory for {role}")
        path = match[0]
        publications = git("log", "--format=%H", "--diff-filter=A", f"{BASE}..{head}", "--", path).decode().splitlines()
        if len(publications) != 1 or git("rev-parse", head + ":" + path) != git("rev-parse", publications[0] + ":" + path):
            raise ValueError("Report changed after publication")
        reports[path] = publications[0]
    if any(f not in ("INDEX.md", "CURRENT.md") and f not in reports and not f.startswith(areas) for f in files):
        raise ValueError("Changes outside the released packet")
    def compare(path):
        body = transport.download("https://raw.githubusercontent.com/jackgumpe/eledgercare/" + head + "/" + quote(path))
        if body != git("show", head + ":" + path):
            raise ValueError("Different public bytes for " + path)
        return path, {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                      "git_blob": git("rev-parse", head + ":" + path).decode().strip()}
    with ThreadPoolExecutor(max_workers=5) as workers:
        downloaded = dict(workers.map(compare, files))
    if heads() != remote:
        raise ValueError("A branch changed during verification")
    return {"verified_utc": datetime.now(timezone.utc).isoformat(), "base": BASE, "verified_integration": head,
            "live_branches": remote, "immutable_report_publications": reports, "downloaded_files": downloaded}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("head")
    parser.add_argument("new_receipt", type=Path)
    args = parser.parse_args()
    result = verify(args.head)
    with args.new_receipt.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(args.head, len(result["downloaded_files"]), "public files verified")
