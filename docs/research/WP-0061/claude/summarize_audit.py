"""Tabulate runtime-audit.json (aggregate-only) against the chair's published tables.

  python -I -B docs/research/WP-0061/claude/summarize_audit.py [runtime-audit.json]
"""
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("runtime-audit.json")
d = json.loads(path.read_text())
print("groups boot/ntdll/ntoskrnl:", *(sorted(Counter(d[k].values()).items()) for k in
                                      ("boot_time_group", "worker_ntdll_base_group", "ntoskrnl_base_group")))
CHK = ("count_matches_manifest", "lifetime_matches_manifest", "markers_match_manifest")
tot = Counter()
for u in d["units"]:
    c, cmp_, h = u["checks"], u["comparison"], u["header"]
    allcmp = all(cmp_[k] == cmp_["published"] for k in cmp_ if k.endswith("_equal") and k != "ordinal_sets_equal") and cmp_["rva_equal"] == cmp_["rva_compared"]
    tag = ("Q" if u["qualification"] else "S") + u["arm"]
    print(u["unit"], tag, "events", u["reader"]["events"], "samples", c["samples"], "hb", c.get("high_bit", 0),
          "zero", c.get("zero_or_missing", 0), "outside_life", c.get("outside_lifetime", 0),
          "v2/16B", c.get("version_2", 0), c.get("width_8_bytes_16", 0),
          "hdr", h["pointer_size"], h["clock_type"], h["perf_freq"], h["events_lost"], h["buffers_lost"],
          "checks", all(c[k] for k in CHK), "cmp_all", allcmp, cmp_["ordinal_sets_equal"],
          "ntdll", c.get("ntdll_mappings"), c.get("ntdll_header_matches_pin"), c.get("ntdll_rsds_matches_pin"),
          "stack", c.get("stack_leaf_agrees", 0), c.get("stack_leaf_differs", 0), c.get("stack_none", 0),
          "hdrtid", c.get("header_tid_ffffffff", 0), c.get("header_tid_zero", 0), c.get("header_tid_other", 0),
          "kernel1", c.get("kernel_in_one_image", 0),
          "user0/2", c.get("user_image_count_0", 0), c.get("user_image_count_2", 0))
    if not u["qualification"]:
        for k, v in u["compute_header_binding"].items():
            tot[(u["arm"], "hdr", k)] += v
        for k, v in u["compute_strict_codeview"].items():
            tot[(u["arm"], "strict", k)] += v
        for k in ("samples", "high_bit", "outside_lifetime", "stack_leaf_agrees", "stack_none"):
            tot[(u["arm"], "all", k)] += c.get(k, 0)
for u in d["units"]:
    print(u["unit"], "stackwalk", u["checks"]["stack_walk_ops"], "ktc", u["other"], "extra", {k: v for k, v in u["checks"].items() if k.startswith(("stack_events", "stack_differs", "ntdll_binding"))})
for k in sorted(tot):
    print(k, tot[k])

# paired C/H/K point counts per workload under the header-binding variant (all edges are zero)
pairs = {}
for u in d["units"]:
    if not u["qualification"]:
        pairs.setdefault(u["pair"], {})[u["arm"]] = u["compute_header_binding"]
for variant, keep in (("eight", range(1, 9)), ("seven", [p for p in range(1, 9) if p != 5])):
    m = {k: Fraction(sum(pairs[p]["ON"].get(k, 0) - pairs[p]["OFF"].get(k, 0) for p in keep), len(keep)) for k in "CHK"}
    print(variant, {k: str(v) for k, v in m.items()},
          "unresolved", sum(pairs[p][a].get(x, 0) for p in keep for a in ("ON", "OFF") for x in ("unresolved_CH", "unresolved_CHK")),
          "edge", sum(pairs[p][a].get("edge", 0) for p in keep for a in ("ON", "OFF")))
print("pair5 header-binding ON/OFF", pairs[5]["ON"], pairs[5]["OFF"])

# Model-dependent robustness of the C contrast: exact sign-flip enumeration (pairs exchangeable
# with symmetric differences under no effect) and leave-one-pair-out means. Descriptive only.
from itertools import product
for variant, keep in (("seven", [p for p in range(1, 9) if p != 5]), ("eight", list(range(1, 9)))):
    diff = {p: pairs[p]["ON"].get("C", 0) - pairs[p]["OFF"].get("C", 0) for p in keep}
    obs = sum(diff.values())
    flips = [sum(s * abs(x) for s, x in zip(signs, diff.values())) for signs in product((1, -1), repeat=len(diff))]
    ge = sum(f >= obs for f in flips)
    loo = {p: str(Fraction(obs - diff[p], len(keep) - 1)) for p in keep}
    print(variant, "C per pair", diff, "sum", obs, "sign-flip P(sum>=obs)", "%d/%d" % (ge, len(flips)),
          "positive pairs", sum(x > 0 for x in diff.values()), "leave-one-out means", loo)
