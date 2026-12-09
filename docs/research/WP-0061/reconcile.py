"""Reproduce the two frozen count analyses on the public synthetic worker projection."""
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "gemini"))
import constructor
import counts


def replay():
    ranges = json.loads((HERE.parents[1] / "coordination/WP-0061/ranges.json").read_bytes())
    source = [json.loads(gzip.decompress(p.read_bytes())) for p in sorted((HERE / "evidence").glob("*.json.gz"))]
    for run in source:
        run["complete_counters"] = run["complete_prior"]
    chair = counts.run()
    assert chair == json.loads((HERE / "evidence/results.json").read_bytes())
    peer = constructor.analyze({"ranges": ranges, "runs": source})
    spec = constructor._parse_ranges(ranges)
    keyed = []
    checks = Counter()
    for name, peer_name, expanded in (("leaf", "primary", False), ("including_named_wrappers", "helper_sensitivity", True)):
        primary, independent = chair[name], peer[peer_name]
        lookup = {r["id"]: r for r in independent["qualification"] + independent["scored_runs"]}
        for run, own in zip(source, primary["rows"], strict=True):
            other = lookup[run["id"]]
            assert own["id"] == run["id"] and own["clock"] == other["offset"]
            assert run["complete_prior"] == other["full_contract"]
            v, w = own["clock"]
            for ev in run["events"]:
                classes = counts.location(ev, ranges, expanded)
                received, _, _, _ = constructor.classify_event(ev, spec, expanded)
                assert received == classes
                q = ev["q"]
                phase_key = []
                for _, a, b in run["phases"]:
                    certain = a <= q + v and q + w < b
                    possible = a <= q + w and q + v < b
                    phase_key.append("C" if certain else "E" if possible else "O")
                    if possible:
                        assert ev["in_lifetime"]
                keyed.append([name, run["trace_sha256"], ev["ordinal"], "".join(sorted(classes)), phase_key])
                checks["address_set_comparisons"] += 1
            windows = list(zip(other["phase_names"] + ["combined"], ("phase1", "phase2", "union")))
            for a, b in windows:
                x, y = own["groups"][a], other["windows"][b]
                assert y["closure_ok"]
                for left, right in (("base", "raw_total"), ("certain", "certain"), ("edge", "edge"), ("outside", "outside"), ("unresolved", "certain_unresolved"), ("bounds", "robust"), ("tight", "common_offset")):
                    assert x[left] == y[right], (run["id"], left)
                checks["run_window_comparisons"] += 1
        for left, right in (("robust", "robust"), ("common_offset", "common_offset")):
            pairs = primary[left]["pairs"]
            for p, other in zip(pairs, independent["pairs"], strict=True):
                assert p["pair"] == other["pair"] and p["complete_prior"] == other["full_contract"]
                assert p["bounds"] == other["contrasts"]["union"][right]
                checks["pair_interval_triples"] += 1
            for drop, result in ((False, "all_pairs"), (True, "full_pairs_drop_p5")):
                selected = [p for p in pairs if not drop or p["complete_prior"]]
                for order in ("overall", "ON-first", "OFF-first"):
                    members = [p for p in selected if order == "overall" or (order == "ON-first") == p["on_first"]]
                    remote = independent[result][order]
                    assert remote["pair_ids"] == [p["pair"] for p in members]
                    for c in counts.CLASSES:
                        native = [Fraction(sum(p["bounds"][c][i] for p in members), len(members)) for i in (0, 1)]
                        assert native == list(map(Fraction, remote["union"][right][c]["mean_exact"]))
                        checks["subset_interval_comparisons"] += 1
    keys = {(r["trace_sha256"], e["ordinal"]) for r in source for e in r["events"]}
    assert len(keys) == sum(len(r["events"]) for r in source)
    digest = hashlib.sha256(json.dumps(sorted(keyed), separators=(",", ":")).encode("ascii")).hexdigest()
    return {"trace_ordinal_keys": len(keys), **checks, "keyed_classes_and_phase_sha256": digest}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
