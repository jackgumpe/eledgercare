"""Exploratory ON-only stack-record delay totals per compute window (ticks are 0.1 us at 10 MHz).

  python -I -B docs/research/WP-0061/claude/stack_delay.py [runtime-audit.json]
"""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("runtime-audit.json")
d = json.loads(path.read_text())
tot_first = tot_last = n = ns = nsum = 0
runs = 0
for u in d["units"]:
    if u["arm"] != "ON":
        continue
    s = u["exploratory_stack_delay_compute"]
    f, l, o = s["first"], s["last"], s["worker_stacks_without_a_base_sample"]
    print(u["unit"], "n", f["n"], "first_ms_sum", round(f["sum_ticks"] / 1e4, 3), "last_ms_sum", round(l["sum_ticks"] / 1e4, 3),
          "first_us p50/p90/p99/max", [None if f[k] is None else f[k] / 10 for k in ("p50", "p90", "p99", "max")],
          "neg", f["negative"], "nonsample_records", o.get("records_compute", 0),
          "nonsample_ms_sum", round(o.get("sum_delay_ticks_compute", 0) / 1e4, 3))
    if not u["qualification"]:
        runs += 1
        tot_first += f["sum_ticks"]
        tot_last += l["sum_ticks"]
        n += f["n"]
        ns += o.get("records_compute", 0)
        nsum += o.get("sum_delay_ticks_compute", 0)
print("scored ON runs", runs, "samples", n, "mean per workload: first", round(tot_first / 1e4 / runs, 3), "ms; last",
      round(tot_last / 1e4 / runs, 3), "ms; non-sample worker stack records", ns / runs, "delay", round(nsum / 1e4 / runs, 3), "ms")
