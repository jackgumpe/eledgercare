"""Read ETW session statistics and coarse host telemetry without changing sessions."""
import ctypes as ct
from ctypes import wintypes as wt
from pathlib import Path
import shutil

class Header(ct.Structure):
    _fields_=[("size",wt.ULONG),("provider",wt.ULONG),("context",ct.c_uint64),("stamp",ct.c_uint64),
              ("guid",ct.c_ubyte*16),("clock",wt.ULONG),("flags",wt.ULONG)]
class Props(ct.Structure):
    _fields_=[("header",Header)]+[(k,wt.ULONG) for k in
        "buffer_kb min_buffers max_buffers max_file_mb mode flush_s keywords age allocated free events_lost buffers_written log_buffers_lost rt_buffers_lost".split()]+[
            ("logger_thread",wt.HANDLE),("file_offset",wt.ULONG),("name_offset",wt.ULONG)]
def sessions():
    count=ct.c_ulong()
    n=256
    buffers=[ct.create_string_buffer(ct.sizeof(Props)+8192) for _ in range(n)]
    ptrs=(ct.POINTER(Props)*n)()
    for i,buf in enumerate(buffers):
        p=Props.from_buffer(buf);p.header.size=len(buf);p.name_offset=ct.sizeof(Props);p.file_offset=p.name_offset+4096
        ptrs[i]=ct.pointer(p)
    rc=ct.windll.advapi32.QueryAllTracesW(ptrs,n,ct.byref(count))
    if rc:raise OSError(rc,"QueryAllTracesW")
    result={}
    for i in range(count.value):
        p=ptrs[i].contents
        name=ct.wstring_at(ct.addressof(buffers[i])+p.name_offset)
        result[name]={k:getattr(p,k) for k in "buffer_kb min_buffers max_buffers allocated free events_lost buffers_written log_buffers_lost rt_buffers_lost mode flush_s keywords".split()}
    return result

def host(root):
    import json
    import time
    import subprocess
    power=(ct.c_ubyte*12)()
    available=ct.windll.kernel32.GetSystemPowerStatus(ct.byref(power))
    cmd=("$d=Get-CimInstance Win32_PerfRawData_PerfDisk_PhysicalDisk -Filter \"Name='_Total'\" -ErrorAction SilentlyContinue;"
         "$t=Get-CimInstance -Namespace root/wmi -Class MSAcpi_ThermalZoneTemperature -ErrorAction SilentlyContinue;"
         "@{read_bytes=$d.DiskReadBytesPersec;write_bytes=$d.DiskWriteBytesPersec;perf_counter=$d.Timestamp_PerfTime;"
         "thermal_tenths_kelvin=@($t|ForEach-Object CurrentTemperature)}|ConvertTo-Json -Compress")
    try:
        result=subprocess.run(["pwsh","-NoProfile","-Command",cmd],capture_output=True,timeout=9)
        sensors=json.loads(result.stdout)
    except (OSError,ValueError,subprocess.TimeoutExpired):
        sensors=None
    return dict(utc_ns=time.time_ns(),disk_free=shutil.disk_usage(root).free,ac_status=power[0] if available else None,
                cim=sensors,scope="host disk cumulative counters and exposed ACPI zones outside the timed worker")
