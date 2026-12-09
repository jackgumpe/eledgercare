"""Standalone Windows x64 native ETW saved-ETL SampledProfile reader (eld-math-reviewer).

Uses Windows' native advapi32.dll OpenTraceW / ProcessTrace / CloseTrace consumer API
with PROCESS_TRACE_MODE_EVENT_RECORD | PROCESS_TRACE_MODE_RAW_TIMESTAMP (no TraceEvent.dll,
no .NET, no external packages).

Capture-zero guarantee:
- Ordinary saved-file replay only: LoggerName is always NULL, PROCESS_TRACE_MODE_REAL_TIME
  is never set (asserted), and only OpenTraceW/ProcessTrace/CloseTrace are bound.
- Zero live sessions, zero start/stop/control/enable trace APIs, zero OS/product changes.
- Private JSONL rows (containing unsigned hex pc) are written only to --out PATH; stdout
  emits only a non-identifying count/header summary with no absolute PCs or system rows.

Usage (Windows x64, Python 3.8+):
  python -I -B docs/research/WP-0061/gemini/native_etw_reader.py --etl PATH --tid INT --out PATH
  python -I -B docs/research/WP-0061/gemini/native_etw_reader.py --selftest
"""
import argparse
import ctypes
from ctypes import c_int32, c_int64, c_ubyte, c_uint8, c_uint16, c_uint32, c_uint64, c_void_p, c_wchar, c_wchar_p
import json
from pathlib import Path
import struct
import sys
import tempfile

# Win32 ETW consumer mode flags (evntcons.h)
PROCESS_TRACE_MODE_REAL_TIME = 0x00000100
PROCESS_TRACE_MODE_RAW_TIMESTAMP = 0x00001000
PROCESS_TRACE_MODE_EVENT_RECORD = 0x10000000
OFFLINE_REPLAY_MODE = PROCESS_TRACE_MODE_EVENT_RECORD | PROCESS_TRACE_MODE_RAW_TIMESTAMP
INVALID_PROCESSTRACE_HANDLE = (1 << 64) - 1

# EVENT_HEADER.Flags (evntcons.h)
EVENT_HEADER_FLAG_32_BIT_HEADER = 0x0020
EVENT_HEADER_FLAG_64_BIT_HEADER = 0x0040
EVENT_HEADER_FLAG_CLASSIC_HEADER = 0x0100
EVENT_HEADER_FLAG_PROCESSOR_INDEX = 0x0200

# Classic PerfInfo provider GUID {ce1dbfb4-137e-4da6-87b0-3f59aa102cbc} and SampledProfile opcode 46
PERFINFO_D1 = 0xCE1DBFB4
PERFINFO_D2 = 0x137E
PERFINFO_D3 = 0x4DA6
PERFINFO_D4 = (0x87, 0xB0, 0x3F, 0x59, 0xAA, 0x10, 0x2C, 0xBC)
SAMPLED_PROFILE_OPCODE = 46
CLOCK_TYPE_QPC = 1


class GUID(ctypes.Structure):
    _fields_ = [("Data1", c_uint32), ("Data2", c_uint16), ("Data3", c_uint16), ("Data4", c_uint8 * 8)]


class SYSTEMTIME(ctypes.Structure):
    _fields_ = [(n, c_uint16) for n in (
        "wYear", "wMonth", "wDayOfWeek", "wDay", "wHour", "wMinute", "wSecond", "wMilliseconds"
    )]


class TIME_ZONE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("Bias", c_int32), ("StandardName", c_wchar * 32), ("StandardDate", SYSTEMTIME), ("StandardBias", c_int32),
        ("DaylightName", c_wchar * 32), ("DaylightDate", SYSTEMTIME), ("DaylightBias", c_int32),
    ]


class _PROC_PAIR(ctypes.Structure):
    _fields_ = [("ProcessorNumber", c_uint8), ("Alignment", c_uint8)]


class _PROC_UNION(ctypes.Union):
    _fields_ = [("s", _PROC_PAIR), ("ProcessorIndex", c_uint16)]


class ETW_BUFFER_CONTEXT(ctypes.Structure):
    _fields_ = [("u", _PROC_UNION), ("LoggerId", c_uint16)]


