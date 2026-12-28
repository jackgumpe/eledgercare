"""Compare this packet's three locally compiled images without launching a kernel."""
import json, sys, struct
from hashlib import sha256
from pathlib import Path
def sections(p):
 b=p.read_bytes()
 assert b[:6]==b'\x7fELF\x02\x01'
 off,=struct.unpack_from('<Q',b,40)
 n,idx=struct.unpack_from('<HH',b,60)
 headers=[struct.unpack_from('<IIQQQQIIQQ',b,off+64*i) for i in range(n)]
 def data(h): return b[h[4]:h[4]+h[5]]
 names=data(headers[idx])
 return {names[h[0]:].split(b'\0')[0].decode():data(h) for h in headers if h[1]!=8}

if __name__=="__main__":
    base=Path.home()/"eLedgerCare-Speed/WP-0110/chair"
    paths=[base/"check/triton",base/"origin/author/triton",base/"origin/root/triton",
           base/"clean1/triton"]
    expected=["cb4d36bf9b89750c3cb821a45d879fdfd3848cff31ee4eb79d65ee0a75571b12",
              "4e3ac8a3b5645a366af21a45661ad80efd12a1f5cb56b43b3799b784e2fc5d20",
              "c5e44673caa8ea3c6fb4ddf7701ab1569312637659acef3db286f58a8462dc8a"]
    parts=[]
    for path,ref in zip(paths,expected+expected[-1:],strict=True):
        binary,=path.rglob("_down.cubin")
        assert sha256(binary.read_bytes()).hexdigest()==ref
        ptx=binary.with_suffix(".ptx").read_text()
        print(ref,next(x.strip() for x in ptx.splitlines() if ".file" in x and "down110.py" in x))
        parts.append(sections(binary))
    for item in parts:
        diff=sorted(s for s in item.keys()|parts[-1].keys() if item.get(s)!=parts[-1].get(s))
        assert all("debug" in key for key in diff)
        print("Sections differing from last build", diff)
        assert item[".text._down"]==parts[-1][".text._down"]
    data=parts[-1][".text._down"]
    print("Identical executable bytes", len(data), sha256(data).hexdigest())
    assert (base/"clean1/new.json").read_bytes()==(base/"origin/root/code.json").read_bytes()
