"""Independent offline WP-0062 disk-journal recovery and verification decoder.

Reads only flushed JSON journal copies from an explicitly supplied evidence directory
(normal/ and timeout/). Never opens or requests ETL files, never invokes WPR or workers,
and never imports chair acquisition/reporting code.
"""

from __future__ import annotations

import argparse
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib


DWORD_MAX = (1 << 32) - 1
EXPECTED_CRC_LEN = 1 << 22  # 4 MiB of b"F"
EXPECTED_CRC_CALLS = 256
EXPECTED_QPC_HZ = 10_000_000
EXPECTED_CANDIDATE = "be3f38d7de156936687956fd7c36f544bc4359bd"
EXPECTED_RESERVATION = "9e091af8a58554e5f386d275cf5c59a757611791"
LOSS_COMPONENTS = ("EventsLost", "LogBuffersLost", "RealTimeBuffersLost")
ALL_DWORDS = ("EventsLost", "BuffersWritten", "LogBuffersLost", "RealTimeBuffersLost")


class WnodeHeader(ct.Structure):
    """Independent Windows SDK wmistr.h WNODE_HEADER layout (AMD64, 48 bytes)."""

    _fields_ = [
        ("BufferSize", wt.ULONG),
        ("ProviderId", wt.ULONG),
        ("HistoricalContext", ct.c_uint64),
        ("TimeStamp", ct.c_int64),
        ("Guid", ct.c_ubyte * 16),
        ("ClientContext", wt.ULONG),
        ("Flags", wt.ULONG),
    ]


class EventTraceProperties(ct.Structure):
    """Independent Windows SDK evntrace.h EVENT_TRACE_PROPERTIES layout (AMD64, 120 bytes)."""

    _fields_ = [
        ("Wnode", WnodeHeader),
        ("BufferSize", wt.ULONG),
        ("MinimumBuffers", wt.ULONG),
        ("MaximumBuffers", wt.ULONG),
        ("MaximumFileSize", wt.ULONG),
        ("LogFileMode", wt.ULONG),
        ("FlushTimer", wt.ULONG),
        ("EnableFlags", wt.ULONG),
        ("AgeLimit", wt.LONG),
        ("NumberOfBuffers", wt.ULONG),
        ("FreeBuffers", wt.ULONG),
        ("EventsLost", wt.ULONG),
        ("BuffersWritten", wt.ULONG),
        ("LogBuffersLost", wt.ULONG),
        ("RealTimeBuffersLost", wt.ULONG),
        ("LoggerThreadId", wt.HANDLE),
        ("LogFileNameOffset", wt.ULONG),
        ("LoggerNameOffset", wt.ULONG),
    ]


def verify_native_layout() -> dict:
    """Verify native x64 EVENT_TRACE_PROPERTIES offsets and little-endian DWORD order."""
    offsets = {
        "EventsLost": EventTraceProperties.EventsLost.offset,
        "BuffersWritten": EventTraceProperties.BuffersWritten.offset,
        "LogBuffersLost": EventTraceProperties.LogBuffersLost.offset,
        "RealTimeBuffersLost": EventTraceProperties.RealTimeBuffersLost.offset,
    }
    sizes = {
        "WnodeHeader": ct.sizeof(WnodeHeader),
        "EventTraceProperties": ct.sizeof(EventTraceProperties),
        "ULONG": ct.sizeof(wt.ULONG),
        "HANDLE": ct.sizeof(wt.HANDLE),
    }
    # Self-test: populate an independent EventTraceProperties buffer and slice bytes 88..104.
    probe = EventTraceProperties()
    probe.EventsLost = 0x11223344
    probe.BuffersWritten = 0x0000000D
    probe.LogBuffersLost = 0x55667788
    probe.RealTimeBuffersLost = DWORD_MAX
    raw_slice = bytes(ct.string_at(ct.addressof(probe) + 88, 16))
    decoded = decode_dwords(raw_slice.hex())
    self_test_ok = (
        sizes["WnodeHeader"] == 48
        and sizes["EventTraceProperties"] == 120
        and sizes["ULONG"] == 4
        and sizes["HANDLE"] == 8
        and offsets == {
            "EventsLost": 88,
            "BuffersWritten": 92,
            "LogBuffersLost": 96,
            "RealTimeBuffersLost": 100,
        }
        and decoded == {
            "EventsLost": 0x11223344,
            "BuffersWritten": 13,
            "LogBuffersLost": 0x55667788,
            "RealTimeBuffersLost": DWORD_MAX,
        }
    )
    if not self_test_ok:
        raise RuntimeError(f"Native EVENT_TRACE_PROPERTIES layout verification failed: {sizes}, {offsets}, {decoded}")
    return {
        "platform_pointer_bytes": ct.sizeof(ct.c_void_p),
        "struct_sizes_bytes": sizes,
        "counter_field_offsets_bytes": offsets,
        "dword_order": list(ALL_DWORDS),
        "dword_range": [0, DWORD_MAX],
        "byte_order": "little-endian",
        "self_test_raw_hex": raw_slice.hex(),
        "self_test_passed": True,
    }


def decode_dwords(hex_str: str) -> dict[str, int]:
    """Decode 16-byte little-endian hex string into the four consecutive ULONG fields."""
    if not isinstance(hex_str, str) or len(hex_str) != 32:
        raise ValueError(f"Expected 32-char hex string, got {hex_str!r}")
    raw = bytes.fromhex(hex_str)
    vals = struct.unpack("<4I", raw)
    out = dict(zip(ALL_DWORDS, vals))
    for k, v in out.items():
        if not (0 <= v <= DWORD_MAX):
            raise ValueError(f"{k} out of uint32 range: {v}")
    return out


