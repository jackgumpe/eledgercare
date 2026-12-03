"""Write normalized public copies of the reviewer's r2 gate evidence (no host paths, keys or raw files).

eld-rd-reviewer.
    python -I -S -B publish_gate.py --scratch <private WP-0047/claude dir> --out <docs/reviews/WP-0047/prerun/gate>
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


def load(p):
    return json.loads(Path(p).read_bytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s, out = Path(a.scratch), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    po = load(s / "peer-offline-r2-01" / "summary.json")
    pub = {}
    for k, v in po.items():
        if "exit" in v:
            pub[k] = {"exit": v["exit"], "started_utc": v["started_utc"], "ended_utc": v["ended_utc"]}
            if isinstance(v.get("stdout_json"), dict):
                pub[k]["stdout"] = {x: y for x, y in v["stdout_json"].items() if x != "refusal"}
        else:
            pub[k] = v
    put(out / "peer-offline-r2-01.json", {"schema": "wp47-claude-peer-offline/2", "export_commit":
                                          "2dc63e2a2896ec452fef0db07819441cd09fd9d0", "source_rel": "docs/research/WP-0047/r2",
                                          "runs": pub})
    for name in ("prerun-e2e-r2-01", "prerun-e2e-03"):
        r = load(s / f"{name}.json")
        keep = {v: {k: rec[k] for k in ("build_exit", "author_exit", "adapter_exit", "check_exit", "comparison", "all_expected",
                                        "author", "reviewer", "adapter_index") if k in rec}
                for v, rec in r["variants"].items()}
        put(out / f"{name}.json", {"schema": "wp47-claude-prerun-e2e-public/2", "variants": keep, "summary": r["summary"]})
    for name in ("bridge-cross-r2-01", "bridge-cross-r2-02", "bridge-exact-01"):
        put(out / f"{name}.json", load(s / f"{name}.json"))
    put(out / "selftest-04.json", load(s / "dev" / "selftest-04.json"))
    ip = load(s / "decisive-01-aux-r2" / "intake-pre.json")
    put(out / "intake-pre-r2.json", {"schema": "wp47-claude-intake-receipt/1", "utc": ip["utc"],
                                     "static_pin_summary": ip["static_pin_summary"], "pyvenv_cfg": ip["pyvenv_cfg"],
                                     "site_dirs_pth": {k: [x["path"] for x in d.get("pth", [])] for k, d in ip["site_dirs"].items()},
                                     "underscore_pth": ip["underscore_pth"], "model_revision_witness": ip["model_revision_witness"],
                                     "registry_pythonpath": ip["registry_pythonpath"],
                                     "disk_free_gib": round(ip["disk_free_bytes_speed_root"] / 2 ** 30, 1),
                                     "elapsed_seconds": ip["elapsed_seconds"],
                                     "private_file_sha256": hashlib.sha256((s / "decisive-01-aux-r2" / "intake-pre.json").read_bytes()).hexdigest()})
    log = load(s / "decisive-01-aux-r2" / "repro-pre-log.json")
    put(out / "repro-pre-log-r2.json", [{k: x.get(k) for k in ("step", "ok", "exit", "utc", "started_utc", "ended_utc")} for x in log])
    adm = load(s / "decisive-01-aux-r2" / "admission.json")
    sr = adm["os7"]["SystemRoot"]["value"]
    n = lambda v: v.replace(sr, "@system_root") if isinstance(v, str) else v
    padm = dict(adm, path_value=n(adm["path_value"]),
                os7={k: {"state": x["state"], "value": n(x["value"])} for k, x in adm["os7"].items()},
                private_admission_sha256=hashlib.sha256((s / "decisive-01-aux-r2" / "admission.json").read_bytes()).hexdigest(),
                normalization="SystemRoot replaced by @system_root here; the private binding holds the exact strings")
    put(out.parent / "admission-binding-r2.json", padm)
    plans = {n_: hashlib.sha256((s / n_).read_bytes()).hexdigest()
             for n_ in ("ready-plan.json", "launch-plan.json", "ready-plan-d643007c.json")}
    put(out / "private-plan-digests.json", {"schema": "wp47-claude-private-plan-digests/1", "files": plans,
                                            "location": "@speed_root/WP-0047/claude/"})
    print("published", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()
