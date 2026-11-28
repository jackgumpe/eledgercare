"""WP-0047 Stage 1a (r2) 64-bit Windows cooperative Win32 helpers.

Minimal surgical update over r1 (3504b161), preserving both frozen v1/r0
(a60c5e39 / d643007c) and r1 (3504b161 / 5254cfae) untouched.

Pure Python standard library + ctypes only. Zero third-party imports, zero
torch/CUDA calls, zero network I/O, zero unrelated process handle opens,
zero privilege changes.

Reconciliation with eld-rd-reviewer (f0518d98) findings:
- R2: Emits exact keys `call_filetime` (= GetSystemTimeAsFileTime coarse before
  CreateProcessW) and `returned_filetime` (= GetSystemTimePreciseAsFileTime
  after CreateProcessW), unconditionally bracketing EPROCESS.CreateTime under
  both coarse and precise kernel process-time clocks, alongside raw coarse and
  precise diagnostics.
- R3: Emits exact key `resume_previous_suspend_count` (= int(ResumeThread(...)))
  alongside `suspend_count`.
- R4: Upgrades benign own-file `probe_write_denied(path)` to request
  GENERIC_WRITE with share = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE (7),
  proving the held ReOpenFile read-only view (ShareWrite=0) explicitly denies
  concurrent writers with ERROR_SHARING_VIOLATION (32).
"""
from __future__ import annotations

import _winapi
from contextlib import contextmanager
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Callable

K32 = ct.WinDLL("kernel32", use_last_error=True)
KBASE = ct.WinDLL("kernelbase", use_last_error=True)
ADV = ct.WinDLL("advapi32", use_last_error=True)
SHELL32 = ct.WinDLL("shell32", use_last_error=True)

H, D, P, B, W = wt.HANDLE, wt.DWORD, ct.c_void_p, wt.BOOL, wt.LPCWSTR

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
FILE_SHARE_DELETE = 0x00000004
FILE_SHARE_ALL = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE  # 7
CREATE_NEW = 1
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x00000080

CREATE_NO_WINDOW = 0x08000000
CREATE_SUSPENDED = 0x00000004
DEBUG_ONLY_THIS_PROCESS = 0x00000002
DIRECT_LAUNCH_FLAGS = CREATE_NO_WINDOW | CREATE_SUSPENDED | DEBUG_ONLY_THIS_PROCESS  # 0x08000006

JOB_LIMIT_JOB_MEMORY = 0x00000200
JOB_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
STAGE1A_JOB_FLAGS = JOB_LIMIT_KILL_ON_JOB_CLOSE | JOB_LIMIT_JOB_MEMORY  # 0x2200
STAGE1A_JOB_COMMIT_BYTES = 512 * (1 << 20)

DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
STATUS_BREAKPOINT = 0x80000003
ERROR_SHARING_VIOLATION = 32
ERROR_SEM_TIMEOUT = 121

SELF_PROCESS = -1
INVALID_HANDLE_VALUE = ct.c_void_p(-1).value
clock = time.perf_counter_ns

HOST_PATH_RE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]|[/\\]Users[/\\]|AppData[/\\]Local|"
    + r"Asp\.net" + r" Projects|"
    + r"eLedgerCare" + r"-(?:Speed|Q0)|w04[0-9]-)"
)


def _bind(lib: Any, name: str, result: Any, *params: Any) -> Any:
    fn = getattr(lib, name)
    fn.restype = result
    fn.argtypes = params
    return fn


