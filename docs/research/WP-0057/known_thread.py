from pathlib import Path
import ctypes, json, os, sys, threading, time
from ctypes import wintypes
out = Path(sys.argv[1])
nt = ctypes.WinDLL("ntdll")
crc = nt.RtlComputeCrc32
crc.argtypes = (wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG)
crc.restype = wintypes.ULONG
data = ctypes.create_string_buffer(b"F" * (4 * 1024 * 1024))
def mark():
    return dict(qpc_ns=time.perf_counter_ns(),utc_ns=time.time_ns())
def phase(kind):
    begin=mark()
    count=0
    if kind=="cpu":
        while time.perf_counter_ns()-begin["qpc_ns"]<550000000:
            crc(0, data, len(data))
            count+=1
    else:
        time.sleep(0.40)
    return dict(kind=kind,begin=begin,end=mark(),iterations=count)
from subprocess import check_output
identity=check_output(["whoami","/groups"], text=True, errors="replace")
assert "S-1-16-8192" in identity and "S-1-16-12288" not in identity
result=dict(pid=os.getpid(),tid=threading.get_native_id(),medium_integrity=True,
            phases=[phase(k) for k in ["cpu","wait","cpu","wait"]],
            function="ntdll!RtlComputeCrc32",ntdll_base=nt._handle,
            exported_entry=ctypes.cast(crc,ctypes.c_void_p).value)
out.write_text(json.dumps(result),encoding="utf8")
