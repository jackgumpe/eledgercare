"""Independent aggregate-only audit of retained WP-0060 ETL copies (eld-owner-probe, WP-0061).

Author: eld-owner-probe (Claude Opus 5.5). Non-author check of the chair's BaseSamples.cs /
extract.ps1 / project.py path. Uses only the Windows saved-file consumer API
(advapi32 OpenTraceW / ProcessTrace / CloseTrace, PROCESS_TRACE_MODE_EVENT_RECORD |
PROCESS_TRACE_MODE_RAW_TIMESTAMP). No TraceEvent, no ETLX, no real-time session, no
controller API. Shares no code with the chair or with gemini/native_etw_reader.py.

For each manifest unit it copies the private ETL to an owned scratch file, verifies the
SHA-256 against trace-manifest.json, decodes it, deletes the scratch copy and re-hashes
the original. stdout / --out receive only aggregates, equality classes and image-relative
offsets. Absolute pointers, image bases, boot times and system-wide rows never leave memory.

  python -I -B etl_audit.py --repo REPO --copies DIR --scratch DIR --out FILE [--only ID ...]
"""
import argparse
import ctypes
import gzip
import hashlib
import json
import shutil
import struct
import sys
import time
import uuid
from collections import Counter, defaultdict
from ctypes import wintypes
from pathlib import Path

assert ctypes.sizeof(ctypes.c_void_p) == 8, "x64 Python required"


def g(s):
    return uuid.UUID(s).bytes_le


PERFINFO = g("ce1dbfb4-137e-4da6-87b0-3f59aa102cbc")
STACKWALK = g("def2fe46-7bd6-4b80-bd94-f57fe20d0ce3")
IMAGE = g("2cb15d1d-5fc1-11d2-abe1-00a0c911f518")
PROCESS = g("3d6fa8d0-fe05-11d0-9dda-00c04fd7ba7c")
THREAD = g("3d6fa8d1-fe05-11d0-9dda-00c04fd7ba7c")
KTC = g("b3e675d7-2554-4f18-830b-2762732560de")  # KernelTraceControl ImageID / DbgID_RSDS
MARKER = g("7948046e-65ce-4a62-874e-af891e412c3b")
WANT = {PERFINFO, STACKWALK, IMAGE, PROCESS, THREAD, KTC, MARKER}
USER_MAX = 0x00007FFFFFFFFFFF
KERNEL_MIN = 0xFFFF800000000000


class SYSTEMTIME(ctypes.Structure):
    _fields_ = [(n, wintypes.WORD) for n in ("y", "mo", "dow", "d", "h", "mi", "s", "ms")]


class TZI(ctypes.Structure):
    _fields_ = [("Bias", ctypes.c_long), ("StandardName", ctypes.c_wchar * 32), ("StandardDate", SYSTEMTIME),
                ("StandardBias", ctypes.c_long), ("DaylightName", ctypes.c_wchar * 32),
                ("DaylightDate", SYSTEMTIME), ("DaylightBias", ctypes.c_long)]


class TRACE_LOGFILE_HEADER(ctypes.Structure):
    _fields_ = [("BufferSize", ctypes.c_ulong), ("Version", ctypes.c_ulong), ("ProviderVersion", ctypes.c_ulong),
                ("NumberOfProcessors", ctypes.c_ulong), ("EndTime", ctypes.c_longlong),
                ("TimerResolution", ctypes.c_ulong), ("MaximumFileSize", ctypes.c_ulong),
                ("LogFileMode", ctypes.c_ulong), ("BuffersWritten", ctypes.c_ulong),
                ("StartBuffers", ctypes.c_ulong), ("PointerSize", ctypes.c_ulong), ("EventsLost", ctypes.c_ulong),
                ("CpuSpeedInMHz", ctypes.c_ulong), ("LoggerName", ctypes.c_void_p), ("LogFileName", ctypes.c_void_p),
                ("TimeZone", TZI), ("BootTime", ctypes.c_longlong), ("PerfFreq", ctypes.c_longlong),
                ("StartTime", ctypes.c_longlong), ("ReservedFlags", ctypes.c_ulong), ("BuffersLost", ctypes.c_ulong)]