close_handle = _bind(K32, "CloseHandle", B, H)
create_file = _bind(K32, "CreateFileW", H, W, D, D, P, D, D, H)
reopen_file = _bind(K32, "ReOpenFile", H, H, D, D, D)
get_file_info = _bind(K32, "GetFileInformationByHandle", B, H, P)
get_volume_info = _bind(K32, "GetVolumeInformationByHandleW", B, H, wt.LPWSTR, D, P, P, P, wt.LPWSTR, D)
get_final_path = _bind(K32, "GetFinalPathNameByHandleW", D, H, wt.LPWSTR, D, D)
write_file = _bind(K32, "WriteFile", B, H, P, D, P, P)
flush_file = _bind(K32, "FlushFileBuffers", B, H)
get_process_times = _bind(K32, "GetProcessTimes", B, H, P, P, P, P)
get_system_time_coarse = _bind(K32, "GetSystemTimeAsFileTime", None, P)
get_system_time_precise = _bind(K32, "GetSystemTimePreciseAsFileTime", None, P)
get_process_id = _bind(K32, "GetProcessId", D, H)
get_current_tid = _bind(K32, "GetCurrentThreadId", D)
compare_handles = _bind(KBASE, "CompareObjectHandles", B, H, H)
resume_thread = _bind(K32, "ResumeThread", D, H)
create_job = _bind(K32, "CreateJobObjectW", H, P, W)
set_job_info = _bind(K32, "SetInformationJobObject", B, H, ct.c_int, P, D)
query_job_info = _bind(K32, "QueryInformationJobObject", B, H, ct.c_int, P, D, P)
assign_job = _bind(K32, "AssignProcessToJobObject", B, H, H)
is_in_job = _bind(K32, "IsProcessInJob", B, H, H, P)
query_full_image = _bind(K32, "QueryFullProcessImageNameW", B, H, D, wt.LPWSTR, P)
wait_debug_event = _bind(K32, "WaitForDebugEvent", B, P, D)
continue_debug_event = _bind(K32, "ContinueDebugEvent", B, D, D, D)
get_env_strings = _bind(K32, "GetEnvironmentStringsW", ct.c_void_p)
free_env_strings = _bind(K32, "FreeEnvironmentStringsW", B, ct.c_void_p)

open_process_token = _bind(ADV, "OpenProcessToken", B, H, D, P)
get_token_info = _bind(ADV, "GetTokenInformation", B, H, D, P, D, P)
get_sid_sub_count = _bind(ADV, "GetSidSubAuthorityCount", ct.POINTER(ct.c_ubyte), P)
get_sid_sub_auth = _bind(ADV, "GetSidSubAuthority", ct.POINTER(D), P, D)
is_user_admin = _bind(SHELL32, "IsUserAnAdmin", B)


def filetime_coarse_100ns() -> int:
    ft = ct.c_ulonglong()
    get_system_time_coarse(ct.byref(ft))
    return int(ft.value)


def filetime_100ns() -> int:
    ft = ct.c_ulonglong()
    get_system_time_precise(ct.byref(ft))
    return int(ft.value)


class JobBasicLimitInfo(ct.Structure):
    _fields_ = [
        ("process_time", ct.c_longlong),
        ("job_time", ct.c_longlong),
        ("flags", D),
        ("min_ws", ct.c_size_t),
        ("max_ws", ct.c_size_t),
        ("active", D),
        ("affinity", ct.c_size_t),
        ("priority", D),
        ("schedule", D),
    ]


class JobIoCounters(ct.Structure):
    _fields_ = [
        ("reads", ct.c_ulonglong),
        ("writes", ct.c_ulonglong),
        ("other", ct.c_ulonglong),
        ("read_bytes", ct.c_ulonglong),
        ("write_bytes", ct.c_ulonglong),
        ("other_bytes", ct.c_ulonglong),
    ]


class JobExtendedLimitInfo(ct.Structure):
    _fields_ = [
        ("basic", JobBasicLimitInfo),
        ("io", JobIoCounters),
        ("process_commit", ct.c_size_t),
        ("job_commit", ct.c_size_t),
        ("peak_process", ct.c_size_t),
        ("peak_job", ct.c_size_t),
    ]


class DebugEventData(ct.Union):
    _fields_ = [("h", H * 20), ("dw", D * 40)]


class DebugEvent(ct.Structure):
    _fields_ = [("kind", D), ("pid", D), ("tid", D), ("body", DebugEventData)]


def checked(value: Any) -> Any:
    if not value:
        raise ct.WinError(ct.get_last_error())
    return value