class EVENT_DESCRIPTOR(ctypes.Structure):
    _fields_ = [
        ("Id", c_uint16), ("Version", c_uint8), ("Channel", c_uint8),
        ("Level", c_uint8), ("Opcode", c_uint8), ("Task", c_uint16), ("Keyword", c_uint64),
    ]


class EVENT_HEADER(ctypes.Structure):
    _fields_ = [
        ("Size", c_uint16), ("HeaderType", c_uint16), ("Flags", c_uint16), ("EventProperty", c_uint16),
        ("ThreadId", c_uint32), ("ProcessId", c_uint32), ("TimeStamp", c_int64), ("ProviderId", GUID),
        ("EventDescriptor", EVENT_DESCRIPTOR), ("ProcessorTime", c_uint64), ("ActivityId", GUID),
    ]


class EVENT_RECORD(ctypes.Structure):
    _fields_ = [
        ("EventHeader", EVENT_HEADER), ("BufferContext", ETW_BUFFER_CONTEXT),
        ("ExtendedDataCount", c_uint16), ("UserDataLength", c_uint16),
        ("ExtendedData", c_void_p), ("UserData", c_void_p), ("UserContext", c_void_p),
    ]


class EVENT_TRACE_HEADER(ctypes.Structure):
    _fields_ = [
        ("Size", c_uint16), ("FieldTypeFlags", c_uint16), ("Version", c_uint32),
        ("ThreadId", c_uint32), ("ProcessId", c_uint32), ("TimeStamp", c_int64),
        ("Guid", GUID), ("ProcessorTime", c_uint64),
    ]


class EVENT_TRACE(ctypes.Structure):
    _fields_ = [
        ("Header", EVENT_TRACE_HEADER), ("InstanceId", c_uint32), ("ParentInstanceId", c_uint32),
        ("ParentGuid", GUID), ("MofData", c_void_p), ("MofLength", c_uint32),
        ("BufferContext", ETW_BUFFER_CONTEXT),
    ]


class TRACE_LOGFILE_HEADER(ctypes.Structure):
    _fields_ = [
        ("BufferSize", c_uint32), ("Version", c_uint32), ("ProviderVersion", c_uint32),
        ("NumberOfProcessors", c_uint32), ("EndTime", c_int64), ("TimerResolution", c_uint32),
        ("MaximumFileSize", c_uint32), ("LogFileMode", c_uint32), ("BuffersWritten", c_uint32),
        ("StartBuffers", c_uint32), ("PointerSize", c_uint32), ("EventsLost", c_uint32),
        ("CpuSpeedInMHz", c_uint32), ("LoggerName", c_wchar_p), ("LogFileName", c_wchar_p),
        ("TimeZone", TIME_ZONE_INFORMATION), ("BootTime", c_int64), ("PerfFreq", c_int64),
        ("StartTime", c_int64), ("ReservedFlags", c_uint32), ("BuffersLost", c_uint32),
    ]


EVENT_RECORD_CALLBACK = ctypes.WINFUNCTYPE(None, ctypes.POINTER(EVENT_RECORD))


class EVENT_TRACE_LOGFILEW(ctypes.Structure):
    _fields_ = [
        ("LogFileName", c_wchar_p), ("LoggerName", c_wchar_p), ("CurrentTime", c_int64),
        ("BuffersRead", c_uint32), ("ProcessTraceMode", c_uint32), ("CurrentEvent", EVENT_TRACE),
        ("LogfileHeader", TRACE_LOGFILE_HEADER), ("BufferCallback", c_void_p),
        ("BufferSize", c_uint32), ("Filled", c_uint32), ("EventsLost", c_uint32),
        ("EventRecordCallback", EVENT_RECORD_CALLBACK), ("IsKernelTrace", c_uint32), ("Context", c_void_p),
    ]