def sha256_file(path: Path) -> tuple[int, str]:
    data = path.read_bytes()
    return len(data), hashlib.sha256(data).hexdigest()


def ticks_to_ms(ticks: int, hz: int) -> float:
    return round(ticks * 1000.0 / hz, 6)


def interval_stats(start_tick: int, end_tick: int, hz: int) -> dict:
    delta = end_tick - start_tick
    return {
        "start_tick": start_tick,
        "end_tick": end_tick,
        "delta_ticks": delta,
        "delta_ms": ticks_to_ms(delta, hz),
        "non_negative": delta >= 0,
    }


def classify_logger(name: str, instance: str, expected: list[str]) -> str:
    prefix = f"WPR_initiated_{instance}_"
    suffix = name[len(prefix):] if name.startswith(prefix) else name
    if name in expected:
        if suffix == "WPR System Collector":
            return "original_system"
        if suffix == "ELD060Markers":
            return "original_marker"
        return "original_other"
    if "_Rundown_" in suffix:
        return "transient_rundown"
    return "transient_other"


def short_logger_name(name: str, instance: str) -> str:
    prefix = f"WPR_initiated_{instance}_"
    return name[len(prefix):] if name.startswith(prefix) else name


def verify_worker(worker: dict, hz: int) -> dict:
    expected_crc = zlib.crc32(b"F" * EXPECTED_CRC_LEN) & DWORD_MAX
    expected_sum = (EXPECTED_CRC_CALLS * expected_crc) & DWORD_MAX
    markers = worker.get("markers", [])
    phases = worker.get("phases", [])

    marker_ok = (
        len(markers) == 4
        and [m[0] for m in markers] == [0, 1, 2, 3]
        and all(m[1] <= m[2] for m in markers)
        and all(markers[i][2] <= markers[i + 1][1] for i in range(3))
    )
    expected_phases = [
        ("compute1", EXPECTED_CRC_CALLS, expected_sum),
        ("sleep1", 0, 0),
        ("compute2", EXPECTED_CRC_CALLS, expected_sum),
        ("sleep2", 0, 0),
    ]
    actual_phases = [(p["name"], p["calls"], p["sum"]) for p in phases]
    phase_order_ok = (
        len(phases) == 4
        and all(p["start"] <= p["end"] for p in phases)
        and all(phases[i]["end"] <= phases[i + 1]["start"] for i in range(3))
        and marker_ok
        and markers[1][2] <= phases[0]["start"]
        and phases[-1]["end"] <= markers[2][1]
    )
    warm_ok = worker.get("warm") == [expected_crc] * 8
    checks = {
        "freq_matches_arm": worker.get("freq") == hz,
        "medium_integrity": worker.get("medium") is True,
        "priority_normal_32": worker.get("priority_class") == 32,
        "input_bytes_4mib": worker.get("input_bytes") == EXPECTED_CRC_LEN,
        "warm_crc_exact_8x": warm_ok,
        "phases_exact_work_and_sums": actual_phases == expected_phases,
        "markers_monotonic": marker_ok,
        "phases_inside_markers_1_to_2": phase_order_ok,
    }
    return {
        "all_passed": all(checks.values()),
        "checks": checks,
        "expected_crc32": expected_crc,
        "expected_crc32_hex": f"0x{expected_crc:08x}",
        "expected_phase_sum": expected_sum,
        "expected_phase_sum_hex": f"0x{expected_sum:08x}",
        "pid": worker.get("pid"),
        "tid": worker.get("tid"),
        "crc_rva": worker.get("crc_rva"),
        "python": worker.get("python"),
        "marker0_start_tick": markers[0][1] if marker_ok else None,
        "marker3_end_tick": markers[3][2] if marker_ok else None,
        "work_span_ticks": (markers[3][2] - markers[0][1]) if marker_ok else None,
        "work_span_ms": ticks_to_ms(markers[3][2] - markers[0][1], hz) if marker_ok else None,
    }