def canonical_encode(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def canonical_sha256(obj: Any) -> str:
    return hashlib.sha256(canonical_encode(obj)).hexdigest()


def file_sha256(path: Path | str, *, chunk_bytes: int = 8 * (1 << 20), on_chunk: Callable[[], None] | None = None) -> tuple[str, int]:
    """Streaming SHA-256 and exact byte length via read-only FILE_SHARE_READ handle."""
    h = file_open(path, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING)
    total = 0
    hsh = hashlib.sha256()
    with as_stream(h) as stream:
        while True:
            if on_chunk is not None:
                on_chunk()
            buf = stream.read(chunk_bytes)
            if not buf:
                break
            total += len(buf)
            hsh.update(buf)
    return hsh.hexdigest(), total


def read_json(path: Path | str) -> Any:
    return json.loads(Path(path).read_bytes().decode("utf-8"))


def save_json_exclusive(path: Path | str, data: Any) -> None:
    p = Path(path)
    text = json.dumps(data, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"
    with p.open("xb") as out:
        out.write(text.encode("utf-8"))


def publish_json_atomic(path: Path | str, data: Any) -> None:
    p = Path(path)
    tmp = p.with_suffix(p.suffix + ".pending")
    save_json_exclusive(tmp, data)
    tmp.rename(p)


def wait_for_file(path: Path | str, timeout_s: float = 30.0) -> None:
    p = Path(path)
    end = time.monotonic() + timeout_s
    while not p.is_file():
        if time.monotonic() >= end:
            raise TimeoutError(f"timeout waiting for {p.name}")
        time.sleep(0.005)


def token_state() -> dict[str, Any]:
    token = H()
    needed = D()
    elevated = D()
    checked(open_process_token(SELF_PROCESS, 8, ct.byref(token)))
    try:
        checked(get_token_info(token, 20, ct.byref(elevated), 4, ct.byref(needed)))
        label = ct.create_string_buffer(256)
        checked(get_token_info(token, 25, label, len(label), ct.byref(needed)))
        sid = P.from_buffer(label).value
        count = get_sid_sub_count(sid)[0]
        rid = int(get_sid_sub_auth(sid, count - 1)[0])
        effective_admin = bool(is_user_admin())
        return {
            "integrity_rid": rid,
            "elevated": int(elevated.value),
            "effective_admin": effective_admin,
        }
    finally:
        checked(close_handle(token))


def ordinary() -> dict[str, Any]:
    state = token_state()
    if state["elevated"] != 0 or state["effective_admin"] or state["integrity_rid"] != 8192:
        raise PermissionError(
            f"requires ordinary medium non-elevated token; "
            f"elevated={state['elevated']}, RID={state['integrity_rid']}, "
            f"effective_admin={state['effective_admin']}"
        )
    return state


def file_open(path: Path | str, rights: int, share: int, disposition: int = OPEN_EXISTING) -> int:
    handle = create_file(str(path), rights, share, None, disposition, FILE_ATTRIBUTE_NORMAL, None)
    if handle == INVALID_HANDLE_VALUE:
        raise ct.WinError(ct.get_last_error())
    return int(handle)


def probe_write_denied(path: Path | str, *, share: int = FILE_SHARE_ALL) -> int:
    """Benign own-file R4 probe: attempt GENERIC_WRITE with maximally permissive share (7).

    Because share=7 allows all existing handle modes, the ONLY reason CreateFileW fails
    with ERROR_SHARING_VIOLATION (32) is that the held read-only view denies ShareWrite.
    If CreateFileW unexpectedly succeeds, closes the handle immediately without writing
    and returns 0.
    """
    handle = create_file(str(path), GENERIC_WRITE, int(share), None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None)
    if handle != INVALID_HANDLE_VALUE:
        close_handle(int(handle))
        return 0
    return int(ct.get_last_error())


def identity_and_links(handle: int) -> dict[str, Any]:
    fields = (D * 13)()
    checked(get_file_info(handle, fields))
    vol_serial = int(fields[7])
    file_size = (int(fields[8]) << 32) + int(fields[9])
    n_links = int(fields[10])
    file_index = (int(fields[11]) << 32) + int(fields[12])
    return {
        "object": [vol_serial, file_index],
        "n_links": n_links,
        "file_size": file_size,
    }


def filesystem_name(handle: int) -> str:
    name = ct.create_unicode_buffer(64)
    checked(get_volume_info(handle, None, 0, None, None, None, name, len(name)))
    return name.value


def final_path(handle: int) -> str | None:
    buf = ct.create_unicode_buffer(32768)
    n = get_final_path(handle, buf, len(buf), 0)
    if not n or n >= len(buf):
        return None
    val = buf.value
    if val.startswith("\\\\?\\UNC\\"):
        return "\\\\" + val[8:]
    if val.startswith("\\\\?\\"):
        return val[4:]
    return val


def process_instance(handle: int) -> list[int]:
    values = [ct.c_ulonglong() for _ in range(4)]
    checked(get_process_times(handle, *(ct.byref(x) for x in values)))
    return [int(checked(get_process_id(handle))), int(values[0].value)]


def current_instance() -> list[int]:
    return process_instance(SELF_PROCESS)


def read_view(process_handle: int, handle: int) -> int:
    return int(_winapi.DuplicateHandle(process_handle, handle, SELF_PROCESS, GENERIC_READ, False, 0))


def as_stream(handle: int) -> Any:
    return os.fdopen(msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY), "rb")


def fresh_read_exclusive(path: Path | str, *, return_bytes: bool = False) -> dict[str, Any]:
    """Open path strictly with GENERIC_READ and FILE_SHARE_READ ONLY (excludes write & delete)."""
    open_ns = clock()
    open_ft = filetime_100ns()
    handle = file_open(path, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING)
    with as_stream(handle) as stream:
        meta = identity_and_links(handle)
        fs_name = filesystem_name(handle)
        hsh = hashlib.sha256()
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = stream.read(1 << 20)
            if not chunk:
                break
            total += len(chunk)
            hsh.update(chunk)
            if return_bytes:
                chunks.append(chunk)
        eof_ok = stream.read(1) == b""
    close_ns = clock()
    close_ft = filetime_100ns()
    rec: dict[str, Any] = {
        "object": meta["object"],
        "n_links": meta["n_links"],
        "file_size": meta["file_size"],
        "filesystem": fs_name,
        "share_mode": FILE_SHARE_READ,
        "requested_access": GENERIC_READ,
        "size": total,
        "sha256": hsh.hexdigest(),
        "eof": eof_ok,
        "open_ns": open_ns,
        "close_ns": close_ns,
        "open_ft": open_ft,
        "close_ft": close_ft,
        "at": close_ns,
    }
    if return_bytes:
        rec["raw_bytes"] = b"".join(chunks)
    return rec


def write_new_protected(path: Path | str, data: bytes) -> tuple[int, dict[str, Any]]:
    """Create new NTFS file with FILE_SHARE_READ, flush, transition via ReOpenFile to a
    strict read-only FILE_OBJECT (WriteAccess=0, ShareRead=1, ShareWrite=0, ShareDelete=0),
    and close the sole writer FILE_OBJECT.
    """
    start_ns = clock()
    start_ft = filetime_100ns()
    writer = file_open(path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ, CREATE_NEW)
    created_ns = clock()
    created_ft = filetime_100ns()
    bridge = INVALID_HANDLE_VALUE
    try:
        meta = identity_and_links(writer)
        total = 0
        view_buf = memoryview(data)
        while total < len(data):
            chunk = bytes(view_buf[total : total + (1 << 20)])
            written = D()
            checked(write_file(writer, chunk, len(chunk), ct.byref(written), None))
            if written.value == 0:
                raise OSError("short write: 0 bytes written")
            total += int(written.value)
        checked(flush_file(writer))
        written_ns = clock()
        written_ft = filetime_100ns()
        if total != len(data):
            raise OSError(f"short write: {total} != {len(data)}")
        bridge = reopen_file(writer, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, 0)
        if bridge == INVALID_HANDLE_VALUE:
            raise ct.WinError(ct.get_last_error())
        bridge_opened_ns = clock()
        bridge_opened_ft = filetime_100ns()
    finally:
        checked(close_handle(writer))
    closed_ns = clock()
    closed_ft = filetime_100ns()

    try:
        view = reopen_file(bridge, GENERIC_READ, FILE_SHARE_READ, 0)
        if view == INVALID_HANDLE_VALUE:
            raise ct.WinError(ct.get_last_error())
        duplicated_ns = clock()
        duplicated_ft = filetime_100ns()
    finally:
        if bridge != INVALID_HANDLE_VALUE:
            checked(close_handle(bridge))
    bridge_closed_ns = clock()
    bridge_closed_ft = filetime_100ns()

    view_meta = identity_and_links(int(view))
    return int(view), {
        "writer_handle": writer,
        "view_handle": int(view),
        "created_object": meta["object"],
        "view_object": view_meta["object"],
        "n_links": view_meta["n_links"],
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "flushed": True,
        "requested_access": GENERIC_READ | GENERIC_WRITE,
        "share": FILE_SHARE_READ,
        "disposition": CREATE_NEW,
        "duplicated_access": GENERIC_READ,
        "view_share_mode": FILE_SHARE_READ,
        "handoff_mechanism": "ReOpenFile_two_step_readonly_exclusive",
        "inherit": False,
        "start_ns": start_ns,
        "created_ns": created_ns,
        "written_ns": written_ns,
        "bridge_opened_ns": bridge_opened_ns,
        "closed_ns": closed_ns,
        "duplicated_ns": duplicated_ns,
        "bridge_closed_ns": bridge_closed_ns,
        "start_ft": start_ft,
        "created_ft": created_ft,
        "written_ft": written_ft,
        "bridge_opened_ft": bridge_opened_ft,
        "closed_ft": closed_ft,
        "duplicated_ft": duplicated_ft,
        "bridge_closed_ft": bridge_closed_ft,
    }


def get_raw_env_pairs() -> dict[str, str]:
    """Read raw process environment block preserving exact Windows key casing."""
    ptr = get_env_strings()
    if not ptr:
        raise ct.WinError(ct.get_last_error())
    out: dict[str, str] = {}
    try:
        addr = int(ptr)
        while True:
            entry = ct.wstring_at(addr)
            if not entry:
                break
            addr += (len(entry.encode("utf-16-le")) // 2 + 1) * 2
            if entry.startswith("="):
                continue
            k, sep, v = entry.partition("=")
            if sep:
                out[k] = v
    finally:
        checked(free_env_strings(ptr))
    return out


def disk_free_bytes(path: Path | str) -> int:
    p = Path(path)
    while not p.exists() and p != p.parent:
        p = p.parent
    return int(shutil.disk_usage(p).free)


def _capture_create_image(event: DebugEvent, job: int, returned_handle: int) -> dict[str, Any]:
    hfile, hprocess, hthread = int(event.body.h[0]), int(event.body.h[1]), int(event.body.h[2])
    path_buf = ct.create_unicode_buffer(32768)
    length = D(32768)
    checked(query_full_image(hprocess, 0, path_buf, ct.byref(length)))
    member = B()
    checked(is_in_job(hprocess, job, ct.byref(member)))
    record: dict[str, Any] = {
        "event_instance": process_instance(hprocess),
        "returned_same_object": bool(compare_handles(hprocess, returned_handle)),
        "image_path": path_buf.value,
        "member": bool(member.value),
        "event_tid": int(event.tid),
        "event_pid": int(event.pid),
        "event_file": hfile,
        "event_process": hprocess,
        "event_thread": hthread,
        "at": clock(),
        "at_ft": filetime_100ns(),
    }
    if hfile:
        with as_stream(hfile) as stream:
            meta = identity_and_links(hfile)
            record["object"] = meta["object"]
            record["n_links"] = meta["n_links"]
            record["sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
    return record


@contextmanager
def job_scope(commit_bytes: int = STAGE1A_JOB_COMMIT_BYTES):
    if ct.sizeof(JobExtendedLimitInfo) != 144:
        raise RuntimeError(f"unexpected JobExtendedLimitInfo size: {ct.sizeof(JobExtendedLimitInfo)}")
    job = checked(create_job(None, None))
    try:
        data = JobExtendedLimitInfo()
        data.basic.flags = STAGE1A_JOB_FLAGS
        data.job_commit = int(commit_bytes)
        checked(set_job_info(job, 9, ct.byref(data), ct.sizeof(data)))
        qdata = JobExtendedLimitInfo()
        checked(query_job_info(job, 9, ct.byref(qdata), ct.sizeof(qdata), None))
        if int(qdata.basic.flags) != STAGE1A_JOB_FLAGS or int(qdata.job_commit) != int(commit_bytes):
            raise RuntimeError(
                f"job policy mismatch: flags={qdata.basic.flags:#x}, commit={qdata.job_commit}"
            )
        yield int(job), int(qdata.basic.flags), int(qdata.job_commit)
    finally:
        checked(close_handle(job))


def launch(
    argv: list[str],
    directory: Path | str,
    env: dict[str, str],
    tick: Callable[[int, dict[str, Any]], None],
    trace: dict[str, Any],
    *,
    expected_base_exe: Path | str,
    job_commit_bytes: int = STAGE1A_JOB_COMMIT_BYTES,
    timeout_s: float = 60.0,
    require_ordinary: bool = True,
) -> None:
    """Single direct CPython CreateProcessW call with no inherited handles and 512 MiB Job cap."""
    if require_ordinary:
        ordinary()
    base_exe = Path(expected_base_exe).resolve()
    if Path(argv[0]).resolve() != base_exe or ct.sizeof(H) != 8 or sys.version_info[:3] != (3, 12, 10):
        raise ValueError("requires absolute approved CPython 3.12.10 x64 base executable")

    with job_scope(job_commit_bytes) as (job, policy, commit_cap):
        c_coarse = filetime_coarse_100ns()
        c_precise = filetime_100ns()
        trace.update(
            clock="filetime_100ns",
            policy=policy,
            job_commit_limit_bytes=commit_cap,
            argv=list(argv),
            cwd=str(directory),
            environment=dict(env),
            flags=DIRECT_LAUNCH_FLAGS,
            inherit_handles=False,
            caller=current_instance(),
            caller_tid=int(get_current_tid()),
            command_line=subprocess.list2cmdline(argv),
            application=str(base_exe),
            call_filetime=c_coarse,
            call_ft_coarse=c_coarse,
            call_ft_precise=c_precise,
            call=clock(),
            loaded_dll_paths=[],
            exceptions=[],
            debug_event_pids=[],
            create_events=0,
        )
        handle, thread, child_pid, child_tid = _winapi.CreateProcess(
            str(base_exe),
            trace["command_line"],
            None,
            None,
            False,
            DIRECT_LAUNCH_FLAGS,
            env,
            str(directory),
            subprocess.STARTUPINFO(),
        )
        try:
            r_precise = filetime_100ns()
            r_coarse = filetime_coarse_100ns()
            trace.update(
                returned=clock(),
                returned_filetime=r_precise,
                returned_ft_precise=r_precise,
                returned_ft_coarse=r_coarse,
                handle=int(handle),
                child_tid=int(child_tid),
                child_pid=int(child_pid),
                returned_instance=process_instance(handle),
                caller_after=current_instance(),
                caller_tid_after=int(get_current_tid()),
            )
            try:
                checked(assign_job(job, handle))
            except OSError:
                _winapi.TerminateProcess(handle, 1)  # only this newly created suspended child
                raise
            trace["assigned"] = clock()
            trace["assigned_ft"] = filetime_100ns()
            prev_suspend = int(resume_thread(thread))
            if prev_suspend == 0xFFFFFFFF:
                raise ct.WinError(ct.get_last_error())
            trace.update(
                resume_previous_suspend_count=prev_suspend,
                suspend_count=prev_suspend,
                resumed=clock(),
                resumed_ft=filetime_100ns(),
                events=[],
            )
            stop = time.monotonic() + float(timeout_s)
            initial_break = False
            while time.monotonic() < stop:
                e = DebugEvent()
                if wait_debug_event(ct.byref(e), 5):
                    disposition = DBG_CONTINUE
                    try:
                        if int(e.pid) != int(child_pid):
                            raise RuntimeError(f"unexpected debug pid {e.pid} != {child_pid}")
                        trace["debug_event_pids"].append(int(e.pid))
                        trace["events"].append([int(e.kind), int(e.pid), int(e.tid), clock()])
                        if e.kind == 3:  # CREATE_PROCESS_DEBUG_EVENT
                            trace["create_events"] = int(trace["create_events"]) + 1
                            trace["image"] = _capture_create_image(e, job, handle)
                            trace["creation_continue"] = clock()
                            trace["creation_continue_ft"] = filetime_100ns()
                        elif e.kind == 6:  # LOAD_DLL_DEBUG_EVENT
                            dll_h = int(e.body.h[0])
                            if dll_h:
                                try:
                                    fp = final_path(dll_h)
                                    trace["loaded_dll_paths"].append(fp)
                                finally:
                                    checked(close_handle(dll_h))
                            else:
                                trace["loaded_dll_paths"].append(None)
                        elif e.kind == 5:  # EXIT_PROCESS_DEBUG_EVENT
                            trace["exit"] = [int(e.body.dw[0]), clock()]
                            trace["exit_ft"] = filetime_100ns()
                        elif e.kind == 1:  # EXCEPTION_DEBUG_EVENT
                            exc_code = int(e.body.dw[0])
                            trace["exceptions"].append({"code": exc_code, "at": clock()})
                            if exc_code == STATUS_BREAKPOINT and not initial_break:
                                initial_break = True
                            else:
                                disposition = DBG_EXCEPTION_NOT_HANDLED
                    finally:
                        checked(continue_debug_event(e.pid, e.tid, disposition))
                else:
                    err = ct.get_last_error()
                    if err != ERROR_SEM_TIMEOUT:
                        raise ct.WinError(err)

                if "exit" in trace:
                    accounting = ct.create_string_buffer(48)
                    checked(query_job_info(job, 1, accounting, len(accounting), None))
                    trace["job_total_processes"] = int(D.from_buffer(accounting, 36).value)
                    qext = JobExtendedLimitInfo()
                    checked(query_job_info(job, 9, ct.byref(qext), ct.sizeof(qext), None))
                    trace["peak_process_commit_bytes"] = int(qext.peak_process)
                    trace["peak_job_commit_bytes"] = int(qext.peak_job)
                    trace["finish_ns"] = clock()
                    trace["finish_ft"] = filetime_100ns()
                    if trace["exit"][0] != 0:
                        raise RuntimeError(f"owned child exited with code {trace['exit'][0]}")
                    return
                tick(int(handle), trace)
            raise TimeoutError(f"owned child exceeded {timeout_s}s timeout")
        finally:
            close_handle(thread)
            close_handle(handle)


def build_root_pairs(
    roots: dict[str, str],
    *,
    arm_dir: Path | None = None,
    run_root: Path | None = None,
    script_dir: Path | None = None,
    system_root: str | None = None,
    user_site: str | None = None,
) -> list[tuple[Path, str]]:
    """Return longest-prefix-first (Path, symbolic_label) normalization pairs."""
    pairs: list[tuple[Path, str]] = []
    if arm_dir is not None:
        pairs.append((arm_dir.resolve(), "@arm"))
    if run_root is not None:
        pairs.append((run_root.resolve(), "@run_root"))
    if script_dir is not None:
        pairs.append((script_dir.resolve(), "@source"))
    for label in (
        "@source",
        "@worktree",
        "@repo",
        "@model",
        "@wheelhouse",
        "@venv",
        "@q0_root",
        "@base",
        "@speed_root",
    ):
        raw = roots.get(label)
        if raw and "{unit}" not in raw:
            pairs.append((Path(raw).resolve(), label))
    if user_site:
        pairs.append((Path(user_site).resolve(), "@user_site"))
    if system_root:
        pairs.append((Path(system_root).resolve(), "@system_root"))
    dedup: dict[str, tuple[Path, str]] = {}
    for p, lbl in pairs:
        key = os.path.normcase(str(p))
        if key not in dedup:
            dedup[key] = (p, lbl)
    return sorted(dedup.values(), key=lambda x: (len(x[0].parts), len(str(x[0]))), reverse=True)


def normalize_path_str(value: str | Path, pairs: list[tuple[Path, str]]) -> str:
    """Normalize an absolute Windows path to symbolic root notation with POSIX slashes."""
    p = Path(value)
    try:
        resolved = p.resolve()
    except OSError:
        resolved = p.absolute()
    norm_res = os.path.normcase(str(resolved))
    for root, label in pairs:
        norm_root = os.path.normcase(str(root))
        if norm_res == norm_root:
            return label
        prefix = norm_root + os.sep
        if norm_res.startswith(prefix):
            rel = str(resolved)[len(str(root)) + 1 :].replace("\\", "/")
            return f"{label}/{rel}"
    return str(value).replace("\\", "/")


def sanitize_public_path(value: str | None) -> str | None:
    """N2 helper: preserve symbolic @... paths; collapse unnormalizable host paths to <external>/<basename>."""
    if value is None:
        return None
    if value.startswith("@"):
        return value
    if HOST_PATH_RE.search(value):
        bname = value.replace("\\", "/").rsplit("/", 1)[-1]
        return f"<external>/{bname}"
    return value


def check_public_hygiene(text: str, context: str = "public_artifact") -> None:
    m = HOST_PATH_RE.search(text)
    if m:
        raise ValueError(f"Host path or user token leaked into {context}: {m.group(0)!r}")
