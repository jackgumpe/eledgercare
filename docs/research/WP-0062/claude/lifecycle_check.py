"""Small independent WP-0062 lifecycle check over sanitized JSON evidence (stdlib only).

Usage: python -I -B lifecycle_check.py <evidence-root>   (expects <root>/normal and <root>/timeout)
Reads JSON only. It does not run recording, ETW, WPR, workers or models. This is not Neon's all-field replay.
"""
import hashlib, json, struct, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
FIELDS = ("EventsLost", "BuffersWritten", "LogBuffersLost", "RealTimeBuffersLost")


def load(p):
    b = p.read_bytes()
    return json.loads(b), hashlib.sha256(b).hexdigest()


def dec(row):
    return dict(zip(FIELDS, struct.unpack("<4I", bytes.fromhex(row["dwords_le_hex"]))))


for arm in ("normal", "timeout"):
    d = ROOT / arm
    lc, _ = load(d / "lifecycle.json")
    pre, pre_h = load(d / "pre-export.json")
    ba, ba_h = load(d / "before_anchor.json")
    aa, aa_h = load(d / "after_anchor.json")
    pres, pres_h = load(d / "presence.json")
    wk, wk_h = load(d / "worker.json")
    hz = lc["frequency"]
    print("==", arm, lc["instance"], "hz", hz)
    rec = {r["file"]: r for r in lc["snapshot_receipts"]}
    checks = {
        "before_anchor hash": rec["before_anchor.json"]["sha256"] == ba_h,
        "after_anchor hash": rec["after_anchor.json"]["sha256"] == aa_h,
        "pre-export receipt": lc["pre_manifest_receipt"]["sha256"] == pre_h == lc["pre_manifest_readback"],
        "pre-export receipts == lifecycle": pre["snapshot_receipts"] == lc["snapshot_receipts"],
        "presence receipt": lc["presence_receipt"]["sha256"] == pres_h,
        "worker hash": lc["worker_sha256"] == wk_h,
        "candidate": lc["candidate"] == pre["candidate"],
    }
    if arm == "timeout":
        to, to_h = load(d / "timeout.json")
        checks["timeout.json fields == lifecycle"] = all(to[k] == lc[k] for k in to)
    # Worker contract.
    checks["worker contract"] = (wk["warm"] == [0x1F97D299] * 8
                                 and [p["sum"] for p in wk["phases"]] == [0x97D29900, 0, 0x97D29900, 0]
                                 and [p["calls"] for p in wk["phases"]] == [256, 0, 256, 0]
                                 and wk["freq"] == hz and wk["medium"] and wk["priority_class"] == 32)
    # Strict order chain (raw QPC ticks).
    chain = [
        ("before.hi", lc["before"]["hi"]), ("start_before", lc["start_before"]),
        ("started.lo", lc["started"]["lo"]), ("started.hi", lc["started"]["hi"]),
        ("worker.first_marker", wk["markers"][0][1]), ("worker.last_marker_end", wk["markers"][-1][2]),
        ("before_anchor.lo", ba["observation"]["lo"]), ("before_anchor.hi", ba["observation"]["hi"]),
        ("before_anchor.readback", rec["before_anchor.json"]["after_close_and_readback"]),
        ("anchor", lc["anchor"]),
        ("after_anchor.lo", aa["observation"]["lo"]), ("after_anchor.hi", aa["observation"]["hi"]),
        ("after_anchor.readback", rec["after_anchor.json"]["after_close_and_readback"]),
        ("pre_manifest.readback", lc["pre_manifest_receipt"]["after_close_and_readback"]),
        ("export_before_spawn", lc["export_before_spawn"]), ("export_after_spawn", lc["export_after_spawn"]),
        ("wait_begin", lc["wait_begin"]),
    ]
    checks["order strictly increasing"] = all(a[1] < b[1] for a, b in zip(chain, chain[1:]))
    # Identity: started == both anchors.
    ids = lambda o: {n: (r["session_id"], r["guid"]) for n, r in o["rows"].items()}
    checks["identity started==anchors"] = (set(lc["started"]["rows"]) == set(lc["expected"])
                                           and ids(lc["started"]) == ids(ba["observation"]) == ids(aa["observation"]))
    for k, v in checks.items():
        print(f"  {k}: {v}")
    for n in lc["expected"]:
        print("  ", n.split("_", 3)[-1], "started", dec(lc["started"]["rows"][n]),
              "before", dec(ba["observation"]["rows"][n]), "after", dec(aa["observation"]["rows"][n]))
    # Presence timeline per recorder after after_anchor.
    spawn = lc["export_after_spawn"]
    s = sorted(pres, key=lambda x: x["lo"])
    print("  samples", len(pres), "sorted==stored", s == pres, "first.lo-spawn(ms)",
          round((s[0]["lo"] - spawn) / hz * 1e3, 3) if s else None)
    for n in lc["expected"]:
        last_present = None; first_absent = None; reappear = False; values = set()
        for x in s:
            if n in x["rows"]:
                values.add(x["rows"][n]["dwords_le_hex"])
                if first_absent is not None:
                    reappear = True
                last_present = x
                ident_ok = (x["rows"][n]["session_id"], x["rows"][n]["guid"]) == ids(lc["started"])[n]
                if not ident_ok:
                    print("   identity change in sample", x["lo"])
            elif first_absent is None:
                first_absent = x
        short = n.split("_", 3)[-1]
        if last_present:
            print(f"   {short}: last_present lo={last_present['lo']} hi={last_present['hi']} "
                  f"(+{(last_present['lo']-spawn)/hz*1e3:.3f} ms from spawn) values={sorted(values)}")
        else:
            print(f"   {short}: never present in monitor samples; values none")
        if first_absent:
            print(f"   {short}: first_absent lo={first_absent['lo']} hi={first_absent['hi']} "
                  f"(+{(first_absent['hi']-spawn)/hz*1e3:.3f} ms from spawn to end) reappear={reappear}")
            # Tail bound when the last certifying zero is the after_anchor entry, or a later zero sample.
            last_cert = aa["observation"]["lo"]
            if last_present and set(values) == {"0" * 32}:
                last_cert = max(last_cert, last_present["lo"])
            print(f"   {short}: last_certified_zero_tick={last_cert} unknown_tail_ms="
                  f"{(first_absent['hi']-last_cert)/hz*1e3:.3f}")
    # Gaps between consecutive samples.
    gaps = [(b["lo"] - a["lo"]) / hz * 1e3 for a, b in zip(s, s[1:])]
    if gaps:
        print("  sample gap ms min/max", round(min(gaps), 3), round(max(gaps), 3))
    print("  monitor_errors", lc["monitor_errors"], "link_errors", lc["link_errors"], "cleanup_errors", lc["cleanup_errors"])
    print("  foreign_wpr max over samples", max((x["foreign_wpr"] for x in pres), default=None))
    for k in ("wait_outcome", "stop_rc", "transition_triggered", "timeout_observed", "poll_before_termination",
              "exporter_exit", "cancel_rc", "error"):
        if k in lc:
            print("  ", k, lc[k])
    for t in lc["trigger_observations"]:
        print("   trigger", t, "lo-spawn ms", round((t["sample_lo"] - spawn) / hz * 1e3, 3))
    for k in ("after_exporter", "before_cleanup", "returned"):
        if lc.get(k) is not None:
            print("  ", k, "rows", sorted(lc[k]["rows"]), "lo-spawn ms", round((lc[k]["lo"] - spawn) / hz * 1e3, 3))
    for a in lc["artifacts"]:
        print("   artifact", a["relative"].split("/")[0], a["relative"].rsplit("_", 1)[-1], a["bytes"])
