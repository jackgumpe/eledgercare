"""Summarize outcome-independent native costs for the registered six-page study."""
import argparse
import json
from pathlib import Path
from statistics import mean, median


def read(path):
    return json.loads(path.read_bytes())


def summarize(directory):
    units = read(directory / "admission-freeze.json")["study_family_units"]
    segments = {s["unit"]: s.get("native_unit", s["unit"]) for s in read(directory / "primary-freeze.json")["order"]}
    rows, loads, costs, matched = [], [], {}, {}
    for unit in units:
        label = unit["unit"]
        receipt = read(directory / "returns" / (segments[label] + ".json"))
        native = receipt.get("native_receipt", {})
        loads.append({"unit": label, "cold_load_s": native.get("cold_load_s"),
                      "warmup_s": native.get("warmup_wall_s"), "outer_s": receipt["outer_wall_s"],
                      "board_peak_used_MiB": receipt.get("whole_board_sampled_peak_used_MiB"),
                      "device_samples": receipt["samples"]})
        measured = [r for r in (receipt.get("opaque_native_rows") or {}).get("rows", []) if r.get("label") == "P"]
        by_arm = {(r["checkpoint"], r["arm"]): r for r in measured}
        if len(by_arm) != len(measured):
            raise ValueError("Duplicate observation in " + label)
        for position in unit["ordered_conditions"]:
            ck = "theta0-stock" if position["checkpoint"] == "theta0" else "fitted"
            arm = position["arm"]
            row = by_arm.get((ck, arm), {})
            group = ck + "/" + arm
            item = {k: row.get(k) for k in ("status", "finish_reason", "wall_s", "n_tokens", "final_block_calls",
                                             "model_forward_calls", "peak_allocated_bytes", "peak_reserved_bytes")}
            item.update(unit=label, checkpoint=ck, arm=arm, position=position["position"],
                        selected=(row.get("depth") or {}).get("n_selected"), observed=bool(row))
            rows.append(item)
            costs.setdefault(group, []).append(item)
        for ck in ("theta0-stock", "fitted"):
            dup, repeat = (by_arm.get((ck, a), {}) for a in ("duplicate", "repeat"))
            def delta(key):
                first, second = dup.get(key), repeat.get(key)
                return None if first is None or second is None else second - first
            matched.setdefault(ck, []).append({"unit": label, "duplicate_finish": dup.get("finish_reason"),
                "repeat_finish": repeat.get("finish_reason"), "length_change": delta("n_tokens"),
                "wall_change_s": delta("wall_s"), "final_block_call_change": delta("final_block_calls"),
                "observed_selected_counts": [(row.get("depth") or {}).get("n_selected") for row in (dup, repeat)]})
    totals = {}
    for group, vals in costs.items():
        elapsed = [x["wall_s"] for x in vals if isinstance(x["wall_s"], (float, int))]
        length = [x["n_tokens"] for x in vals if isinstance(x["n_tokens"], int)]
        work = [x["final_block_calls"] for x in vals if isinstance(x["final_block_calls"], int)]
        observed = [x for x in vals if x["observed"]]
        totals[group] = dict(assigned=len(vals), observed=len(observed), missing=len(vals)-len(observed),
            wall_observations=len(elapsed), mean_wall_s=mean(elapsed) if elapsed else None,
            median_wall_s=median(elapsed) if elapsed else None, total_wall_s=sum(elapsed) if elapsed else None,
            length_observations=len(length), total_output_tokens=sum(length) if length else None,
            call_observations=len(work), total_final_block_calls=sum(work) if work else None,
            final_block_basis="derived from native loop" if group.endswith("/stock") else "counted by controller")
    return {"phase": "primary", "units": len(units), "loads": loads, "rows": rows, "arm_totals": totals,
            "repeat_minus_duplicate_paired": matched,
            "timing_scope": "Warm synchronized native page call. Includes native generation and any active hooks. Cold load is measured separately within each process. Six designed families, one timing per measured condition and family.",
            "memory_scope": "Per-call PyTorch maxima are in bytes. Board peak uses sampled WDDM whole-device memory in MiB and includes resident desktop clients.",
            "physical_work": "Output length can change between the repeat and duplicate. Stock final-block calls are source-derived; other arms use the installed controller. All model forward counts use the native loop formula."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("packet", type=Path)
    p.add_argument("new_output", type=Path)
    args = p.parse_args()
    data = summarize(args.packet)
    with args.new_output.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
