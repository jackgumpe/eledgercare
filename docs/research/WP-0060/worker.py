"""One ordinary-user Windows CRC workload with raw QPC phase edges."""
import ctypes as ct
from ctypes import wintypes as wt
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

LENGTH = 2**22
N = 256
PROVIDER = "7948046e-65ce-4a62-874e-af891e412c3b"

def measure():
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    etw = ct.WinDLL("advapi32", use_last_error=True)
    ntdll = ct.WinDLL("ntdll")
    crc = ntdll.RtlComputeCrc32
    crc.argtypes = [wt.ULONG, ct.c_void_p, wt.ULONG]
    crc.restype = wt.ULONG
    def counter(fn):
        result = ct.c_longlong()
        if not fn(ct.byref(result)):
            raise ct.WinError(ct.get_last_error())
        return result.value
    def qpc():
        return counter(kernel.QueryPerformanceCounter)
    freq = counter(kernel.QueryPerformanceFrequency)
    groups = subprocess.check_output(["whoami", "/groups"], text=True, errors="replace")
    if "S-1-16-8192" not in groups or "S-1-16-12288" in groups:
        raise RuntimeError("ordinary worker integrity check failed")
    kernel.GetCurrentProcess.argtypes = []
    kernel.GetCurrentProcess.restype = wt.HANDLE
    kernel.GetPriorityClass.argtypes = [wt.HANDLE]
    kernel.GetPriorityClass.restype = wt.DWORD
    priority = kernel.GetPriorityClass(kernel.GetCurrentProcess())
    if not priority:
        raise ct.WinError(ct.get_last_error())
    if priority != 32:
        raise RuntimeError(f"priority class {priority}, expected normal (32)")
    reg = ct.c_ulonglong()
    guid = ct.create_string_buffer(uuid.UUID(PROVIDER).bytes_le, 16)
    rc = etw.EventRegister(ct.byref(guid), None, None, ct.byref(reg))
    if rc:
        raise OSError(rc, "EventRegister")
    etw.EventWriteString.argtypes = [ct.c_ulonglong, ct.c_ubyte, ct.c_ulonglong, wt.LPCWSTR]
    markers = []
    def mark(i):
        begin = qpc()
        rc = etw.EventWriteString(reg, 4, 0, "ELD060-" + str(i))
        end = qpc()
        if rc:
            raise OSError(rc, "EventWriteString")
        markers.append([i, begin, end])
    try:
        buf = ct.create_string_buffer(b"F" * LENGTH, LENGTH)
        assert threading.active_count()==1
        warm = [crc(0,buf,LENGTH) for _ in range(8)]
        mark(0);mark(1)
        phases = []
        for name in ("compute1","sleep1","compute2","sleep2"):
            count = total = 0
            start = qpc()
            if name.startswith("compute"):
                for _ in range(N):
                    total = (total + crc(0,buf,LENGTH)) & 0xffffffff
                    count += 1
            else:
                time.sleep(0.4)
            end = qpc()
            phases.append(dict(name=name,start=start,end=end,calls=count,sum=total))
        mark(2);mark(3)
    finally:
        etw.EventUnregister(reg)
    return dict(pid=os.getpid(),tid=threading.get_native_id(),freq=freq,medium=True,priority_class=priority,
                markers=markers,phases=phases,warm=warm,input_bytes=LENGTH,python=sys.version,
                crc_rva=ct.cast(crc,ct.c_void_p).value-ntdll._handle)
if __name__=="__main__":
    path=Path(sys.argv[1])
    try:result=measure()
    except BaseException as exc:
        import traceback
        frame=traceback.extract_tb(exc.__traceback__)[-1]
        result=dict(error=type(exc).__name__+": "+str(exc),line=frame.lineno,function=frame.name,
                    pid=os.getpid(),tid=threading.get_native_id())
    temp=path.with_suffix(".tmp")
    temp.write_bytes(json.dumps(result).encode())
    temp.replace(path)
    sys.exit(int("error" in result))
