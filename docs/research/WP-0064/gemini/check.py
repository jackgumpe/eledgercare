"""Offline, deterministic verification for WP-0064 (eld-math-reviewer).

Uses Python standard library only. Reads pinned repository files and archived
WP-0055/0056/0058/0059 records, verifies exact byte footprints, finite-precision
counterexamples, and integer-time DAG schedules, and prints JSON to stdout.
No timers, device queries, third-party imports, or file writes.
"""

from __future__ import annotations

import gzip
import itertools
import json
import math
import struct
import subprocess
from collections import Counter
from fractions import Fraction
from pathlib import Path


def f32(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", x))[0]


def bf16(x: float) -> float:
    bits = struct.unpack("<I", struct.pack("<f", x))[0]
    exp = (bits >> 23) & 0xFF
    if exp == 0xFF:
        if (bits & 0x7FFFFF) != 0:
            bits = (bits & 0xFFFF0000) | 0x00400000
        return struct.unpack("<f", struct.pack("<I", bits & 0xFFFF0000))[0]
    lsb = (bits >> 16) & 1
    rounded = (bits + 0x7FFF + lsb) & 0xFFFF0000
    return struct.unpack("<f", struct.pack("<I", rounded))[0]


def f32_hex(x: float) -> str:
    return f"0x{struct.unpack('<I', struct.pack('<f', x))[0]:08x}"


def exact_median(values: list[int]) -> Fraction:
    s = sorted(values)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return Fraction(s[mid], 1)
    return Fraction(s[mid - 1] + s[mid], 2)


def frac_ms(ns: int | Fraction, digits: int = 6) -> float:
    return round(float(Fraction(ns) / 1_000_000), digits)


def frac_us(ns: int | Fraction, digits: int = 3) -> float:
    return round(float(Fraction(ns) / 1_000), digits)


def verify_pins(root: Path) -> tuple[dict, dict]:
    inp = json.loads((root / "docs/coordination/WP-0064/inputs.json").read_text("utf-8"))
    base = inp["integration_base"]
    base_mismatches = []
    head_diffs = []
    for rel, expected in inp["objects"].items():
        got_base = subprocess.check_output(
            ["git", "rev-parse", f"{base}:{rel}"], cwd=root, text=True
        ).strip()
        if got_base != expected:
            base_mismatches.append(rel)
        got_head = subprocess.check_output(
            ["git", "rev-parse", f"HEAD:{rel}"], cwd=root, text=True
        ).strip()
        if got_head != expected:
            head_diffs.append(rel)
    head_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    anc = subprocess.run(
        ["git", "merge-base", "--is-ancestor", base, "HEAD"], cwd=root
    )
    assert not base_mismatches, f"base mismatches: {base_mismatches}"
    assert anc.returncode == 0, "integration_base must be an ancestor of HEAD"
    assert sorted(head_diffs) == ["CURRENT.md", "INDEX.md"]
    summary = {
        "integration_base": base,
        "head": head_sha,
        "base_is_ancestor_of_head": anc.returncode == 0,
        "pinned_object_count": len(inp["objects"]),
        "base_mismatches": len(base_mismatches),
        "head_changed_pinned_objects": sorted(head_diffs),
        "previous_paper": inp["previous_paper"],
        "checkpoint": inp["checkpoint"],
        "archive": inp["archive"],
    }
    return inp, summary


def analyze_model_and_pages(root: Path) -> dict:
    cfg = json.loads((root / "research/astra/sources/hf-config.json.txt").read_text("utf-8"))
    manifest = json.loads((root / "workers/local_ocr/manifests/model-files.json").read_text("utf-8"))
    clocks58 = json.loads((root / "docs/research/WP-0058/page/page-clocks.json").read_text("utf-8"))
    sum56 = json.loads((root / "docs/research/WP-0056/evidence/summary.json").read_text("utf-8"))
    obs55 = json.loads((root / "docs/research/WP-0055/evidence/observations.json").read_text("utf-8"))

    d = cfg["hidden_size"]
    d_e = cfg["moe_intermediate_size"]
    d_dense = cfg["intermediate_size"]
    e_routed = cfg["n_routed_experts"]
    k_top = cfg["num_experts_per_tok"]
    e_shared = cfg["n_shared_experts"]
    n_layers = cfg["num_hidden_layers"]
    n_dense = cfg["first_k_dense_replace"]
    moe_freq = cfg["moe_layer_freq"]
    vocab = cfg["vocab_size"]
    assert moe_freq == 1 and cfg["ep_size"] == 1
    assert cfg["norm_topk_prob"] is False
    assert cfg["routed_scaling_factor"] == 1.0
    assert cfg["scoring_func"] == "softmax"
    assert cfg["topk_method"] == "greedy"
    assert cfg["hidden_act"] == "silu"

    n_moe = sum(
        1 for li in range(n_layers) if li >= n_dense and li % moe_freq == 0
    )
    assert n_moe == 11

    bpe = 2
    expert_params = 3 * d_e * d
    expert_bytes = expert_params * bpe
    layer_routed_bytes = e_routed * expert_bytes
    all_routed_params = n_moe * e_routed * expert_params
    all_routed_bytes = all_routed_params * bpe
    active_layer_bytes = k_top * expert_bytes
    active_token_bytes = n_moe * active_layer_bytes
    shared_layer_bytes = 3 * (e_shared * d_e) * d * bpe
    dense_layer_bytes = 3 * d_dense * d * bpe
    gate_layer_bf16_bytes = e_routed * d * bpe
    gate_layer_fp32_bytes = e_routed * d * 4
    lm_head_bytes = vocab * d * bpe
    total_params = clocks58["teardown"]["fingerprint"]["numel"]
    assert total_params == 3_343_978_240
    total_param_bytes = total_params * bpe
    gib = 1024 ** 3
    mib = 1024 ** 2

    scored_rows = [r for r in sum56["rows"] if r["row"] != "00-warmup"]
    assert len(scored_rows) == 6
    outer_ns = [r["outer_ns"] for r in scored_rows]
    a15_mean_ns = Fraction(sum(outer_ns[:5]), 5)
    a6_ns = Fraction(outer_ns[5], 1)

    alloc_set = set()
    res_set = set()
    pf_times = []
    d_inner_ns = []
    for r in scored_rows:
        tag = r["row"]
        w = json.loads(
            (root / f"docs/research/WP-0056/evidence/rows/{tag}/window-001.json").read_text("utf-8")
        )
        alloc_set.add(w["vram"]["cuda_max_allocated_bytes"])
        res_set.add(w["vram"]["cuda_max_reserved_bytes"])
        pf_times.append(w["prefill_time_s"])
        cm = w["clock_marks_ns"]
        d_inner_ns.append(cm["generate_end"] - cm["first_token"])
        assert w["prompt_len"] == 279 and w["forward_count"] == 364
        assert w["visual_tokens"] == 273

    assert len(alloc_set) == 1 and len(res_set) == 1
    peak_alloc = next(iter(alloc_set))
    peak_res = next(iter(res_set))
    d_a15_mean_ns = Fraction(sum(d_inner_ns[:5]), 5)
    d_a6_ns = Fraction(d_inner_ns[5], 1)

    wp55_a = [
        a["clocks"]["outer_sync_s"]
        for a in obs55["assignments"]
        if a["arm"] == "A"
    ]

    m_decode = 363
    singleton_moe_calls = n_moe * m_decode
    total_moe_calls = n_moe * (m_decode + 1)
    assert singleton_moe_calls == 3993 and total_moe_calls == 4004

    budgets = {}
    for pct in (1, 5, 10):
        q = Fraction(pct, 100)
        budgets[f"q_{pct}pct"] = {
            "a15_total_s": round(float(q * a15_mean_ns / 1_000_000_000), 6),
            "a15_per_call_us": round(float(q * a15_mean_ns / singleton_moe_calls / 1_000), 3),
            "a6_total_s": round(float(q * a6_ns / 1_000_000_000), 6),
            "a6_per_call_us": round(float(q * a6_ns / singleton_moe_calls / 1_000), 3),
        }

    return {
        "dims": {
            "d": d,
            "d_e": d_e,
            "d_dense": d_dense,
            "d_shared": e_shared * d_e,
            "E": e_routed,
            "K": k_top,
            "E_shared": e_shared,
            "L": n_layers,
            "L_dense": n_dense,
            "L_moe": n_moe,
            "V": vocab,
            "prompt_len_S": 279,
            "visual_tokens": 273,
            "decode_forwards_M": m_decode,
            "singleton_moe_calls": singleton_moe_calls,
            "total_moe_calls": total_moe_calls,
        },
        "bytes": {
            "manifest_weight_bytes": manifest["weight_bytes"],
            "fingerprint_params": total_params,
            "fingerprint_bf16_bytes": total_param_bytes,
            "routed_params": all_routed_params,
            "routed_param_share_pct": round(100.0 * all_routed_params / total_params, 3),
            "one_expert_bytes": expert_bytes,
            "one_expert_mib": expert_bytes / mib,
            "layer_routed_bytes": layer_routed_bytes,
            "layer_routed_mib": layer_routed_bytes / mib,
            "all_routed_bytes": all_routed_bytes,
            "all_routed_gib": round(all_routed_bytes / gib, 4),
            "active_layer_bytes": active_layer_bytes,
            "active_layer_mib": active_layer_bytes / mib,
            "active_token_bytes": active_token_bytes,
            "active_token_mib": active_token_bytes / mib,
            "shared_layer_bytes": shared_layer_bytes,
            "shared_layer_mib": shared_layer_bytes / mib,
            "dense_layer_bytes": dense_layer_bytes,
            "dense_layer_mib": dense_layer_bytes / mib,
            "gate_layer_bf16_bytes": gate_layer_bf16_bytes,
            "gate_layer_fp32_bytes": gate_layer_fp32_bytes,
            "lm_head_bytes": lm_head_bytes,
            "lm_head_mib": lm_head_bytes / mib,
            "counts_dtoh_bytes": e_routed * 8,
            "topk_idx_dtoh_bytes": k_top * 8,
            "all64_over_active_ratio": str(Fraction(e_routed, k_top)),
            "naive_gather_over_active_ratio": 3,
            "peak_allocated_bytes": peak_alloc,
            "peak_allocated_gib": round(peak_alloc / gib, 4),
            "peak_reserved_bytes": peak_res,
            "peak_reserved_gib": round(peak_res / gib, 4),
            "reserved_plus_dup_routed_bytes": peak_res + all_routed_bytes,
            "reserved_plus_dup_routed_gib": round((peak_res + all_routed_bytes) / gib, 4),
        },
        "wp0056": {
            "a15_mean_s": round(float(a15_mean_ns / 1_000_000_000), 7),
            "a6_s": round(float(a6_ns / 1_000_000_000), 7),
            "spread_pct": round(100.0 * sum56["spread"], 6),
            "prefill_time_min_s": round(min(pf_times), 4),
            "prefill_time_max_s": round(max(pf_times), 4),
            "d_a15_mean_s": round(float(d_a15_mean_ns / 1_000_000_000), 7),
            "d_a15_per_decode_ms": round(float(d_a15_mean_ns / m_decode / 1_000_000), 3),
            "d_a6_s": round(float(d_a6_ns / 1_000_000_000), 7),
            "d_a6_per_decode_ms": round(float(d_a6_ns / m_decode / 1_000_000), 3),
        },
        "wp0055_a_outer_sync_s": wp55_a,
        "opportunity_budgets": budgets,
    }


def analyze_wp0058(root: Path, model_info: dict) -> dict:
    with gzip.open(root / "docs/research/WP-0058/page/timeline.json.gz", "rt", encoding="utf-8") as f:
        tl = json.load(f)
    with gzip.open(root / "docs/research/WP-0059/evidence/operators.json.gz", "rt", encoding="utf-8") as f:
        op_data = json.load(f)

    gpus = sorted(tl["gpu"], key=lambda g: (g["start"], g["end"]))
    apis = sorted(tl["api"], key=lambda a: (a["start"], a["end"]))
    scopes = sorted(tl["scopes"], key=lambda s: (s["start"], -s["end"]))
    ops = sorted(op_data["ops"], key=lambda o: (o["start"], -o["end"]))

    assert len(gpus) == 6974 and len(apis) == 7745 and len(ops) == 22454
    for g1, g2 in zip(gpus, gpus[1:]):
        assert g1["end"] < g2["start"], "GPU intervals must be strictly disjoint"
    streams = {(g["device"], g["context"], g["stream"]) for g in gpus}
    assert streams == {(0, 1, 7)}

    gpu_by_corr = {g["corr"]: g for g in gpus}
    api_by_corr = {}
    for a in apis:
        c = a.get("corr")
        if c in gpu_by_corr:
            assert c not in api_by_corr
            api_by_corr[c] = a
    assert len(api_by_corr) == 6974
    gpu_idx = {g["corr"]: i for i, g in enumerate(gpus)}

    def inside(child: dict, parent: dict) -> bool:
        return parent["start"] <= child["start"] and child["end"] <= parent["end"]

    def by_scope(name: str) -> list[dict]:
        return [s for s in scopes if s["name"] == name]

    fwds = by_scope("wp55/model_forward")
    dash = by_scope("wp55/dash_decode")
    moe = by_scope("wp55/moe")
    gate = by_scope("wp55/moe_gate")
    moei = by_scope("wp55/moe_infer")
    mlps = by_scope("wp55/mlp")
    assert len(fwds) == 2 and len(dash) == 24 and len(moe) == 22 and len(moei) == 22 and len(mlps) == 156

    for s in moei:
        for a in apis:
            assert not (a["start"] < s["start"] < a["end"] or a["start"] < s["end"] < a["end"])

    mlp_routed = [m for m in mlps if any(inside(m, mi) for mi in moei)]
    mlp_shared = [m for m in mlps if any(inside(m, mo) for mo in moe) and m not in mlp_routed]
    mlp_dense = [m for m in mlps if not any(inside(m, mo) for mo in moe)]
    assert len(mlp_routed) == 132 and len(mlp_shared) == 22 and len(mlp_dense) == 2

    def scope_stats(items: list[dict]) -> dict:
        h_ns = [s["end"] - s["start"] for s in items]
        g_ns = []
        k_cnt = Counter()
        c_cnt = Counter()
        sy_cnt = Counter()
        for s in items:
            a_in = [a for a in apis if inside(a, s)]
            g_in = [gpu_by_corr[a["corr"]] for a in a_in if a.get("corr") in gpu_by_corr]
            g_ns.append(sum(g["end"] - g["start"] for g in g_in))
            k_cnt[sum(1 for g in g_in if g["cat"] == "kernel")] += 1
            c_cnt[sum(1 for g in g_in if g["cat"] == "gpu_memcpy")] += 1
            sy_cnt[sum(1 for a in a_in if "Synchronize" in a["name"])] += 1
        return {
            "count": len(items),
            "host_sum_ns": sum(h_ns),
            "host_sum_ms": frac_ms(sum(h_ns)),
            "gpu_sum_ns": sum(g_ns),
            "gpu_sum_ms": frac_ms(sum(g_ns)),
            "kernels_per_call": dict(sorted(k_cnt.items())),
            "copies_per_call": dict(sorted(c_cnt.items())),
            "syncs_per_call": dict(sorted(sy_cnt.items())),
        }

    # Detailed 22 moe_infer breakdown
    pre_h, loop_h, post_h = [], [], []
    pre_g, loop_g, post_g = 0, 0, 0
    dtoh_dev, dtoh_api, sync_api, aten_to = [], [], [], []
    gpu_spans = []
    root_seqs = Counter()
    moei_op_counts = Counter()
    routed_shapes = Counter()
    routed_gemvx_ns = []
    routed_kernels = Counter()
    min_sy_bound_ns = None
    dtoh_prev_diffs = {}

    for s in moei:
        child_mlps = sorted([m for m in mlp_routed if inside(m, s)], key=lambda x: x["start"])
        assert len(child_mlps) == 6
        t1, t2 = child_mlps[0]["start"], child_mlps[-1]["end"]
        pre_h.append(t1 - s["start"])
        loop_h.append(t2 - t1)
        post_h.append(s["end"] - t2)

        a_in = [a for a in apis if inside(a, s)]
        g_in = sorted([gpu_by_corr[a["corr"]] for a in a_in if a.get("corr") in gpu_by_corr], key=lambda g: g["start"])
        gpu_spans.append(g_in[-1]["end"] - g_in[0]["start"])
        for a in a_in:
            g = gpu_by_corr.get(a.get("corr"))
            if g is None:
                continue
            d_ns = g["end"] - g["start"]
            if a["end"] <= t1:
                pre_g += d_ns
            elif a["start"] >= t2:
                post_g += d_ns
            else:
                loop_g += d_ns

        sy = [a for a in a_in if a["name"] == "cudaStreamSynchronize"]
        dtoh = [
            a for a in a_in
            if a["name"] == "cudaMemcpyAsync" and "DtoH" in gpu_by_corr[a["corr"]]["name"]
        ]
        assert len(sy) == 1 and len(dtoh) == 1
        gd = gpu_by_corr[dtoh[0]["corr"]]
        assert "Pageable" in gd["name"]
        dtoh_dev.append(gd["end"] - gd["start"])
        dtoh_api.append(dtoh[0]["end"] - dtoh[0]["start"])
        sync_api.append(sy[0]["end"] - sy[0]["start"])
        bound = sy[0]["end"] - gd["end"] + 500
        if min_sy_bound_ns is None or bound < min_sy_bound_ns:
            min_sy_bound_ns = bound
        gprev = gpus[gpu_idx[dtoh[0]["corr"]] - 1]
        dtoh_prev_diffs[dtoh[0]["corr"]] = (
            dtoh[0]["start"] - gprev["end"],
            dtoh[0]["end"] - gprev["end"],
            sy[0]["start"] - gd["end"],
        )

        s_ops = [o for o in ops if inside(o, s)]
        moei_op_counts[len(s_ops)] += 1
        s_ids = {o["id"] for o in s_ops}
        roots = tuple(o["name"] for o in s_ops if not any(p in s_ids for p in o["parents"]))
        root_seqs[roots] += 1
        cov_to = [o for o in s_ops if o["name"] == "aten::to" and inside(dtoh[0], o)]
        assert len(cov_to) == 1
        assert cov_to[0]["dims"][0] == [64] and cov_to[0]["types"][0] == "__int64"
        aten_to.append(cov_to[0]["end"] - cov_to[0]["start"])

        for m in child_mlps:
            for o in s_ops:
                if o["name"] == "aten::linear" and inside(o, m):
                    routed_shapes[str(o["dims"][:2])] += 1
            for a in a_in:
                if inside(a, m) and a.get("corr") in gpu_by_corr:
                    g = gpu_by_corr[a["corr"]]
                    routed_kernels[g["name"]] += 1
                    if "gemvx" in g["name"]:
                        routed_gemvx_ns.append(g["end"] - g["start"])

    assert len(root_seqs) == 1
    assert moei_op_counts == {190: 22}
    assert sum(routed_shapes.values()) == 396
    assert len(routed_gemvx_ns) == 396 and len(routed_kernels) == 3

    # Full-trace suffix minimum of host launch entries for gap lower bounds
    suffix_min_a = [0] * len(gpus)
    cur = 10 ** 30
    for i in range(len(gpus) - 1, -1, -1):
        suffix_min_a[i] = cur
        a_s = api_by_corr[gpus[i]["corr"]]["start"]
        if a_s < cur:
            cur = a_s

    ell = -10_646
    calibs = {"primary": 104_154, "scalar": 5_256}
    gap_summary = {}
    dtoh_pre_summary = {}
    for label, u in calibs.items():
        late = ret = unc = 0
        lb_ns = 0
        total_gaps = 0
        for s in moei:
            gg = sorted(
                [gpu_by_corr[a["corr"]] for a in apis if inside(a, s) and a.get("corr") in gpu_by_corr],
                key=lambda g: g["start"],
            )
            for g1, g2 in zip(gg, gg[1:]):
                total_gaps += 1
                a2 = api_by_corr[g2["corr"]]
                if a2["start"] > g1["end"] + u:
                    late += 1
                elif a2["end"] < g1["end"] + ell:
                    ret += 1
                else:
                    unc += 1
                f_i = suffix_min_a[gpu_idx[g1["corr"]]]
                lb_ns += max(0, min(g2["start"] - g1["end"], f_i - g1["end"] - u))
        assert total_gaps == 1012
        gap_summary[label] = {
            "total": total_gaps,
            "late": late,
            "returned": ret,
            "uncertain": unc,
            "sum_lb_ns": lb_ns,
            "sum_lb_ms": frac_ms(lb_ns),
        }
        d_late = sum(1 for ds, _, _ in dtoh_prev_diffs.values() if ds > u)
        d_ret = sum(1 for _, de, _ in dtoh_prev_diffs.values() if de < ell)
        d_unc = 22 - d_late - d_ret
        dtoh_pre_summary[label] = {"late": d_late, "returned": d_ret, "uncertain": d_unc}

    post_copy_sync_wait_lb = sum(
        max(0, ell - sy_minus_gde) for _, _, sy_minus_gde in dtoh_prev_diffs.values()
    )
    assert post_copy_sync_wait_lb == 0

    # Deferred-flush witness corr=68447 -> corr=68459
    g_gath = gpu_by_corr[68447]
    a_gath = api_by_corr[68447]
    g_dtoh = gpu_by_corr[68459]
    a_dtoh = api_by_corr[68459]
    flush_witness = {
        "gather_corr": 68447,
        "dtoh_corr": 68459,
        "gather_api_end_to_gpu_start_us": frac_us(g_gath["start"] - a_gath["end"]),
        "gather_gpu_us": frac_us(g_gath["end"] - g_gath["start"]),
        "gather_to_dtoh_gpu_gap_us": frac_us(g_dtoh["start"] - g_gath["end"]),
        "dtoh_api_start_minus_gather_gpu_end_us": frac_us(a_dtoh["start"] - g_gath["end"]),
        "dtoh_api_end_minus_dtoh_gpu_end_us": frac_us(a_dtoh["end"] - g_dtoh["end"]),
    }

    # Sync and memcpy accounting
    api_names = Counter(a["name"] for a in apis)
    memcpy_names = Counter(g["name"] for g in gpus if g["cat"] == "gpu_memcpy")
    assert api_names["cudaStreamSynchronize"] == 28
    assert api_names["cudaDeviceSynchronize"] == 2
    assert memcpy_names["Memcpy DtoH (Device -> Pageable)"] == 22
    assert memcpy_names["Memcpy DtoH (Device -> Pinned)"] == 2
    assert memcpy_names["Memcpy HtoD (Pageable -> Device)"] == 4
    assert memcpy_names["Memcpy DtoD (Device -> Device)"] == 260

    in_fwd_corrs = {
        a["corr"] for fw in fwds for a in apis if inside(a, fw) and a.get("corr") in gpu_by_corr
    }
    out_gpus = [g for g in gpus if g["corr"] not in in_fwd_corrs]
    lm_head_ns = [g["end"] - g["start"] for g in out_gpus if "gemvx" in g["name"]]
    assert len(out_gpus) == 12 and len(lm_head_ns) == 2

    last_htod = api_by_corr[92574]
    two_step_ns = last_htod["end"] - fwds[0]["start"]

    def summarize_us(xs: list[int]) -> dict:
        return {
            "sum_ms": frac_ms(sum(xs)),
            "mean_us": frac_us(Fraction(sum(xs), len(xs))),
            "min_us": frac_us(min(xs)),
            "median_us": frac_us(exact_median(xs)),
            "max_us": frac_us(max(xs)),
        }

    # Cross-scale ceilings (strictly labeled illustrative/hypothetical)
    calls = model_info["dims"]["singleton_moe_calls"]
    a15_s = model_info["wp0056"]["a15_mean_s"]
    a6_s = model_info["wp0056"]["a6_s"]
    routed_gpu_per_call_s = Fraction(loop_g, 22) / 1_000_000_000
    moei_gpu_per_call_s = Fraction(pre_g + loop_g + post_g, 22) / 1_000_000_000
    aten_to_per_call_s = Fraction(sum(aten_to), 22) / 1_000_000_000
    fwd_host_ns = sum(f["end"] - f["start"] for f in fwds)
    moei_host_ns = sum(s["end"] - s["start"] for s in moei)
    dash_host_ns = sum(s["end"] - s["start"] for s in dash)
    moe_host_ns = sum(s["end"] - s["start"] for s in moe)

    moei_share = Fraction(moei_host_ns, fwd_host_ns)
    dash_share = Fraction(dash_host_ns, fwd_host_ns)
    moe_share = Fraction(moe_host_ns, fwd_host_ns)
    loop_share_of_moei = Fraction(sum(loop_h), moei_host_ns)
    d_a15_s = Fraction(str(model_info["wp0056"]["d_a15_mean_s"]))
    hyp_moei_s = float(moei_share * d_a15_s)

    shared_h_sorted = sorted(m["end"] - m["start"] for m in mlp_shared)
    shared_non_outlier = shared_h_sorted[:-2]

    return {
        "total_gpu_span_ms": frac_ms(gpus[-1]["end"] - gpus[0]["start"]),
        "total_gpu_busy_ms": frac_ms(sum(g["end"] - g["start"] for g in gpus)),
        "two_step_host_ms": frac_ms(two_step_ns),
        "sync_counts": {
            "cudaStreamSynchronize": api_names["cudaStreamSynchronize"],
            "cudaDeviceSynchronize": api_names["cudaDeviceSynchronize"],
        },
        "memcpy_counts": dict(sorted(memcpy_names.items())),
        "scopes": {
            "model_forward": scope_stats(fwds),
            "dash_decode": scope_stats(dash),
            "moe": scope_stats(moe),
            "moe_gate": scope_stats(gate),
            "moe_infer": scope_stats(moei),
            "mlp_routed": scope_stats(mlp_routed),
            "mlp_shared": scope_stats(mlp_shared),
            "mlp_dense": scope_stats(mlp_dense),
        },
        "shares_of_model_forward_pct": {
            "dash_decode": round(100.0 * float(dash_share), 2),
            "moe": round(100.0 * float(moe_share), 2),
            "moe_infer": round(100.0 * float(moei_share), 2),
            "loop_within_moe_infer": round(100.0 * float(loop_share_of_moei), 2),
        },
        "shared_mlp_non_outlier_20_range_ms": [
            frac_ms(shared_non_outlier[0]),
            frac_ms(shared_non_outlier[-1]),
        ],
        "shared_mlp_top2_ms": [frac_ms(shared_h_sorted[-2]), frac_ms(shared_h_sorted[-1])],
        "moe_infer_subphases": {
            "pre_loop_host": summarize_us(pre_h),
            "loop_6_host": summarize_us(loop_h),
            "post_loop_host": summarize_us(post_h),
            "pre_loop_gpu_ms": frac_ms(pre_g),
            "loop_6_gpu_ms": frac_ms(loop_g),
            "post_loop_gpu_ms": frac_ms(post_g),
            "aten_to_host": summarize_us(aten_to),
            "dtoh_api_host": summarize_us(dtoh_api),
            "sync_api_host": summarize_us(sync_api),
            "dtoh_dev": summarize_us(dtoh_dev),
            "gpu_span_sum_ms": frac_ms(sum(gpu_spans)),
            "gpu_duty_factor": round(float(Fraction(pre_g + loop_g + post_g, sum(gpu_spans))), 4),
            "routed_gemvx": summarize_us(routed_gemvx_ns),
            "routed_shapes": dict(sorted(routed_shapes.items())),
            "distinct_root_op_sequences": len(root_seqs),
            "ops_per_call": 190,
            "total_ops_22": 190 * 22,
        },
        "gaps_inside_moe_infer": gap_summary,
        "pre_dtoh_gap_classes": dtoh_pre_summary,
        "min_moe_sync_upper_bound_ns": min_sy_bound_ns,
        "post_copy_sync_wait_lb_ns": post_copy_sync_wait_lb,
        "deferred_flush_witness": flush_witness,
        "outside_forward_lm_head_gpu_us": [frac_us(x) for x in lm_head_ns],
        "cross_scale_ceilings": {
            "routed_gpu_zero_s": round(float(routed_gpu_per_call_s * calls), 4),
            "routed_gpu_zero_pct_a15": round(100.0 * float(routed_gpu_per_call_s * calls) / a15_s, 2),
            "routed_gpu_zero_pct_a6": round(100.0 * float(routed_gpu_per_call_s * calls) / a6_s, 2),
            "moei_gpu_zero_s": round(float(moei_gpu_per_call_s * calls), 4),
            "profiled_aten_to_sum_s": round(float(aten_to_per_call_s * calls), 4),
            "profiled_aten_to_pct_a15": round(100.0 * float(aten_to_per_call_s * calls) / a15_s, 2),
            "hypothetical_prop_moei_s_on_d_a15": round(hyp_moei_s, 3),
            "hypothetical_prop_loop_s_on_d_a15": round(hyp_moei_s * float(loop_share_of_moei), 3),
        },
    }


def arithmetic_and_selection_checks() -> dict:
    # 1. Exhaustive singleton identity on E=8, K=3 (336 ordered selections)
    checked_singletons = 0
    for topk_ids in itertools.permutations(range(8), 3):
        cnts = [0] * 8
        for idx in topk_ids:
            cnts[idx] += 1
        assert all(c in (0, 1) for c in cnts) and sum(cnts) == 3
        pi = sorted(range(3), key=lambda r: topk_ids[r])
        assert all(r // 3 == 0 for r in pi)
        # Inverse scatter matches original slot order with zero collisions
        outs = [f"e{topk_ids[r]}" for r in pi]
        new_x = [None] * 3
        for r, pos in enumerate(pi):
            assert new_x[pos] is None
            new_x[pos] = outs[r]
        assert new_x == [f"e{idx}" for idx in topk_ids]
        checked_singletons += 1
    assert checked_singletons == 336

    # 2. FP32 permutation non-associativity (6 slots, unsorted vs ascending ID) + argmax flip
    ids_unsorted = [50, 2, 5, 7, 63, 11]
    vals_bf16 = [bf16(v) for v in (16777216.0, 1.0, 1.0, -16777216.0, 0.0, 0.0)]
    weights_f32 = [f32(1.0)] * 6
    # Unsorted: (((2^24 + 1) + 1) - 2^24) = 0.0 (ULP at 2^24 is 2, ties to even).
    # Ascending ID (2, 5, 7, 11, 50, 63): ((1 + 1) - 2^24) + 2^24 = 2.0.
    def sum_in_order(order: list[int]) -> float:
        acc = f32(0.0)
        for s in order:
            acc = f32(acc + f32(f32(vals_bf16[s]) * weights_f32[s]))
        return acc

    s_unsorted = sum_in_order(list(range(6)))
    asc_order = sorted(range(6), key=lambda s: ids_unsorted[s])
    s_sorted = sum_in_order(asc_order)
    assert s_unsorted == 0.0 and s_sorted == 2.0
    assert bf16(s_unsorted) != bf16(s_sorted)
    arg_unsorted = 0 if 1.0 >= s_unsorted else 1
    arg_sorted = 0 if 1.0 >= s_sorted else 1
    assert arg_unsorted != arg_sorted

    # 3. Missing FP32 cast before multiply/sum (BF16 ULP at 1.0 is 1/128)
    y_c = [bf16(1.0)] + [bf16(1.0 / 512.0)] * 5
    acc_fp32 = f32(0.0)
    for v in y_c:
        acc_fp32 = f32(acc_fp32 + f32(v))
    res_native = bf16(acc_fp32)
    acc_bf16 = bf16(0.0)
    for v in y_c:
        acc_bf16 = bf16(acc_bf16 + v)
    assert res_native == bf16(1.0 + 1.0 / 128.0) and acc_bf16 == bf16(1.0)
    assert res_native != acc_bf16

    # 4. GEMV sequential vs pairwise tiled FP32 reduction order
    vec_a = [bf16(16777216.0), bf16(1.0), bf16(1.0), bf16(-16777216.0), bf16(0.0), bf16(0.0), bf16(0.0), bf16(0.0)]
    seq_dot = f32(0.0)
    for v in vec_a:
        seq_dot = f32(seq_dot + v)
    pair_dot = f32(f32(vec_a[0] + vec_a[3]) + f32(vec_a[1] + vec_a[2]))
    assert seq_dot == 0.0 and pair_dot == 2.0

    # 5. Boundary tie-break flip (rank 6 and 7 tie in softmax scores)
    logits = [10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 5.0] + [0.0] * 57
    m_log = max(logits)
    exps = [f32(math.exp(z - m_log)) for z in logits]
    denom = f32(sum(exps))
    scores = [f32(e / denom) for e in exps]
    assert scores[5] == scores[6]
    # Lowest-index tie-break picks {0,1,2,3,4,5}; highest-index picks {0,1,2,3,4,6}
    set_low = sorted(range(64), key=lambda i: (-scores[i], i))[:6]
    set_high = sorted(range(64), key=lambda i: (-scores[i], -i))[:6]
    assert set(set_low) != set(set_high) and (5 in set_low) and (6 in set_high)

    # 6. Masked all-64 NaN contamination (0.0 * inf = nan vs where)
    unselected_out = float("inf")
    mul_masked = 0.0 * unselected_out
    where_masked = unselected_out if False else 0.0
    assert math.isnan(mul_masked) and where_masked == 0.0

    # 7. Duplicate-index scatter collision & N=2 ragged prefill
    dup_pi = [0, 0, 2]
    seen = set()
    collisions = 0
    for pos in dup_pi:
        if pos in seen:
            collisions += 1
        seen.add(pos)
    assert collisions == 1
    prefill_n2 = [[3, 7, 11, 15, 19, 23], [3, 5, 11, 13, 17, 21]]
    cnts_n2 = [0] * 64
    for row in prefill_n2:
        for idx in row:
            cnts_n2[idx] += 1
    assert max(cnts_n2) == 2 and sum(cnts_n2) == 12

    return {
        "singleton_exhaustive_checked": checked_singletons,
        "fp32_perm_unsorted_hex": f32_hex(s_unsorted),
        "fp32_perm_sorted_hex": f32_hex(s_sorted),
        "fp32_perm_unsorted_val": s_unsorted,
        "fp32_perm_sorted_val": s_sorted,
        "fp32_perm_argmax_flip": [arg_unsorted, arg_sorted],
        "bf16_cast_native_val": res_native,
        "bf16_cast_dropped_val": acc_bf16,
        "dot_seq_vs_pair": [seq_dot, pair_dot],
        "tie_score_5_eq_6": scores[5] == scores[6],
        "tie_set_low": set_low,
        "tie_set_high": set_high,
        "zero_times_inf_is_nan": math.isnan(mul_masked),
        "where_masked_is_zero": where_masked == 0.0,
        "duplicate_index_collisions": collisions,
        "prefill_n2_max_count": max(cnts_n2),
        "prefill_n2_active_experts": sum(1 for c in cnts_n2 if c > 0),
    }


def simulate_step(
    *,
    layers: int,
    k: int,
    attn_ops: int,
    h_attn_op: int,
    g_attn_op: int,
    c_h: int,
    g_gate_op: int,
    prep_ops: int,
    g_prep_op: int,
    has_sync: bool,
    h_rt: int,
    d_rt: int,
    expert_mode: str,
    n_expert_ops: int,
    g_expert_op: int,
    c_event: int,
    gather_ops: int,
    g_gather_op: int,
    join_ops: int,
    g_join_op: int,
    sh_ops: int,
    g_sh_op: int,
    h_head: int,
    g_head: int,
    d_tok_rt: int,
    launch_lat: int,
    wddm_batch_cap: int = 1,
    h_py_gap: int = 0,
) -> dict:
    """Exact integer-time (us) kernel-level host + GPU DAG schedule."""
    h = 0
    g_main = 0
    pending: list[int] = []
    flushes = 0
    sync_wait_total = 0

    def flush(now_h: int) -> None:
        nonlocal g_main, flushes
        if not pending:
            return
        flushes += 1
        release = now_h + launch_lat
        for g_dur in pending:
            g_main = max(g_main, release) + g_dur
        pending.clear()

    def submit_ops(n: int, h_each: int, g_each: int) -> None:
        nonlocal h
        for _ in range(n):
            h += h_each
            pending.append(g_each)
            if wddm_batch_cap > 0 and len(pending) >= wddm_batch_cap:
                flush(h)

    for _ in range(layers):
        submit_ops(attn_ops, h_attn_op, g_attn_op)
        submit_ops(6, c_h, g_gate_op)
        submit_ops(prep_ops, c_h, g_prep_op)
        if has_sync:
            h += h_rt
            flush(h)
            g_done = max(g_main, h + launch_lat) + d_rt
            sync_wait_total += max(0, g_done - h)
            h = max(h, g_done)
            g_main = g_done
        submit_ops(gather_ops, c_h, g_gather_op)
        if expert_mode == "multi_stream":
            # 1 fork record + (k-1) fork waits, then (k-1) join records + (k-1) waits.
            h += (1 + (k - 1)) * c_event
            flush(h)
            fork_g = g_main
            ops_per_s = n_expert_ops // k
            assert n_expert_ops % k == 0
            stream_ends = []
            for _s in range(k):
                sg = fork_g
                for _op in range(ops_per_s):
                    h += c_h
                    sg = max(sg, h + launch_lat) + g_expert_op
                stream_ends.append(sg)
            # Bandwidth contention across concurrent streams is absorbed into g_expert_op.
            g_main = max(stream_ends)
            h += 2 * (k - 1) * c_event
        else:
            submit_ops(n_expert_ops, c_h, g_expert_op)
        submit_ops(join_ops, c_h, g_join_op)
        submit_ops(sh_ops, c_h, g_sh_op)
        h += h_py_gap

    submit_ops(1, h_head, g_head)
    h += h_rt
    flush(h)
    g_done = max(g_main, h + launch_lat) + d_tok_rt
    sync_wait_total += max(0, g_done - h)
    h = max(h, g_done)
    g_main = g_done
    return {"makespan_us": h, "sync_wait_us": sync_wait_total, "flushes": flushes}


def schedule_checks() -> dict:
    def run_suite(
        *,
        attn_ops: int,
        h_attn_op: int,
        g_attn_op: int,
        c_h: int,
        h_rt: int,
        d_rt: int,
        c_event: int,
        g_exp_op_seq: int,
        g_exp_op_grp: int,
        g_exp_op_c1: int,
        g_gather_op: int,
        launch_lat: int = 0,
        wddm_batch_cap: int = 1,
        h_py_gap: int = 0,
        h_head: int = 120,
        g_head: int = 800,
    ) -> dict:
        common = dict(
            layers=11, k=6, attn_ops=attn_ops, h_attn_op=h_attn_op, g_attn_op=g_attn_op,
            c_h=c_h, g_gate_op=2, h_rt=h_rt, d_rt=d_rt, c_event=c_event,
            sh_ops=5, g_sh_op=9, h_head=h_head, g_head=g_head, d_tok_rt=d_rt,
            launch_lat=launch_lat, wddm_batch_cap=wddm_batch_cap, h_py_gap=h_py_gap,
        )
        # Arm A prep: 7 kernels + 3 DtoD = 10 ops; join: 6 ops.
        # A_prime copies 48 B topk_idx directly (0 prep ops, 4 join ops skipping cat/index_put_).
        arms = {
            "A": dict(prep_ops=10, g_prep_op=2, has_sync=True, expert_mode="seq", n_expert_ops=30, g_expert_op=g_exp_op_seq, gather_ops=0, g_gather_op=0, join_ops=6, g_join_op=2),
            "A_prime": dict(prep_ops=0, g_prep_op=0, has_sync=True, expert_mode="seq", n_expert_ops=30, g_expert_op=g_exp_op_seq, gather_ops=0, g_gather_op=0, join_ops=4, g_join_op=1),
            "B1_all64": dict(prep_ops=1, g_prep_op=4, has_sync=False, expert_mode="seq", n_expert_ops=320, g_expert_op=g_exp_op_seq, gather_ops=0, g_gather_op=0, join_ops=4, g_join_op=3),
            "B2_mat": dict(prep_ops=0, g_prep_op=0, has_sync=False, expert_mode="seq", n_expert_ops=30, g_expert_op=g_exp_op_seq, gather_ops=18, g_gather_op=g_gather_op, join_ops=4, g_join_op=1),
            "B2_zc": dict(prep_ops=0, g_prep_op=0, has_sync=False, expert_mode="seq", n_expert_ops=30, g_expert_op=g_exp_op_seq, gather_ops=0, g_gather_op=0, join_ops=4, g_join_op=1),
            "C1_ms": dict(prep_ops=0, g_prep_op=0, has_sync=True, expert_mode="multi_stream", n_expert_ops=30, g_expert_op=g_exp_op_c1, gather_ops=0, g_gather_op=0, join_ops=4, g_join_op=1),
            "C2_mat": dict(prep_ops=0, g_prep_op=0, has_sync=True, expert_mode="grp", n_expert_ops=5, g_expert_op=g_exp_op_grp, gather_ops=3, g_gather_op=6 * g_gather_op, join_ops=4, g_join_op=1),
            "C2_zc": dict(prep_ops=0, g_prep_op=0, has_sync=True, expert_mode="grp", n_expert_ops=5, g_expert_op=g_exp_op_grp, gather_ops=0, g_gather_op=0, join_ops=4, g_join_op=1),
            "D_mat": dict(prep_ops=0, g_prep_op=0, has_sync=False, expert_mode="grp", n_expert_ops=5, g_expert_op=g_exp_op_grp, gather_ops=3, g_gather_op=6 * g_gather_op, join_ops=4, g_join_op=1),
            "D_zc": dict(prep_ops=0, g_prep_op=0, has_sync=False, expert_mode="grp", n_expert_ops=5, g_expert_op=g_exp_op_grp, gather_ops=0, g_gather_op=0, join_ops=4, g_join_op=1),
        }
        return {name: simulate_step(**common, **spec)["makespan_us"] for name, spec in arms.items()}

    # H1: Host launch-bound, empty queue at every sync (h_op > g_op everywhere)
    h1 = run_suite(
        attn_ops=200, h_attn_op=10, g_attn_op=2, c_h=30, h_rt=20, d_rt=5, c_event=10,
        g_exp_op_seq=6, g_exp_op_grp=18, g_exp_op_c1=6, g_gather_op=10,
    )
    assert h1["D_zc"] < h1["C2_zc"] < h1["B2_zc"] < h1["A_prime"] < h1["A"] < h1["B1_all64"]
    assert h1["C1_ms"] > h1["A_prime"]
    assert h1["A"] - h1["A_prime"] == 11 * 12 * 30
    assert h1["A_prime"] - h1["C2_zc"] == 11 * 25 * 30
    assert h1["C2_zc"] - h1["D_zc"] == 11 * (20 + 5)
    assert h1["C1_ms"] - h1["A_prime"] == 11 * 16 * 10
    assert h1["B2_mat"] - h1["A_prime"] == 11 * (18 * 30 - (20 + 5))

    # H2: Sync-exposed GPU backlog (fast host, heavy attention GPU, refill bubble at sync)
    h2 = run_suite(
        attn_ops=10, h_attn_op=4, g_attn_op=60, c_h=6, h_rt=10, d_rt=20, c_event=4,
        g_exp_op_seq=6, g_exp_op_grp=18, g_exp_op_c1=6, g_gather_op=15, launch_lat=2,
    )
    assert h2["B2_zc"] < h2["A_prime"]
    assert h2["D_zc"] < h2["C2_zc"]

    # H3: Device bandwidth-bound (eta = 1: grouped total GPU = 5*36 = 180 = 30*6, 3x gather hurts)
    h3 = run_suite(
        attn_ops=10, h_attn_op=3, g_attn_op=40, c_h=4, h_rt=5, d_rt=10, c_event=2,
        g_exp_op_seq=6, g_exp_op_grp=36, g_exp_op_c1=36, g_gather_op=20, launch_lat=1,
    )
    assert h3["D_zc"] < h3["D_mat"] and h3["C2_zc"] < h3["C2_mat"]
    assert h3["B2_mat"] > h3["A"] and h3["B1_all64"] > h3["A"]

    # H4: Graham/WDDM batch-phase anomaly (removing a sync delays flushing heavy kernels
    # across a CPU-only gap of 200 us, making no-sync strictly slower than sync).
    # Single-layer minimal witness: 10 light pre ops (g=1 each, h=10 each), optional sync
    # (h_rt=1, d_rt=1), 20 heavy post ops (g=10 each, h=1 each), 200 us CPU-only gap,
    # batch flush threshold B_wddm = 20.
    def wddm_phase_witness(with_sync: bool) -> int:
        h = g = 0
        buf: list[int] = []

        def fl(now: int) -> None:
            nonlocal g
            for dur in buf:
                g = max(g, now) + dur
            buf.clear()

        for _ in range(10):
            h += 10
            buf.append(1)
            if len(buf) == 20:
                fl(h)
        if with_sync:
            h += 1
            fl(h)
            g += 1
            h = max(h, g)
        for _ in range(20):
            h += 1
            buf.append(10)
            if len(buf) == 20:
                fl(h)
        h += 200  # CPU-only work (guards / Python dispatch)
        fl(h)
        return max(h, g)

    wddm_sync_us = wddm_phase_witness(True)
    wddm_nosync_us = wddm_phase_witness(False)
    assert wddm_sync_us == 332 and wddm_nosync_us == 420
    assert wddm_nosync_us > wddm_sync_us

    # Clean 2x2 interaction sign counterexamples (T = max(H, G), us)
    sup = {"A": max(100, 100), "B": max(60, 100), "C": max(100, 60), "D": max(60, 60)}
    sup_int = sup["D"] - sup["B"] - sup["C"] + sup["A"]
    assert sup_int == -40
    sub = {"A": max(100, 60), "B": max(40, 60), "C": max(40, 60), "D": max(20, 60)}
    sub_int = sub["D"] - sub["B"] - sub["C"] + sub["A"]
    assert sub_int == 40

    def inter(d: dict) -> int:
        return d["D_zc"] - d["B2_zc"] - d["C2_zc"] + d["A_prime"]

    # Exact WP-0063 join-saving identity check
    for h_v in range(0, 11):
        for g_v in range(0, 11):
            for x_v in range(0, h_v + 1):
                assert max(h_v, g_v) - max(h_v - x_v, g_v) == min(x_v, max(0, h_v - g_v))

    # Williams-balanced 4x4 Latin square first-order carryover check
    sq = [
        ["A", "B", "D", "C"],
        ["B", "C", "A", "D"],
        ["C", "D", "B", "A"],
        ["D", "A", "C", "B"],
    ]
    pairs = Counter()
    for row in sq:
        assert sorted(row) == ["A", "B", "C", "D"]
        for u, v in zip(row, row[1:]):
            pairs[(u, v)] += 1
    for col in range(4):
        assert sorted(sq[r][col] for r in range(4)) == ["A", "B", "C", "D"]
    assert len(pairs) == 12 and all(v == 1 for v in pairs.values())

    return {
        "H1_host_bound_us": h1,
        "H2_sync_backlog_us": h2,
        "H3_bw_bound_us": h3,
        "H4_wddm_phase_witness_us": {
            "with_sync": wddm_sync_us,
            "without_sync": wddm_nosync_us,
            "regression_us": wddm_nosync_us - wddm_sync_us,
        },
        "interaction_clean_super_additive_us": sup_int,
        "interaction_clean_sub_additive_us": sub_int,
        "interaction_Aprime_B2zc_C2zc_Dzc_us": {
            "H1": inter(h1),
            "H2": inter(h2),
            "H3": inter(h3),
        },
        "williams_4x4_ordered_pairs": len(pairs),
        "join_identity_grid_checked": True,
    }


def main() -> None:
    root = Path(__file__).resolve().parents[4]
    _, pins = verify_pins(root)
    model = analyze_model_and_pages(root)
    trace = analyze_wp0058(root, model)
    arith = arithmetic_and_selection_checks()
    sched = schedule_checks()
    out = {
        "pins": pins,
        "model_and_pages": model,
        "wp0058_trace": trace,
        "arithmetic_and_selection": arith,
        "schedules": sched,
    }
    print(json.dumps(out, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
