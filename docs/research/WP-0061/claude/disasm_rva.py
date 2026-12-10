"""Print dumpbin disassembly of [begin,end) RVAs with image-relative addresses only.

  python -I -B disasm_rva.py DUMPBIN DLL BEGIN END
"""
import re
import struct
import subprocess
import sys
from pathlib import Path

dumpbin, dll, begin, end = sys.argv[1], sys.argv[2], int(sys.argv[3], 0), int(sys.argv[4], 0)
data = Path(dll).read_bytes()
pe = struct.unpack_from("<I", data, 0x3C)[0]
base = struct.unpack_from("<Q", data, pe + 24 + 24)[0]
out = subprocess.run([dumpbin, "/NOLOGO", "/DISASM", "/RANGE:0x%x,0x%x" % (base + begin, base + end - 1), dll],
                     capture_output=True, text=True, check=True).stdout
for line in out.splitlines():
    m = re.match(r"^\s*([0-9A-F]{16}):\s+((?:[0-9A-F]{2} )+)\s*(.*)$", line)
    if m:
        text = re.sub(r"\b([0-9A-F]{16})\b", lambda t: "rva:%d" % (int(t.group(1), 16) - base), m.group(3))
        print(int(m.group(1), 16) - base, m.group(2).strip(), text)