class EVENT_TRACE(ctypes.Structure):
    _fields_ = [("Header", ctypes.c_ubyte * 48), ("InstanceId", ctypes.c_ulong), ("ParentInstanceId", ctypes.c_ulong),
                ("ParentGuid", ctypes.c_ubyte * 16), ("MofData", ctypes.c_void_p), ("MofLength", ctypes.c_ulong),
                ("ClientContext", ctypes.c_ulong)]


CALLBACK = ctypes.WINFUNCTYPE(None, ctypes.c_void_p)


class EVENT_TRACE_LOGFILEW(ctypes.Structure):
    _fields_ = [("LogFileName", ctypes.c_wchar_p), ("LoggerName", ctypes.c_wchar_p), ("CurrentTime", ctypes.c_longlong),
                ("BuffersRead", ctypes.c_ulong), ("ProcessTraceMode", ctypes.c_ulong), ("CurrentEvent", EVENT_TRACE),
                ("LogfileHeader", TRACE_LOGFILE_HEADER), ("BufferCallback", ctypes.c_void_p),
                ("BufferSize", ctypes.c_ulong), ("Filled", ctypes.c_ulong), ("EventsLost", ctypes.c_ulong),
                ("EventRecordCallback", CALLBACK), ("IsKernelTrace", ctypes.c_ulong), ("Context", ctypes.c_void_p)]


