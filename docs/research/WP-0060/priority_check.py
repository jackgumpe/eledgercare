"""Non-scored typed Win32 startup check. No CRC calls or recorder."""
import ctypes as ct
from ctypes import wintypes as wt
import json,os,subprocess,sys,threading
from pathlib import Path
legacy=ct.WinDLL("kernel32",use_last_error=True)
old=legacy.GetPriorityClass(legacy.GetCurrentProcess());err=ct.get_last_error()
k=ct.WinDLL("kernel32",use_last_error=True)
k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=wt.HANDLE
k.GetPriorityClass.argtypes=[wt.HANDLE];k.GetPriorityClass.restype=wt.DWORD
val=k.GetPriorityClass(k.GetCurrentProcess())
shell=subprocess.check_output(["pwsh","-NoProfile","-Command",f"(Get-Process -Id {os.getpid()}).PriorityClass.ToString()"],text=True).strip()
groups=subprocess.check_output(["whoami","/groups"],text=True,errors="replace")
res=dict(old=old,old_error=err,typed=val,dotnet_independent=shell,medium="S-1-16-8192" in groups and "S-1-16-12288" not in groups,python_main_thread=threading.active_count()==1,crc_calls=0,recorders=0)
Path(sys.argv[1]).write_bytes(json.dumps(res).encode())
sys.exit(int(not (val==32 and shell=="Normal" and res["medium"])))