def decode_event_record(rec, target_tid, clock_type=CLOCK_TYPE_QPC):
    """Decode one EVENT_RECORD; returns ('ignore', None), ('unreadable_other', None), or ('emit', dict)."""
    hdr = rec.EventHeader
    if hdr.EventDescriptor.Opcode != SAMPLED_PROFILE_OPCODE:
        return "ignore", None
    pid = hdr.ProviderId
    if pid.Data1 != PERFINFO_D1 or pid.Data2 != PERFINFO_D2 or pid.Data3 != PERFINFO_D3 or tuple(pid.Data4) != PERFINFO_D4:
        return "ignore", None

    flags = int(hdr.Flags)
    qpc = int(hdr.TimeStamp)
    version = int(hdr.EventDescriptor.Version)
    length = int(rec.UserDataLength)
    cpu = int(rec.BufferContext.u.ProcessorIndex) if (flags & EVENT_HEADER_FLAG_PROCESSOR_INDEX) else int(rec.BufferContext.u.s.ProcessorNumber)

    gates = []
    if clock_type != CLOCK_TYPE_QPC:
        gates.append(f"unsupported_clock_type_{clock_type}")
    if not (flags & EVENT_HEADER_FLAG_CLASSIC_HEADER):
        gates.append("non_classic_header")

    has64 = bool(flags & EVENT_HEADER_FLAG_64_BIT_HEADER)
    has32 = bool(flags & EVENT_HEADER_FLAG_32_BIT_HEADER)
    if has64 and not has32:
        width = 8
    elif has32 and not has64:
        width = 4
    else:
        width = None
        gates.append("unsupported_width_flag")

    if version != 2:
        gates.append(f"unsupported_version_{version}")

    if width in (4, 8) and length >= width + 4 and rec.UserData:
        raw = ctypes.string_at(rec.UserData, length)
        pc_val = struct.unpack_from("<Q" if width == 8 else "<I", raw, 0)[0]
        payload_tid = struct.unpack_from("<I", raw, width)[0]
        if payload_tid != target_tid:
            return "ignore", None
        if version == 2 and length != width + 8:
            gates.append(f"unexpected_length_{length}")
        pc_hex = f"0x{pc_val:016x}" if width == 8 else f"0x{pc_val:08x}"
        return "emit", {
            "qpc": qpc, "cpu": cpu, "tid": int(payload_tid), "version": version,
            "width": width, "bytes": length, "pc": pc_hex, "gates": gates, "ok": (not gates),
        }

    if length > 0 and not rec.UserData:
        gates.append("null_userdata_ptr")
    elif width in (4, 8) and length < width + 4:
        gates.append(f"truncated_payload_{length}")
    if int(hdr.ThreadId) == target_tid:
        return "emit", {
            "qpc": qpc, "cpu": cpu, "tid": int(target_tid), "version": version,
            "width": width, "bytes": length, "pc": None, "gates": gates, "ok": False,
        }
    return "unreadable_other", None


def _bind_advapi32():
    if ctypes.sizeof(c_void_p) != 8:
        raise RuntimeError("Windows x64 (64-bit Python) is required")
    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    adv.OpenTraceW.argtypes = [ctypes.POINTER(EVENT_TRACE_LOGFILEW)]
    adv.OpenTraceW.restype = c_uint64
    adv.ProcessTrace.argtypes = [ctypes.POINTER(c_uint64), c_uint32, c_void_p, c_void_p]
    adv.ProcessTrace.restype = c_uint32
    adv.CloseTrace.argtypes = [c_uint64]
    adv.CloseTrace.restype = c_uint32
    return adv


