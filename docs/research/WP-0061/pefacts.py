"""Identify an on-disk PE image using its own COFF, optional, CodeView and unwind records."""
from functools import lru_cache
from pathlib import Path
from struct import unpack_from, iter_unpack
import hashlib
import uuid


@lru_cache(maxsize=None)
def image_facts(path):
    data = Path(path).read_bytes()
    def field(fmt, offset):
        return unpack_from("<" + fmt, data, offset)
    pe = field("I", 60)[0]
    if data[pe:pe+4] != b"PE\0\0":
        raise ValueError("missing PE header")
    machine, count, stamp = field("HHI", pe+4)
    opt = pe+24
    magic = field("H",opt)[0]
    if magic not in (0x10b,0x20b):
        raise ValueError("unknown optional header")
    opt_size = field("H", pe+20)[0]
    sections = [field("IIII", opt+opt_size+40*i+8) for i in range(count)]
    def offset(rva):
        for _, va, length, raw in sections:
            if va <= rva < va+length:
                return raw+rva-va
        raise ValueError("RVA has no backing bytes")
    def directory(i):
        return field("II",opt+(112 if magic==0x20b else 96)+8*i)
    debug, debug_bytes = directory(6)
    identities = []
    for i in range(debug_bytes//28):
        typ,length,_,start = field("IIII", offset(debug)+28*i+12)
        if typ == 2 and length >= 24 and data[start:start+4] == b"RSDS":
            identities.append([str(uuid.UUID(bytes_le=data[start+4:start+20])),field("I",start+20)[0]])
    result = dict(size=field("I",opt+56)[0],stamp=stamp,checksum=field("I",opt+64)[0],
                  rsds=identities,machine=machine,sha256=hashlib.sha256(data).hexdigest())
    if Path(path).name.lower()=="ntdll.dll" and machine==0x8664:
        pdata,n = directory(3)
        start = offset(pdata)
        result["functions"] = list(iter_unpack("<III",data[start:start+n-n%12]))
    return result
