"""Write normalized public copies of the reviewer's pre-run results (no host paths, no keys, no raw).

eld-rd-reviewer.
    python -I -S -B publish_prerun.py --scratch <private WP-0047/claude dir> --out <docs/reviews/WP-0047/prerun/results>
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

LEAK = re.compile(r"(?i)[A-Z]:[\\/]|\\Users\\|/Users/|" + re.escape(Path.home().name) + r"|eLedgerCare-(Speed|Q0)|Asp\.net")


def put(p, obj):
    text = json.dumps(obj, indent=1, sort_keys=True) + "\n"
    m = LEAK.search(text)
    if m:
        raise SystemExit(f"leak in {p.name}: {m.group(0)!r}")
    p.write_text(text, encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s, out = Path(a.scratch), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    po = json.loads((s / "peer-offline-01" / "summary.json").read_bytes())
    pub = {}
    for k, v in po.items():
        if "exit" in v:
            pub[k] = {"exit": v["exit"], "started_utc": v["started_utc"], "ended_utc": v["ended_utc"]}
            sj = v.get("stdout_json")
            if isinstance(sj, dict):
                pub[k]["stdout"] = {x: y for x, y in sj.items() if x not in ("refusal",)}
        else:
            pub[k] = v
    put(out / "peer-offline-01.json", {"schema": "wp47-claude-peer-offline/1", "export_commit":
                                       "d643007c94383fbc8eed4d9e13420be1a8f1883a", "runs": pub})
    for name in ("prerun-e2e-01", "prerun-e2e-02"):
        r = json.loads((s / f"{name}.json").read_bytes())
        keep = {}
        for v, rec in r["variants"].items():
            keep[v] = {k: rec[k] for k in ("build_exit", "author_exit", "adapter_exit", "check_exit", "comparison",
                                           "all_expected") if k in rec}
            for side in ("author", "reviewer"):
                if side in rec:
                    keep[v][side] = rec[side]
            if "adapter_index" in rec:
                keep[v]["adapter_index"] = rec["adapter_index"]
        put(out / f"{name}.json", {"schema": "wp47-claude-prerun-e2e-public/1", "variants": keep, "summary": r["summary"]})
    bc = json.loads((s / "bridge-cross-01.json").read_bytes())
    put(out / "bridge-cross-01.json", bc)
    st = json.loads((s / "dev" / "selftest-03.json").read_bytes())
    put(out / "selftest-03.json", st)
    adm = json.loads((s / "decisive-01-aux" / "admission.json").read_bytes())
    sr = adm["os7"]["SystemRoot"]["value"]
    def norm(v):
        return v.replace(sr, "@system_root").replace(sr.lower(), "@system_root") if isinstance(v, str) else v
    padm = dict(adm)
    padm["path_value"] = norm(adm["path_value"])
    padm["os7"] = {k: {"state": x["state"], "value": norm(x["value"])} for k, x in adm["os7"].items()}
    padm["private_admission_sha256"] = hashlib.sha256((s / "decisive-01-aux" / "admission.json").read_bytes()).hexdigest()
    padm["normalization"] = "SystemRoot value replaced by @system_root in this public copy; the private binding holds exact strings"
    put(out.parent / "admission-binding-d643007c.json", padm)
    print("published", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()