def analyze_arm(evidence_root: Path, arm: str) -> dict:
    arm_dir = evidence_root / arm
    if not arm_dir.is_dir():
        raise FileNotFoundError(f"Missing arm directory: {arm}")

    # Enumerate files; ensure zero ETL files exist or are opened.
    disk_files = sorted(p for p in arm_dir.iterdir() if p.is_file())
    etl_files = [p.name for p in disk_files if p.suffix.lower() == ".etl"]
    if etl_files:
        raise RuntimeError(f"Unexpected ETL files in shared evidence/{arm}: {etl_files}")

    file_digests: dict[str, dict] = {}
    parsed: dict[str, object] = {}
    for p in disk_files:
        nbytes, digest = sha256_file(p)
        file_digests[p.name] = {
            "portable_path": f"{arm}/{p.name}",
            "bytes": nbytes,
            "sha256": digest,
        }
        parsed[p.name] = json.loads(p.read_bytes().decode("utf-8"))

    pre = parsed["pre-export.json"]
    lc = parsed["lifecycle.json"]
    before_anchor_doc = parsed["before_anchor.json"]
    after_anchor_doc = parsed["after_anchor.json"]
    presence_list = parsed["presence.json"]
    worker_doc = parsed["worker.json"]
    timeout_doc = parsed.get("timeout.json")

    hz = lc["frequency"]
    instance = lc["instance"]
    expected = list(lc["expected"])

    # 1. Original SHA-256 receipt verification.
    receipt_checks = []

    def check_receipt(file_name: str, expected_sha: str, source_field: str, write_tick: int | None = None) -> None:
        actual = file_digests[file_name]["sha256"]
        receipt_checks.append(
            {
                "file": f"{arm}/{file_name}",
                "source_field": source_field,
                "expected_sha256": expected_sha,
                "actual_sha256": actual,
                "bytes": file_digests[file_name]["bytes"],
                "match": actual == expected_sha,
                "after_close_and_readback_tick": write_tick,
            }
        )

    for rec in pre["snapshot_receipts"]:
        check_receipt(rec["file"], rec["sha256"], "pre-export.snapshot_receipts", rec["after_close_and_readback"])
    for rec in lc["snapshot_receipts"]:
        check_receipt(rec["file"], rec["sha256"], "lifecycle.snapshot_receipts", rec["after_close_and_readback"])
    check_receipt("worker.json", pre["worker_sha256"], "pre-export.worker_sha256")
    check_receipt("worker.json", lc["worker_sha256"], "lifecycle.worker_sha256")
    check_receipt(
        "pre-export.json",
        lc["pre_manifest_receipt"]["sha256"],
        "lifecycle.pre_manifest_receipt",
        lc["pre_manifest_receipt"]["after_close_and_readback"],
    )
    check_receipt("pre-export.json", lc["pre_manifest_readback"], "lifecycle.pre_manifest_readback")
    check_receipt(
        "presence.json",
        lc["presence_receipt"]["sha256"],
        "lifecycle.presence_receipt",
        lc["presence_receipt"]["after_close_and_readback"],
    )

    timeout_file_audit = None
    if timeout_doc is not None:
        tf_fields = (
            "instance",
            "export_pid",
            "wait_begin",
            "wait_seconds",
            "timeout_observed",
            "wait_outcome",
            "poll_before_termination",
        )
        field_matches = {k: (timeout_doc.get(k) == lc.get(k)) for k in tf_fields}
        timeout_file_audit = {
            "portable_path": f"{arm}/timeout.json",
            "bytes": file_digests["timeout.json"]["bytes"],
            "sha256": file_digests["timeout.json"]["sha256"],
            "receipt_recorded_in_lifecycle": "timeout_receipt" in lc,
            "all_fields_match_lifecycle": all(field_matches.values()),
            "field_matches": field_matches,
        }

    # Cross-file equality: every key in pre-export.json must match lifecycle.json.
    pre_matches_lifecycle = all(lc.get(k) == v for k, v in pre.items())
    anchor_meta_ok = (
        before_anchor_doc["arm"] == arm
        and before_anchor_doc["instance"] == instance
        and before_anchor_doc["frequency"] == hz
        and after_anchor_doc["arm"] == arm
        and after_anchor_doc["instance"] == instance
        and after_anchor_doc["frequency"] == hz
    )

    # 2. Build unified observation list (main thread + monitor thread).
    observations: list[dict] = []

    def add_obs(label: str, stream: str, raw_obs: dict, durable_before_export: bool, seq_idx: int) -> None:
        lo = raw_obs["lo"]
        hi = raw_obs["hi"]
        decoded_rows = {}
        for lname, r in raw_obs["rows"].items():
            decoded_rows[lname] = {
                "session_id": r["session_id"],
                "guid": r["guid"],
                "dwords_le_hex": r["dwords_le_hex"],
                "dwords": decode_dwords(r["dwords_le_hex"]),
            }
        observations.append(
            {
                "label": label,
                "stream": stream,
                "seq_idx": seq_idx,
                "durable_before_export": durable_before_export,
                "lo": lo,
                "hi": hi,
                "width_ticks": hi - lo,
                "width_ms": ticks_to_ms(hi - lo, hz),
                "bracket_valid": lo <= hi,
                "foreign_wpr": raw_obs["foreign_wpr"],
                "rows": decoded_rows,
            }
        )

    add_obs("before", "main", pre["before"], True, 0)
    add_obs("started", "main", pre["started"], True, 1)
    add_obs("before_anchor", "main", before_anchor_doc["observation"], True, 2)
    add_obs("after_anchor", "main", after_anchor_doc["observation"], True, 3)
    for idx, sample in enumerate(presence_list):
        add_obs(f"monitor[{idx}]", "monitor", sample, False, idx)
    add_obs("after_exporter", "main", lc["after_exporter"], False, 4)
    add_obs("before_cleanup", "main", lc["before_cleanup"], False, 5)
    add_obs("returned", "main", lc["returned"], False, 6)

    # Bracket validity & stream ordering checks.
    all_brackets_valid = all(o["bracket_valid"] for o in observations)
    all_foreign_zero = all(o["foreign_wpr"] == 0 for o in observations)

    main_obs = [o for o in observations if o["stream"] == "main"]
    mon_obs = [o for o in observations if o["stream"] == "monitor"]
    main_strict_order = all(main_obs[i]["hi"] <= main_obs[i + 1]["lo"] for i in range(len(main_obs) - 1))
    mon_strict_order = all(mon_obs[i]["hi"] <= mon_obs[i + 1]["lo"] for i in range(len(mon_obs) - 1))

    # Detect any overlap across ALL pairs (especially monitor vs main).
    overlaps = []
    sorted_obs = sorted(observations, key=lambda o: (o["lo"], o["hi"], o["label"]))
    for i in range(len(sorted_obs)):
        for j in range(i + 1, len(sorted_obs)):
            a_o, b_o = sorted_obs[i], sorted_obs[j]
            if b_o["lo"] > a_o["hi"]:
                break
            overlaps.append(
                {
                    "first": a_o["label"],
                    "first_bracket": [a_o["lo"], a_o["hi"]],
                    "second": b_o["label"],
                    "second_bracket": [b_o["lo"], b_o["hi"]],
                    "overlap_ticks": min(a_o["hi"], b_o["hi"]) - max(a_o["lo"], b_o["lo"]),
                }
            )

    # Check pre-export write ordering and known-through vs write times.
    ba_write = pre["snapshot_receipts"][0]["after_close_and_readback"]
    aa_write = pre["snapshot_receipts"][1]["after_close_and_readback"]
    pm_write = lc["pre_manifest_receipt"]["after_close_and_readback"]
    pr_write = lc["presence_receipt"]["after_close_and_readback"]

    obs_by_label = {o["label"]: o for o in observations}
    worker_eval = verify_worker(worker_doc, hz)

    milestones_ordered_checks = {
        "before_hi_le_start_before": obs_by_label["before"]["hi"] <= lc["start_before"],
        "start_before_le_started_lo": lc["start_before"] <= obs_by_label["started"]["lo"],
        "started_hi_le_worker_marker0": obs_by_label["started"]["hi"] <= worker_eval["marker0_start_tick"],
        "worker_marker3_le_before_anchor_lo": worker_eval["marker3_end_tick"] <= obs_by_label["before_anchor"]["lo"],
        "before_anchor_hi_le_before_anchor_write": obs_by_label["before_anchor"]["hi"] <= ba_write,
        "before_anchor_write_le_anchor": ba_write <= lc["anchor"],
        "anchor_le_after_anchor_lo": lc["anchor"] <= obs_by_label["after_anchor"]["lo"],
        "after_anchor_hi_le_after_anchor_write": obs_by_label["after_anchor"]["hi"] <= aa_write,
        "after_anchor_write_le_pre_manifest_write": aa_write <= pm_write,
        "pre_manifest_write_le_export_before_spawn": pm_write <= lc["export_before_spawn"],
        "export_before_spawn_le_export_after_spawn": lc["export_before_spawn"] <= lc["export_after_spawn"],
        "export_after_spawn_le_wait_begin": lc["export_after_spawn"] <= lc["wait_begin"],
        "after_exporter_hi_le_before_cleanup_lo": obs_by_label["after_exporter"]["hi"] <= obs_by_label["before_cleanup"]["lo"],
        "before_cleanup_hi_le_returned_lo": obs_by_label["before_cleanup"]["hi"] <= obs_by_label["returned"]["lo"],
        "returned_hi_le_presence_write": obs_by_label["returned"]["hi"] <= pr_write,
    }

    # Check monitor[0] placement relative to pre_manifest_write and export_before_spawn.
    mon0 = mon_obs[0] if mon_obs else None
    mon0_relation = None
    if mon0 is not None:
        mon0_relation = {
            "label": mon0["label"],
            "lo": mon0["lo"],
            "hi": mon0["hi"],
            "after_pre_manifest_write": mon0["lo"] >= pm_write,
            "returned_before_export_spawn": mon0["hi"] <= lc["export_before_spawn"],
            "ticks_before_export_spawn_from_hi": lc["export_before_spawn"] - mon0["hi"],
            "ms_before_export_spawn_from_hi": ticks_to_ms(lc["export_before_spawn"] - mon0["hi"], hz),
            "persisted_only_at_presence_write_tick": pr_write,
        }

    known_through_vs_write = {
        "before_anchor_entry_to_before_anchor_write": interval_stats(obs_by_label["before_anchor"]["lo"], ba_write, hz),
        "after_anchor_entry_to_after_anchor_write": interval_stats(obs_by_label["after_anchor"]["lo"], aa_write, hz),
        "after_anchor_entry_to_pre_manifest_write": interval_stats(obs_by_label["after_anchor"]["lo"], pm_write, hz),
        "pre_manifest_write_to_export_before_spawn": interval_stats(pm_write, lc["export_before_spawn"], hz),
        "after_anchor_entry_to_export_before_spawn": interval_stats(obs_by_label["after_anchor"]["lo"], lc["export_before_spawn"], hz),
        "after_anchor_entry_to_export_after_spawn": interval_stats(obs_by_label["after_anchor"]["lo"], lc["export_after_spawn"], hz),
        "monitor0_relation": mon0_relation,
    }

    # 3. Discover every visible logger and compute per-logger, per-component temporal & numeric bounds.
    all_logger_names = sorted(set(expected) | {lname for o in sorted_obs for lname in o["rows"]})
    loggers_report = {}

    for lname in all_logger_names:
        role = classify_logger(lname, instance, expected)
        short = short_logger_name(lname, instance)

        present_obs = [o for o in sorted_obs if lname in o["rows"]]
        present_pre_durable = [o for o in present_obs if o["durable_before_export"]]
        presence_bits = [1 if lname in o["rows"] else 0 for o in sorted_obs]

        # Verify contiguous single-run presence pattern (0* 1+ 0*): no reappearance after absence.
        transitions = []
        for idx in range(1, len(sorted_obs)):
            if presence_bits[idx] != presence_bits[idx - 1]:
                transitions.append(
                    {
                        "from": presence_bits[idx - 1],
                        "to": presence_bits[idx],
                        "prev_label": sorted_obs[idx - 1]["label"],
                        "prev_lo": sorted_obs[idx - 1]["lo"],
                        "prev_hi": sorted_obs[idx - 1]["hi"],
                        "curr_label": sorted_obs[idx]["label"],
                        "curr_lo": sorted_obs[idx]["lo"],
                        "curr_hi": sorted_obs[idx]["hi"],
                    }
                )
        reappeared_after_absence = sum(1 for t in transitions if t["from"] == 0 and t["to"] == 1) > 1

        identities = sorted({(o["rows"][lname]["session_id"], o["rows"][lname]["guid"]) for o in present_obs})
        identity_constant = len(identities) == 1

        # Key anchor observations for this logger.
        first_present = present_obs[0]
        last_present = present_obs[-1]
        final_pre_durable = present_pre_durable[-1] if present_pre_durable else None

        # Last absent BEFORE first presence, and first absent AFTER last presence.
        first_present_pos = next(i for i, o in enumerate(sorted_obs) if o["label"] == first_present["label"])
        last_present_pos = next(i for i, o in enumerate(sorted_obs) if o["label"] == last_present["label"])

        last_absent_before = None
        for i in range(first_present_pos - 1, -1, -1):
            if lname not in sorted_obs[i]["rows"]:
                last_absent_before = sorted_obs[i]
                break

        first_absent_after = None
        for i in range(last_present_pos + 1, len(sorted_obs)):
            if lname not in sorted_obs[i]["rows"]:
                first_absent_after = sorted_obs[i]
                break

        # Per-component monotonic analysis across all present observations.
        comp_analysis = {}
        for comp in ALL_DWORDS:
            series = [(o["label"], o["lo"], o["hi"], o["rows"][lname]["dwords"][comp]) for o in present_obs]
            vals = [x[3] for x in series]
            unique_vals = sorted(set(vals))
            increases = []
            decreases = []
            for idx in range(len(series) - 1):
                l1, lo1, hi1, v1 = series[idx]
                l2, lo2, hi2, v2 = series[idx + 1]
                if hi1 <= lo2:
                    if v2 > v1:
                        increases.append({"from": l1, "to": l2, "delta": v2 - v1})
                    elif v2 < v1:
                        decreases.append({"from": l1, "to": l2, "delta": v2 - v1})

            all_zero = unique_vals == [0]
            all_equal_nonzero = len(unique_vals) == 1 and unique_vals[0] > 0

            # Final pre-export durable query ENTRY and last post-start confirmed query ENTRY.
            pre_entry_tick = final_pre_durable["lo"] if final_pre_durable else None
            pre_value = final_pre_durable["rows"][lname]["dwords"][comp] if final_pre_durable else None
            last_entry_tick = last_present["lo"]
            last_value = last_present["rows"][lname]["dwords"][comp]

            if not identity_constant or reappeared_after_absence or decreases:
                rule_status = "ANOMALY_OR_SESSION_BREAK"
                guaranteed_plateau = None
            elif all_zero:
                rule_status = "ZERO_THROUGH_LAST_CONFIRMED_ENTRY_CONDITIONAL"
                # Zero pins from session start through last confirmed query ENTRY (conditional on no wrap/ABA).
                guaranteed_plateau = {
                    "kind": "zero_from_session_start_through_query_entry",
                    "value": 0,
                    "confirmed_active_from_tick": first_present["hi"],
                    "known_through_pre_export_entry_tick": pre_entry_tick,
                    "known_through_last_confirmed_entry_tick": last_entry_tick,
                    "known_through_last_confirmed_label": last_present["label"],
                    "pre_export_to_last_confirmed_extension": (
                        interval_stats(pre_entry_tick, last_entry_tick, hz) if pre_entry_tick is not None else None
                    ),
                    "covers_full_crc_work_window": (
                        role.startswith("original_")
                        and first_present["hi"] <= worker_eval["marker0_start_tick"]
                        and worker_eval["marker3_end_tick"] <= pre_entry_tick
                        if pre_entry_tick is not None
                        else False
                    ),
                }
            elif all_equal_nonzero:
                rule_status = "NONZERO_EQUALITY_INNER_PLATEAU_CONDITIONAL"
                # Under non-zero equality, inner plateau is [first_present.hi, last_present.lo] if hi <= lo.
                inner_non_empty = first_present["hi"] <= last_present["lo"]
                guaranteed_plateau = {
                    "kind": "nonzero_equality_inner_bracket",
                    "value": unique_vals[0],
                    "inner_start_tick": first_present["hi"] if inner_non_empty else None,
                    "inner_end_tick": last_present["lo"] if inner_non_empty else None,
                    "inner_duration": interval_stats(first_present["hi"], last_present["lo"], hz) if inner_non_empty else None,
                    "pre_inner_bound": f"[0, {unique_vals[0]}]",
                    "post_inner_bound": f"[{unique_vals[0]}, {DWORD_MAX}] (DWORD) / [{unique_vals[0]}, inf) (unwrapped)",
                }
            else:
                rule_status = "INCREASE_OBSERVED"
                guaranteed_plateau = None

            comp_analysis[comp] = {
                "is_loss_component": comp in LOSS_COMPONENTS,
                "unit": "events" if comp == "EventsLost" else "buffers",
                "pre_export_final_value": pre_value,
                "last_confirmed_value": last_value,
                "unique_values_observed": unique_vals,
                "increases": increases,
                "decreases": decreases,
                "rule_status": rule_status,
                "guaranteed_knowledge": guaranteed_plateau,
                "terminal_dword_numeric_bound": [last_value, DWORD_MAX],
                "terminal_unwrapped_numeric_bound": [last_value, "unbounded"],
                "timing_sharpens_numeric_bound": False,
            }

        # Appearance / disappearance temporal bounds.
        disappearance_bound = None
        if first_absent_after is not None:
            disappearance_bound = {
                "last_confirmed_label": last_present["label"],
                "last_confirmed_entry_tick": last_present["lo"],
                "last_confirmed_return_tick": last_present["hi"],
                "first_absent_label": first_absent_after["label"],
                "first_absent_entry_tick": first_absent_after["lo"],
                "first_absent_return_tick": first_absent_after["hi"],
                "stop_window_ticks": [last_present["lo"], first_absent_after["hi"]],
                "max_unobserved_tail": interval_stats(last_present["lo"], first_absent_after["hi"], hz),
                "pre_export_only_to_disappearance": (
                    interval_stats(final_pre_durable["lo"], first_absent_after["hi"], hz)
                    if final_pre_durable is not None
                    else None
                ),
            }

        appearance_bound = {
            "last_absent_before_label": last_absent_before["label"] if last_absent_before else None,
            "last_absent_before_entry_tick": last_absent_before["lo"] if last_absent_before else None,
            "last_absent_before_return_tick": last_absent_before["hi"] if last_absent_before else None,
            "first_present_label": first_present["label"],
            "first_present_entry_tick": first_present["lo"],
            "first_present_return_tick": first_present["hi"],
        }

        # Named lifecycle snapshot states for this logger.
        named_states = {}
        for snap_name in ("before", "started", "before_anchor", "after_anchor", "after_exporter", "before_cleanup", "returned"):
            snap = obs_by_label[snap_name]
            if lname in snap["rows"]:
                row = snap["rows"][lname]
                named_states[snap_name] = {
                    "present": True,
                    "lo": snap["lo"],
                    "hi": snap["hi"],
                    "session_id": row["session_id"],
                    "guid": row["guid"],
                    "dwords_le_hex": row["dwords_le_hex"],
                    "dwords": row["dwords"],
                }
            else:
                named_states[snap_name] = {
                    "present": False,
                    "lo": snap["lo"],
                    "hi": snap["hi"],
                }

        loggers_report[short] = {
            "full_name": lname,
            "role": role,
            "present_observation_count": len(present_obs),
            "identities_observed": [{"session_id": sid, "guid": g} for sid, g in identities],
            "identity_constant": identity_constant,
            "reappeared_after_absence": reappeared_after_absence,
            "transitions": transitions,
            "appearance_bound": appearance_bound,
            "disappearance_bound": disappearance_bound,
            "named_lifecycle_states": named_states,
            "components": comp_analysis,
        }

    # 4. Post-spawn observations, trigger, exporter outcome, and artifact metadata (no ETL reads).
    triggers = lc.get("trigger_observations", [])
    trigger_details = []
    for trig in triggers:
        matched_mon = next(
            (o["label"] for o in mon_obs if o["lo"] == trig["sample_lo"] and o["hi"] == trig["sample_hi"]),
            None,
        )
        trigger_details.append(
            {
                **trig,
                "matched_monitor_label": matched_mon,
                "from_export_after_spawn_to_sample_lo": interval_stats(lc["export_after_spawn"], trig["sample_lo"], hz),
                "from_export_after_spawn_to_observed": interval_stats(lc["export_after_spawn"], trig["observed"], hz),
            }
        )

    artifacts = lc.get("artifacts", [])
    artifact_summary = {
        "count": len(artifacts),
        "capture_etl": next((a for a in artifacts if a["relative"] == "capture.etl"), None),
        "retained_count": sum(1 for a in artifacts if a["relative"].startswith("retained/")),
        "wpr_temp_remaining_count": sum(1 for a in artifacts if a["relative"].startswith("wpr-temp/")),
        "retained_names": [a["relative"] for a in artifacts if a["relative"].startswith("retained/")],
        "wpr_temp_names": [a["relative"] for a in artifacts if a["relative"].startswith("wpr-temp/")],
        "unseen_artifact_collectors": [],
    }
    # Check whether any retained/temp component ETL corresponds to a collector never seen in QueryAllTracesW.
    visible_full_names = set(all_logger_names)
    for a in artifacts:
        rel = a["relative"]
        if rel.startswith("retained/") and rel.endswith(".etl"):
            stem = rel[len("retained/"):-len(".etl")]
            if stem not in visible_full_names:
                artifact_summary["unseen_artifact_collectors"].append(
                    {"collector_name": stem, "artifact_relative": rel, "bytes": a["bytes"], "sha256": a["sha256"]}
                )

    # Exporter phase & mode verification.
    if arm == "normal":
        mode_verified = (
            lc.get("wait_outcome") == "completed"
            and lc.get("stop_rc") == 0
            and "timeout_observed" not in lc
            and "cancel_rc" not in lc
        )
        post_spawn_phase = {
            "mode": "normal_export",
            "mode_verified": mode_verified,
            "export_before_spawn": lc["export_before_spawn"],
            "export_after_spawn": lc["export_after_spawn"],
            "wait_begin": lc["wait_begin"],
            "wait_seconds": lc["wait_seconds"],
            "wait_outcome": lc["wait_outcome"],
            "stop_rc": lc["stop_rc"],
            "export_after_spawn_to_after_exporter_lo": interval_stats(lc["export_after_spawn"], obs_by_label["after_exporter"]["lo"], hz),
            "trigger_observed_to_last_original_present_lo": (
                interval_stats(triggers[0]["observed"], loggers_report["WPR System Collector"]["disappearance_bound"]["last_confirmed_entry_tick"], hz)
                if triggers
                else None
            ),
            "remaining_collectors_after_exporter": sorted(obs_by_label["after_exporter"]["rows"].keys()),
            "remaining_collectors_before_cleanup": sorted(obs_by_label["before_cleanup"]["rows"].keys()),
            "remaining_collectors_returned": sorted(obs_by_label["returned"]["rows"].keys()),
        }
    else:
        mode_verified = (
            lc.get("transition_triggered") is True
            and lc.get("wait_outcome") == "TimeoutExpired"
            and lc.get("poll_before_termination") is None
            and lc.get("exporter_exit") == 1
            and lc.get("cancel_rc") == 0
            and timeout_doc is not None
            and timeout_file_audit["all_fields_match_lifecycle"]
        )
        post_spawn_phase = {
            "mode": "caller_timeout_interrupted_export",
            "mode_verified": mode_verified,
            "export_before_spawn": lc["export_before_spawn"],
            "export_after_spawn": lc["export_after_spawn"],
            "transition_triggered": lc.get("transition_triggered"),
            "wait_begin": lc["wait_begin"],
            "wait_seconds": lc["wait_seconds"],
            "timeout_observed": lc.get("timeout_observed"),
            "wait_begin_to_timeout_observed": interval_stats(lc["wait_begin"], lc["timeout_observed"], hz),
            "wait_outcome": lc["wait_outcome"],
            "poll_before_termination": lc.get("poll_before_termination"),
            "exporter_exit": lc.get("exporter_exit"),
            "timeout_observed_to_after_exporter_lo": interval_stats(lc["timeout_observed"], obs_by_label["after_exporter"]["lo"], hz),
            "before_cleanup_lo_to_returned_hi": interval_stats(obs_by_label["before_cleanup"]["lo"], obs_by_label["returned"]["hi"], hz),
            "cancel_rc": lc.get("cancel_rc"),
            "remaining_collectors_after_exporter": sorted(short_logger_name(k, instance) for k in obs_by_label["after_exporter"]["rows"]),
            "remaining_collectors_before_cleanup": sorted(short_logger_name(k, instance) for k in obs_by_label["before_cleanup"]["rows"]),
            "remaining_collectors_returned": sorted(short_logger_name(k, instance) for k in obs_by_label["returned"]["rows"]),
        }

    # 5. Apply sealed decision rules from criteria.md.
    all_receipts_match = all(r["match"] for r in receipt_checks)
    orig_loggers = [loggers_report[short_logger_name(e, instance)] for e in expected]
    pre_export_all_6_recovered = all(
        lg["named_lifecycle_states"]["before_anchor"]["present"]
        and lg["named_lifecycle_states"]["after_anchor"]["present"]
        and lg["identity_constant"]
        and not lg["reappeared_after_absence"]
        and all(lg["components"][c]["pre_export_final_value"] is not None for c in LOSS_COMPONENTS)
        and all(not lg["components"][c]["decreases"] for c in ALL_DWORDS)
        for lg in orig_loggers
    )
    no_errors = (
        lc.get("start_rc") == 0
        and lc.get("worker_rc") == 0
        and lc.get("cleanup_errors") == []
        and lc.get("monitor_errors") == []
        and lc.get("link_errors") == []
        and "error" not in lc
    )
    cleanup_pass = (
        len(obs_by_label["returned"]["rows"]) == 0
        and obs_by_label["returned"]["foreign_wpr"] == 0
        and obs_by_label["returned"]["bracket_valid"]
        and lc.get("cleanup_errors") == []
    )
    if (
        all_receipts_match
        and pre_matches_lifecycle
        and anchor_meta_ok
        and all_brackets_valid
        and all_foreign_zero
        and main_strict_order
        and mon_strict_order
        and len(overlaps) == 0
        and all(milestones_ordered_checks.values())
        and worker_eval["all_passed"]
        and pre_export_all_6_recovered
        and no_errors
        and mode_verified
        and cleanup_pass
    ):
        durability_verdict = "DURABLE_PASS"
    elif all_receipts_match and pre_export_all_6_recovered and all_brackets_valid:
        durability_verdict = "DURABLE_PARTIAL"
    else:
        durability_verdict = "DURABLE_FAIL"

    return {
        "arm": arm,
        "instance": instance,
        "frequency_hz": hz,
        "tick_ns": 1_000_000_000 // hz,
        "reservation_recorded": lc.get("reservation"),
        "candidate_recorded": lc.get("candidate"),
        "pins_match_expected": (
            lc.get("reservation") == EXPECTED_RESERVATION and lc.get("candidate") == EXPECTED_CANDIDATE
        ),
        "file_digests": file_digests,
        "receipt_checks": receipt_checks,
        "all_recorded_receipts_match": all_receipts_match,
        "timeout_file_audit": timeout_file_audit,
        "pre_export_matches_lifecycle": pre_matches_lifecycle,
        "anchor_metadata_consistent": anchor_meta_ok,
        "worker_verification": worker_eval,
        "observation_summary": {
            "total_observations": len(observations),
            "main_observations": len(main_obs),
            "monitor_observations": len(mon_obs),
            "all_brackets_valid": all_brackets_valid,
            "all_foreign_wpr_zero": all_foreign_zero,
            "main_stream_strictly_ordered": main_strict_order,
            "monitor_stream_strictly_ordered": mon_strict_order,
            "cross_stream_overlaps": overlaps,
        },
        "milestones_ordered_checks": milestones_ordered_checks,
        "known_through_vs_write": known_through_vs_write,
        "trigger_observations": trigger_details,
        "post_spawn_phase": post_spawn_phase,
        "artifacts_metadata": artifact_summary,
        "loggers": loggers_report,
        "verdict": {
            "durability": durability_verdict,
            "cleanup": "CLEANUP_PASS" if cleanup_pass else "CLEANUP_FAIL",
            "mode_verified": mode_verified,
            "no_runtime_errors": no_errors,
            "pre_export_all_6_loss_components_recovered": pre_export_all_6_recovered,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent WP-0062 offline recovery decoder.")
    parser.add_argument("--evidence-dir", required=True, type=Path, help="Directory containing normal/ and timeout/ journal copies.")
    parser.add_argument("--output", required=True, type=Path, help="Output JSON path for machine recovery record.")
    args = parser.parse_args()

    layout = verify_native_layout()
    arms = {arm: analyze_arm(args.evidence_dir, arm) for arm in ("normal", "timeout")}

    distinct_instances = arms["normal"]["instance"] != arms["timeout"]["instance"]
    # Check cross-arm LoggerId reuse vs GUID distinction.
    cross_arm_identity = {
        "distinct_instances": distinct_instances,
        "system_session_id_reused_across_arms": (
            arms["normal"]["loggers"]["WPR System Collector"]["identities_observed"][0]["session_id"]
            == arms["timeout"]["loggers"]["WPR System Collector"]["identities_observed"][0]["session_id"]
        ),
        "system_guid_distinct_across_arms": (
            arms["normal"]["loggers"]["WPR System Collector"]["identities_observed"][0]["guid"]
            != arms["timeout"]["loggers"]["WPR System Collector"]["identities_observed"][0]["guid"]
        ),
        "marker_session_id_reused_across_arms": (
            arms["normal"]["loggers"]["ELD060Markers"]["identities_observed"][0]["session_id"]
            == arms["timeout"]["loggers"]["ELD060Markers"]["identities_observed"][0]["session_id"]
        ),
        "marker_guid_distinct_across_arms": (
            arms["normal"]["loggers"]["ELD060Markers"]["identities_observed"][0]["guid"]
            != arms["timeout"]["loggers"]["ELD060Markers"]["identities_observed"][0]["guid"]
        ),
        "serialized_arm_order_normal_before_timeout": (
            arms["normal"]["loggers"]["WPR System Collector"]["named_lifecycle_states"]["returned"]["hi"]
            <= arms["timeout"]["loggers"]["WPR System Collector"]["named_lifecycle_states"]["before"]["lo"]
        ),
    }

    overall_durability = (
        "DURABLE_PASS"
        if distinct_instances
        and all(a["verdict"]["durability"] == "DURABLE_PASS" for a in arms.values())
        else (
            "DURABLE_PARTIAL"
            if all(a["verdict"]["durability"] in ("DURABLE_PASS", "DURABLE_PARTIAL") for a in arms.values())
            else "DURABLE_FAIL"
        )
    )
    overall_cleanup = (
        "CLEANUP_PASS" if all(a["verdict"]["cleanup"] == "CLEANUP_PASS" for a in arms.values()) else "CLEANUP_FAIL"
    )

    result = {
        "schema": "wp0062-independent-recovery-v1",
        "reviewer": "eld-math-reviewer",
        "model": "Gemini 4 Neon (requested xhigh)",
        "session_id": "0c581e00-fe3a-4924-8603-fd9d3abb70c2",
        "pins": {
            "reservation_parent": "6f28b71ac071a51737c973cffefe7d2fe1f83ef8",
            "reservation_commit": EXPECTED_RESERVATION,
            "worktree_head_base": "7e3439f878718d8c4043d23adac88da93ea9162c",
            "sealed_criteria_commit": "7e3439f878718d8c4043d23adac88da93ea9162c",
            "sealed_criteria_sha256": "8a5e2b5efcdf4e927a1a3c341edbec19fe5da0d9b95b0c59312a295fc9e55b25",
            "candidate": EXPECTED_CANDIDATE,
            "release": "8c97f5a0c0efc6f9e947745cf034224c99a77906",
        },
        "native_layout": layout,
        "cross_arm_checks": cross_arm_identity,
        "overall_verdict": {
            "durability": overall_durability,
            "cleanup": overall_cleanup,
            "timing_sharpens_numeric_bound": False,
            "dword_field_range": [0, DWORD_MAX],
            "unwrapped_terminal_count_bound": "lower-bounded by last confirmed value; unbounded above",
        },
        "arms": arms,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"WP-0062 recovery complete: durability={overall_durability}, cleanup={overall_cleanup}, "
        f"normal_overlaps={len(arms['normal']['observation_summary']['cross_stream_overlaps'])}, "
        f"timeout_overlaps={len(arms['timeout']['observation_summary']['cross_stream_overlaps'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