assert ctypes.sizeof(TRACE_LOGFILE_HEADER) == 280 and ctypes.sizeof(EVENT_TRACE_LOGFILEW) == 448
advapi = ctypes.WinDLL("advapi32")
advapi.OpenTraceW.restype = ctypes.c_uint64
advapi.OpenTraceW.argtypes = [ctypes.POINTER(EVENT_TRACE_LOGFILEW)]
advapi.ProcessTrace.restype = ctypes.c_ulong
advapi.ProcessTrace.argtypes = [ctypes.POINTER(ctypes.c_uint64), ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
advapi.CloseTrace.restype = ctypes.c_ulong
advapi.CloseTrace.argtypes = [ctypes.c_uint64]
string_at = ctypes.string_at
unpack_from = struct.unpack_from


def decode(path, pid, tid):
    """Single pass. Returns private in-memory structures (absolute values never serialized)."""
    st = dict(n=0, errors=0, first_error=None)
    samples, stacks, stack_ops = [], defaultdict(list), Counter()
    images, kimages, rsds, life, marks = [], [], [], [], []
    other = Counter()

    def cb(p):
        n = st["n"]
        st["n"] = n + 1
        try:
            h = string_at(p, 112)
            prov = h[24:40]
            if prov not in WANT:
                return
            flags, = unpack_from("<H", h, 4)
            htid, hpid, ts = unpack_from("<IIq", h, 8)
            ver, op = h[42], h[45]
            ptr = 4 if flags & 0x20 else 8
            udlen, = unpack_from("<H", h, 86)
            ud, = unpack_from("<Q", h, 96)
            data = string_at(ud, udlen) if udlen else b""
            cpu = unpack_from("<H", h, 80)[0] if flags & 0x200 else h[80]
            if prov == PERFINFO:
                if op != 46:
                    return
                if len(data) >= ptr + 4:
                    ip = unpack_from("<Q" if ptr == 8 else "<I", data, 0)[0]
                    ptid, = unpack_from("<I", data, ptr)
                else:
                    ip, ptid = None, None
                if ptid == tid:
                    samples.append((n, ts, cpu, ver, ptr, udlen, ip, htid, hpid))
                elif htid == tid:
                    other["header_tid_only_sample"] += 1
            elif prov == STACKWALK:
                stack_ops[op] += 1
                if op == 32 and len(data) >= 16 + ptr:
                    ets, spid, stid = unpack_from("<qII", data, 0)
                    if stid == tid:
                        f0 = unpack_from("<Q" if ptr == 8 else "<I", data, 16)[0]
                        stacks[ets].append((f0, (len(data) - 16) // ptr, ts))
            elif prov == IMAGE:
                if op in (2, 3, 4, 10) and len(data) >= 56:
                    base, size, ipid, csum, stamp = unpack_from("<QQIII", data, 0)
                    if ipid in (pid, 0):
                        name = data[56:].decode("utf-16-le", "replace").split("\0", 1)[0]
                        name = name.replace("/", "\\").rsplit("\\", 1)[-1].lower()
                        (images if ipid == pid else kimages).append((op, ts, base, size, csum, stamp, name, ver))
            elif prov == PROCESS:
                if op in (1, 2, 3, 4) and unpack_from("<I", data, ptr)[0] == pid:
                    life.append(("process", op, ts))
            elif prov == THREAD:
                if op in (1, 2, 3, 4) and unpack_from("<II", data, 0) == (pid, tid):
                    life.append(("thread", op, ts))
            elif prov == KTC:
                other["ktc_op_%d" % op] += 1
                if op == 36 and len(data) >= 32:
                    base, rpid = unpack_from("<QI", data, 0)
                    if rpid in (pid, 0):
                        rsds.append((rpid, base, str(uuid.UUID(bytes_le=data[12:28])), unpack_from("<I", data, 28)[0]))
            elif prov == MARKER:
                if hpid == pid and htid == tid:
                    s = data.decode("utf-16-le", "replace").rstrip("\0")
                    if s.startswith("ELD060-"):
                        marks.append((int(s[-1]), ts))
                    else:
                        other["marker_other_text"] += 1
                else:
                    other["marker_other_thread"] += 1
        except Exception as e:  # never let a ctypes callback swallow a fault silently
            st["errors"] += 1
            if st["first_error"] is None:
                st["first_error"] = "%s at event %d" % (type(e).__name__, n)

    callback = CALLBACK(cb)
    lf = EVENT_TRACE_LOGFILEW()
    lf.LogFileName = str(path)
    lf.LoggerName = None
    lf.ProcessTraceMode = 0x10000000 | 0x1000  # EVENT_RECORD | RAW_TIMESTAMP; never REAL_TIME (0x100)
    assert not lf.ProcessTraceMode & 0x100
    lf.EventRecordCallback = callback
    handle = advapi.OpenTraceW(ctypes.byref(lf))
    if handle == 0xFFFFFFFFFFFFFFFF:
        raise OSError("OpenTraceW failed %d" % ctypes.GetLastError())
    hdr = lf.LogfileHeader
    header = dict(pointer_size=hdr.PointerSize, perf_freq=hdr.PerfFreq, clock_type=hdr.ReservedFlags,
                  events_lost=hdr.EventsLost, buffers_lost=hdr.BuffersLost,
                  major=hdr.Version & 0xFF, minor=(hdr.Version >> 8) & 0xFF)
    boot = hdr.BootTime
    arr = (ctypes.c_uint64 * 1)(handle)
    rc = advapi.ProcessTrace(arr, 1, None, None)
    advapi.CloseTrace(handle)
    header["process_trace_status"] = rc
    header["events_lost_after"] = lf.LogfileHeader.EventsLost
    return dict(st=st, header=header, boot=boot, samples=samples, stacks=stacks, stack_ops=stack_ops,
                images=images, kimages=kimages, rsds=rsds, life=life, marks=marks, other=other)


def intervals(evts):
    """Image lifetimes per base: Load(10)/DCStart(3) open, Unload(2) closes; DCEnd(4) is end rundown."""
    out = []
    open_ = {}
    for op, ts, base, size, csum, stamp, name, ver in sorted(evts, key=lambda x: x[1]):
        if op in (10, 3):
            if base in open_:
                continue  # duplicate rundown of an open mapping
            open_[base] = dict(start=ts if op == 10 else None, base=base, size=size, csum=csum, stamp=stamp, name=name)
        elif op == 2 and base in open_:
            m = open_.pop(base)
            m["end"] = ts
            out.append(m)
        elif op == 4 and base not in open_:
            out.append(dict(start=None, end=None, base=base, size=size, csum=csum, stamp=stamp, name=name))
    for m in open_.values():
        m["end"] = None
        out.append(m)
    return out


def find(maps, addr, ts):
    return [m for m in maps if m["base"] <= addr < m["base"] + m["size"]
            and (m["start"] is None or m["start"] <= ts) and (m["end"] is None or ts < m["end"])]


def norm(name):
    name = (name or "").lower()
    for ext in (".dll", ".exe", ".sys", ".pyd"):
        if name.endswith(ext):
            return name[:-len(ext)]
    return name


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def audit(unit, row, ev, d, ranges, sym):
    pin = ranges["image"]
    leaf = [tuple(x) for x in ranges["leaf"]]
    pin_guid, pin_age = ranges["pdb_guid"], ranges["pdb_age"]
    maps, kmaps = intervals(d["images"]), intervals(d["kimages"])
    rs = {(b, p): (g_, a) for p, b, g_, a in d["rsds"]}
    ntdll = [m for m in maps if m["name"] == "ntdll.dll"]
    a = Counter()
    rows = {}
    for (n, ts, cpu, ver, ptr, ln, ip, htid, hpid) in d["samples"]:
        r = dict(ordinal=n, q=ts, cpu=cpu, version=ver, width=ptr, bytes=ln)
        a["samples"] += 1
        a["version_%d" % ver] += 1
        a["width_%d_bytes_%d" % (ptr, ln)] += 1
        a["header_tid_equals_payload"] += htid == row["tid"]
        a["header_tid_" + ("ffffffff" if htid == 0xFFFFFFFF else "zero" if htid == 0 else "other")] += 1
        a["header_pid_" + ("worker" if hpid == row["pid"] else "ffffffff" if hpid == 0xFFFFFFFF else "other")] += 1
        if not ip:
            a["zero_or_missing"] += 1
            r.update(mode="unknown", cls="CHK")
            rows[n] = r
            continue
        hb = bool(ip >> (8 * ptr - 1))
        a["high_bit"] += hb
        if ip >= KERNEL_MIN:
            hits = find(kmaps, ip, ts)
            r.update(mode="kernel", cls="K", module=hits[0]["name"].rsplit(".", 1)[0] if len(hits) == 1 else None,
                     rva=ip - hits[0]["base"] if len(hits) == 1 else None)
            a["kernel_in_one_image" if len(hits) == 1 else "kernel_image_count_%d" % len(hits)] += 1
        elif ip <= USER_MAX:
            hits = find(maps, ip, ts)
            if len(hits) != 1:
                r.update(mode="user", cls="CH", module=None, rva=None)
                a["user_image_count_%d" % len(hits)] += 1
            else:
                m = hits[0]
                rva = ip - m["base"]
                header_ok = (m["size"], m["csum"], m["stamp"]) == (pin["size"], pin["checksum"], pin["stamp"])
                cv = rs.get((m["base"], row["pid"]))
                name = m["name"].rsplit(".", 1)[0]
                r.update(mode="user", module=name, rva=rva)
                if name != "ntdll":
                    r["cls"] = "H"  # a disjoint mapped image cannot contain the ntdll leaf
                else:
                    r["binding"] = ("rsds_exact" if header_ok and cv == (pin_guid, pin_age) else
                                    "header_only" if header_ok and cv is None else "mismatch")
                    a["ntdll_binding_" + r["binding"]] += 1
                    in_leaf = any(x <= rva < y for x, y in leaf)
                    r["cls"] = ("C" if in_leaf else "H") if r["binding"] != "mismatch" else "CH"
        else:
            r.update(mode="noncanonical", cls="CHK")
            a["noncanonical"] += 1
        # same-event stack corroboration (optional evidence)
        st = d["stacks"].get(ts, [])
        if not st:
            a["stack_none"] += 1
        else:
            a["stack_events_%d" % len(st)] += 1
            if any(f0 == ip for f0, _, _ in st):
                a["stack_leaf_agrees"] += 1
            else:
                a["stack_leaf_differs"] += 1
                f0 = st[0][0]
                a["stack_differs_" + ("kernel_ip" if ip >= KERNEL_MIN else "user_ip") + "_first_frame_" +
                  ("kernel" if f0 >= KERNEL_MIN else "user")] += 1
        rows[n] = r

    # lifetimes and markers vs public manifest
    life_obs = sorted([k, op, ts] for k, op, ts in d["life"] if op in (1, 2))
    a["lifetime_matches_manifest"] = life_obs == sorted(row["lifetime"])
    a["dc_rundown_life_records"] = sum(op in (3, 4) for _, op, _ in d["life"])
    a["markers_match_manifest"] = sorted([i, t] for i, t in d["marks"]) == sorted(row["marks"])
    starts = {k: ts for k, op, ts in d["life"] if op == 1}
    stops = {k: ts for k, op, ts in d["life"] if op == 2}
    for r in rows.values():
        inside = all(k in starts and k in stops and starts[k] <= r["q"] <= stops[k] for k in ("process", "thread"))
        r["in_lifetime"] = inside
        a["outside_lifetime"] += not inside
    a["count_matches_manifest"] = a["samples"] == row["expected_count"]
    a["ntdll_mappings"] = len(ntdll)
    a["ntdll_header_matches_pin"] = sum((m["size"], m["csum"], m["stamp"]) == (pin["size"], pin["checksum"], pin["stamp"]) for m in ntdll)
    a["ntdll_rsds_matches_pin"] = sum(rs.get((m["base"], row["pid"])) == (pin_guid, pin_age) for m in ntdll)
    a["rsds_records_worker_or_kernel"] = len(d["rsds"])
    a["stack_walk_ops"] = dict(sorted(("op_%d" % k, v) for k, v in d["stack_ops"].items()))

    # Compare with the chair's published filtered rows, by original ordinal
    pub = {e["ordinal"]: e for e in ev["events"]}
    cmp_ = Counter()
    cmp_["published"] = len(pub)
    cmp_["mine"] = len(rows)
    cmp_["ordinal_sets_equal"] = set(pub) == set(rows)
    for k, e in pub.items():
        r = rows.get(k)
        if r is None:
            cmp_["missing_in_mine"] += 1
            continue
        for f in ("q", "cpu", "version", "width", "bytes", "in_lifetime"):
            cmp_[f + "_equal"] += e[f] == r[f]
        cmp_["mode_equal"] += e["mode"] == r["mode"]
        if e["rva"] is not None or r.get("rva") is not None:
            cmp_["rva_compared"] += 1
            cmp_["rva_equal"] += e["rva"] == r.get("rva") and norm(e["module"]) == norm(r.get("module"))
    # classes in certain compute (public phase windows and clock bracket)
    tm = dict(ev["trace_marks"])
    v = max(lo - tm[i] for i, lo, hi in ev["worker_marks"])
    w = min(hi - tm[i] for i, lo, hi in ev["worker_marks"])
    win = [(x, y) for _, x, y in ev["phases"]]
    cls = Counter()
    strict = Counter()
    for r in rows.values():
        if any(x <= r["q"] + v and r["q"] + w < y for x, y in win):
            cls["certain"] += 1
            c = r["cls"]
            cls[c if len(c) == 1 else "unresolved_" + c] += 1
            if r.get("binding") == "header_only":
                strict["unresolved_CH"] += 1  # chair-style: no captured CodeView
            else:
                strict[c if len(c) == 1 else "unresolved_" + c] += 1
        elif any(x <= r["q"] + w and r["q"] + v < y for x, y in win):
            cls["edge"] += 1
        else:
            cls["outside"] += 1
    # Exploratory (not in the frozen protocol): logging delay of the worker's own stack records.
    # For a base sample at q, each StackWalk record carries EventTimeStamp == q and its own header
    # time t. t - q is the interval from the sample record to the logged walk on that path.
    lat = dict(first=[], last=[])
    qs = {r["q"] for r in rows.values()}
    nonsample = Counter()
    for r in rows.values():
        if not any(x <= r["q"] + v and r["q"] + w < y for x, y in win):
            continue
        st = sorted(d["stacks"].get(r["q"], []), key=lambda z: z[2])
        if st:
            lat["first"].append(st[0][2] - r["q"])
            lat["last"].append(st[-1][2] - r["q"])
    for ets, st in d["stacks"].items():
        if ets in qs:
            continue
        inside = any(x <= ets + v and ets + w < y for x, y in win)
        nonsample["records_compute" if inside else "records_elsewhere"] += len(st)
        if inside:
            nonsample["sum_delay_ticks_compute"] += sum(t - ets for _, _, t in st)

    def q_(xs, f):
        xs = sorted(xs)
        return xs[min(len(xs) - 1, int(f * len(xs)))] if xs else None

    stack_delay = {k: dict(n=len(x), sum_ticks=sum(x), min=min(x) if x else None, p50=q_(x, .5), p90=q_(x, .9),
                           p99=q_(x, .99), max=max(x) if x else None, negative=sum(1 for y in x if y < 0))
                   for k, x in lat.items()}
    stack_delay["worker_stacks_without_a_base_sample"] = dict(nonsample)
    return dict(unit=unit, arm=row["arm"], pair=row["pair"], qualification=row["qualification"],
                exploratory_stack_delay_compute=stack_delay,
                header=d["header"], reader=dict(events=d["st"]["n"], callback_errors=d["st"]["errors"],
                                                first_error=d["st"]["first_error"]),
                other=dict(d["other"]), checks=dict(a), comparison=dict(cmp_), clock=[v, w],
                compute_header_binding=dict(cls), compute_strict_codeview=dict(strict))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--copies", required=True)
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    repo = Path(a.repo)
    manifest = json.loads((repo / "docs/coordination/WP-0061/trace-manifest.json").read_text())
    ranges = json.loads((repo / "docs/coordination/WP-0061/ranges.json").read_text())
    sym = json.loads((repo / "docs/research/WP-0061/claude/symbols-check.json").read_text())
    scratch = Path(a.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    results, boots, ntbases, kbases = [], {}, {}, {}
    for row in manifest:
        unit = row["id"]
        if a.only and unit not in a.only:
            continue
        ev = json.loads(gzip.decompress((repo / "docs/research/WP-0061/evidence" / (unit + ".json.gz")).read_bytes()))
        row = dict(row, pid=ev["pid"], tid=ev["tid"])
        src = Path(a.copies) / row["actual_private"] / "capture.etl"
        if not src.exists():  # resume copies are keyed by unit id; the hash check below binds identity
            src = Path(a.copies) / unit / "capture.etl"
        before = sha256(src)
        if before != row["trace_sha256"]:
            raise SystemExit("%s: private copy does not match manifest hash" % unit)
        dup = scratch / (unit + ".etl")
        shutil.copyfile(src, dup)
        dup_hash = sha256(dup)
        t0 = time.time()
        d = decode(dup, row["pid"], row["tid"])
        secs = round(time.time() - t0, 1)
        dup.unlink()
        after = sha256(src)
        res = audit(unit, row, ev, d, ranges, sym)
        res["custody"] = dict(manifest_sha256=row["trace_sha256"], original_before=before == row["trace_sha256"],
                              duplicate_equal=dup_hash == before, original_after_unchanged=after == before,
                              scratch_deleted=not dup.exists(), decode_seconds=secs)
        boots[unit] = d["boot"]
        nt = sorted({m["base"] for m in intervals(d["images"]) if m["name"] == "ntdll.dll"})
        ntbases[unit] = tuple(nt)
        kn = sorted({m["base"] for m in intervals(d["kimages"]) if m["name"] == "ntoskrnl.exe"})
        kbases[unit] = tuple(kn)
        results.append(res)
        print(unit, json.dumps(dict(n=res["reader"]["events"], samples=res["checks"]["samples"],
                                    errs=res["reader"]["callback_errors"], cmp=res["comparison"].get("rva_equal"),
                                    custody=res["custody"])), file=sys.stderr, flush=True)

    def label(dct):
        keys = {}
        out = {}
        for u, v in dct.items():
            keys.setdefault(v, chr(ord("A") + len(keys)))
            out[u] = keys[v]
        return out

    summary = dict(reader="eld-owner-probe etl_audit.py (advapi32 OpenTraceW/ProcessTrace, raw QPC)",
                   boot_time_group=label(boots), worker_ntdll_base_group=label(ntbases),
                   ntoskrnl_base_group=label(kbases), units=results)
    Path(a.out).write_text(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