def replay_saved_etl(etl_path, target_tid, out_path):
    """Replay one saved .etl file read-only via OpenTraceW/ProcessTrace and write private JSONL."""
    if not (isinstance(target_tid, int) and not isinstance(target_tid, bool) and 0 <= target_tid <= 0xFFFFFFFF):
        raise ValueError(f"target_tid must be a 32-bit unsigned integer, got {target_tid!r}")
    src = Path(etl_path)
    if not src.is_file():
        raise FileNotFoundError(f"saved ETL file not found: {src.name}")
    assert not (OFFLINE_REPLAY_MODE & PROCESS_TRACE_MODE_REAL_TIME), "real-time mode forbidden"

    adv = _bind_advapi32()
    dst = Path(out_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    state = {"clock_type": None, "matched": 0, "clean": 0, "faults": 0, "unreadable_other": 0, "err": None}

    with dst.open("w", encoding="utf-8", newline="\n") as fh:
        def _on_event(p_rec):
            if state["err"] is not None or not p_rec:
                return
            try:
                if not state["clock_type"]:
                    state["clock_type"] = int(logfile.LogfileHeader.ReservedFlags)
                action, row = decode_event_record(p_rec.contents, target_tid, state["clock_type"])
                if action == "emit":
                    state["matched"] += 1
                    state["clean" if row["ok"] else "faults"] += 1
                    fh.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                elif action == "unreadable_other":
                    state["unreadable_other"] += 1
            except Exception as exc:
                state["err"] = exc

        cb = EVENT_RECORD_CALLBACK(_on_event)
        etl_wstr = str(src.resolve())
        logfile = EVENT_TRACE_LOGFILEW()
        logfile.LogFileName = etl_wstr
        logfile.LoggerName = None
        logfile.ProcessTraceMode = OFFLINE_REPLAY_MODE
        logfile.EventRecordCallback = cb

        ctypes.set_last_error(0)
        handle = adv.OpenTraceW(ctypes.byref(logfile))
        if handle == INVALID_PROCESSTRACE_HANDLE:
            err = ctypes.get_last_error()
            raise OSError(err, f"OpenTraceW failed with Win32 error {err}")

        try:
            state["clock_type"] = int(logfile.LogfileHeader.ReservedFlags)
            h_arr = (c_uint64 * 1)(handle)
            rc = adv.ProcessTrace(h_arr, 1, None, None)
            if rc != 0:
                raise OSError(rc, f"ProcessTrace failed with Win32 error {rc}")
        finally:
            adv.CloseTrace(handle)

    if state["err"] is not None:
        raise state["err"]
    return {
        "reader": "native-win32-opentrace-processtrace-v1",
        "mode": "offline_file_replay_only",
        "capture_zero": True,
        "target_tid": target_tid,
        "clock_type": state["clock_type"],
        "clock_is_qpc": (state["clock_type"] == CLOCK_TYPE_QPC),
        "perf_freq": int(logfile.LogfileHeader.PerfFreq),
        "trace_pointer_size": int(logfile.LogfileHeader.PointerSize),
        "buffers_read": int(logfile.BuffersRead),
        "events_lost": int(logfile.LogfileHeader.EventsLost),
        "buffers_lost": int(logfile.LogfileHeader.BuffersLost),
        "matched_rows": state["matched"],
        "clean_rows": state["clean"],
        "fault_rows": state["faults"],
        "unreadable_perfinfo46_other_tid": state["unreadable_other"],
    }


def selftest():
    """Verify x64 struct offsets, offline OpenTraceW error paths, and constructed EVENT_RECORD cases."""
    assert ctypes.sizeof(GUID) == 16 and ctypes.sizeof(SYSTEMTIME) == 16 and ctypes.sizeof(TIME_ZONE_INFORMATION) == 172
    assert ctypes.sizeof(ETW_BUFFER_CONTEXT) == 4 and ctypes.sizeof(EVENT_DESCRIPTOR) == 16
    assert ctypes.sizeof(EVENT_HEADER) == 80 and ctypes.sizeof(EVENT_RECORD) == 112
    assert ctypes.sizeof(EVENT_TRACE_HEADER) == 48 and ctypes.sizeof(EVENT_TRACE) == 88
    assert ctypes.sizeof(TRACE_LOGFILE_HEADER) == 280 and ctypes.sizeof(EVENT_TRACE_LOGFILEW) == 448
    assert EVENT_TRACE_LOGFILEW.LogFileName.offset == 0 and EVENT_TRACE_LOGFILEW.LoggerName.offset == 8
    assert EVENT_TRACE_LOGFILEW.ProcessTraceMode.offset == 28 and EVENT_TRACE_LOGFILEW.LogfileHeader.offset == 120
    assert EVENT_TRACE_LOGFILEW.EventRecordCallback.offset == 424 and EVENT_TRACE_LOGFILEW.Context.offset == 440
    assert TRACE_LOGFILE_HEADER.PerfFreq.offset == 256 and TRACE_LOGFILE_HEADER.ReservedFlags.offset == 272
    assert EVENT_RECORD.BufferContext.offset == 80 and EVENT_RECORD.UserDataLength.offset == 86 and EVENT_RECORD.UserData.offset == 96

    def make_rec(opcode=46, version=2, flags=EVENT_HEADER_FLAG_CLASSIC_HEADER | EVENT_HEADER_FLAG_64_BIT_HEADER | EVENT_HEADER_FLAG_PROCESSOR_INDEX,
                 qpc=975722075808, cpu=9, header_tid=0xFFFFFFFF, payload=b"", perfinfo=True):
        rec = EVENT_RECORD()
        rec.EventHeader.Flags = flags
        rec.EventHeader.ThreadId = header_tid
        rec.EventHeader.TimeStamp = qpc
        rec.EventHeader.EventDescriptor.Opcode = opcode
        rec.EventHeader.EventDescriptor.Version = version
        if perfinfo:
            rec.EventHeader.ProviderId = GUID(PERFINFO_D1, PERFINFO_D2, PERFINFO_D3, (c_uint8 * 8)(*PERFINFO_D4))
        if flags & EVENT_HEADER_FLAG_PROCESSOR_INDEX:
            rec.BufferContext.u.ProcessorIndex = cpu
        else:
            rec.BufferContext.u.s.ProcessorNumber = cpu
        buf = (c_ubyte * len(payload))(*payload) if payload else None
        rec.UserDataLength = len(payload)
        rec.UserData = ctypes.addressof(buf) if buf is not None else 0
        return rec, buf

    tid = 15764
    # 1. Clean 64-bit user + high-bit kernel + duplicate occurrence preservation
    r_user, _b1 = make_rec(payload=struct.pack("<QII", 0x00007FF81234ABCD, tid, 1))
    r_kern, _b2 = make_rec(cpu=260, payload=struct.pack("<QII", 0xFFFFF801ABCDEF01, tid, 1))
    a1, d1 = decode_event_record(r_user, tid)
    a2, d2 = decode_event_record(r_user, tid)  # exact duplicate must be retained
    a3, d3 = decode_event_record(r_kern, tid)
    assert a1 == a2 == a3 == "emit" and d1 == d2 and d1["ok"] and d1["pc"] == "0x00007ff81234abcd" and d1["cpu"] == 9
    assert d3["ok"] and d3["pc"] == "0xfffff801abcdef01" and d3["cpu"] == 260 and d3["width"] == 8 and d3["bytes"] == 16
    # 2. Legacy 8-bit ProcessorNumber (PROCESSOR_INDEX flag clear, Alignment byte non-zero)
    r_leg, _b3 = make_rec(flags=EVENT_HEADER_FLAG_CLASSIC_HEADER | EVENT_HEADER_FLAG_64_BIT_HEADER, cpu=5, payload=struct.pack("<QII", 0x1000, tid, 1))
    r_leg.BufferContext.u.s.Alignment = 8
    _, d_leg = decode_event_record(r_leg, tid)
    assert d_leg["ok"] and d_leg["cpu"] == 5
    # 3. Non-target TID, wrong opcode, wrong provider ignored
    for r_ign, _ in [
        make_rec(payload=struct.pack("<QII", 0x1000, tid + 1, 1)),
        make_rec(opcode=47, payload=struct.pack("<QII", 0x1000, tid, 1)),
        make_rec(perfinfo=False, payload=struct.pack("<QII", 0x1000, tid, 1)),
    ]:
        assert decode_event_record(r_ign, tid) == ("ignore", None)
    # 4. Version fault, unexpected length, non-classic header, unsupported clock type, truncated payload, ambiguous width
    r_ver, _b4 = make_rec(version=3, payload=struct.pack("<QII", 0x2000, tid, 1))
    _, d_ver = decode_event_record(r_ver, tid)
    assert not d_ver["ok"] and "unsupported_version_3" in d_ver["gates"]
    r_len, _b5 = make_rec(payload=struct.pack("<QI", 0x3000, tid))  # 12 bytes instead of 16 on v2 x64
    _, d_len = decode_event_record(r_len, tid)
    assert not d_len["ok"] and "unexpected_length_12" in d_len["gates"] and d_len["pc"] == "0x0000000000003000"
    r_clk, _b6 = make_rec(payload=struct.pack("<QII", 0x4000, tid, 1))
    _, d_clk = decode_event_record(r_clk, tid, clock_type=2)
    assert not d_clk["ok"] and "unsupported_clock_type_2" in d_clk["gates"]
    r_nc, _b7 = make_rec(flags=EVENT_HEADER_FLAG_64_BIT_HEADER, payload=struct.pack("<QII", 0x5000, tid, 1))
    _, d_nc = decode_event_record(r_nc, tid)
    assert not d_nc["ok"] and "non_classic_header" in d_nc["gates"]
    r_tr_hit, _b8 = make_rec(header_tid=tid, payload=b"\x01\x02\x03\x04")
    a_tr, d_tr = decode_event_record(r_tr_hit, tid)
    assert a_tr == "emit" and not d_tr["ok"] and d_tr["pc"] is None and "truncated_payload_4" in d_tr["gates"]
    r_tr_oth, _b9 = make_rec(header_tid=999, payload=b"\x01\x02")
    assert decode_event_record(r_tr_oth, tid) == ("unreadable_other", None)
    r_bw, _b10 = make_rec(flags=EVENT_HEADER_FLAG_CLASSIC_HEADER, header_tid=tid, payload=struct.pack("<QII", 0x6000, tid, 1))
    _, d_bw = decode_event_record(r_bw, tid)
    assert not d_bw["ok"] and d_bw["width"] is None and "unsupported_width_flag" in d_bw["gates"]
    r_32, _b11 = make_rec(flags=EVENT_HEADER_FLAG_CLASSIC_HEADER | EVENT_HEADER_FLAG_32_BIT_HEADER, payload=struct.pack("<III", 0x00123456, tid, 1))
    _, d_32 = decode_event_record(r_32, tid)
    assert d_32["ok"] and d_32["width"] == 4 and d_32["bytes"] == 12 and d_32["pc"] == "0x00123456"
    r_zero, _b12 = make_rec(payload=struct.pack("<QII", 0, tid, 1))
    _, d_zero = decode_event_record(r_zero, tid)
    assert d_zero["ok"] and d_zero["pc"] == "0x0000000000000000"
    r_np, _ = make_rec(header_tid=tid, payload=b"")
    r_np.UserDataLength = 16  # non-zero length with NULL UserData pointer
    _, d_np = decode_event_record(r_np, tid)
    assert not d_np["ok"] and d_np["pc"] is None and "null_userdata_ptr" in d_np["gates"]
    # 5. Offline OpenTraceW error-path check on empty temp file (ERROR_FILE_CORRUPT=1392)
    adv = _bind_advapi32()
    with tempfile.TemporaryDirectory() as td:
        empty = Path(td) / "empty.etl"
        empty.write_bytes(b"")
        lf = EVENT_TRACE_LOGFILEW()
        lf.LogFileName = str(empty)
        lf.LoggerName = None
        lf.ProcessTraceMode = OFFLINE_REPLAY_MODE
        ctypes.set_last_error(0)
        assert adv.OpenTraceW(ctypes.byref(lf)) == INVALID_PROCESSTRACE_HANDLE
        assert ctypes.get_last_error() == 1392
    return {"selftest": "passed", "structs_verified_x64": True, "opentrace_empty_file_error": 1392, "capture_zero": True}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Standalone Windows x64 native ETW saved-ETL SampledProfile reader.")
    ap.add_argument("--etl", help="Path to saved .etl file (read-only replay)")
    ap.add_argument("--tid", type=int, help="Target thread ID (unsigned 32-bit integer)")
    ap.add_argument("--out", help="Private output JSONL path")
    ap.add_argument("--selftest", action="store_true", help="Run offline struct & constructed-record selftest")
    args = ap.parse_args(argv)
    if args.selftest:
        print(json.dumps(selftest(), sort_keys=True))
        return
    if not args.etl or args.tid is None or not args.out:
        ap.error("--etl, --tid, and --out are required unless --selftest is specified")
    summary = replay_saved_etl(args.etl, args.tid, args.out)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
