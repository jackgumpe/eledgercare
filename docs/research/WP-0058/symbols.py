"""Resolve only named PE exports whose exact start also has a containing x64 unwind entry."""
import bisect
import mmap
import struct
import uuid
from pathlib import Path


def named_ranges(path, meta):
    with Path(path).open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as b:
        def unpack(fmt, at):
            return struct.unpack_from("<" + fmt, b, at)
        nt = unpack("I", 60)[0]
        if b[nt:nt+4] != b"PE\0\0" or unpack("H", nt+4)[0] != 0x8664:
            return {}
        sections = unpack("H", nt+6)[0]
        size = unpack("H", nt+20)[0]
        opt = nt+24
        if unpack("I", opt+56)[0] != meta["size"]:
            return {}
        table = [unpack("IIII", opt+size+40*i+8) for i in range(sections)]
        def offset(rva):
            for _, va, n, raw in table:
                if va <= rva < va+n:
                    return raw+rva-va
            raise ValueError("RVA outside file")
        def directory(i):
            return unpack("II", opt+112+8*i)
        debug, n = directory(6)
        identity = False
        for i in range(n//28):
            entry = offset(debug)+28*i
            typ, _, _, raw = unpack("IIII",entry+12)
            if typ == 2 and b[raw:raw+4] == b"RSDS":
                guid = uuid.UUID(bytes_le=b[raw+4:raw+20])
                identity |= str(guid).lower() == meta["pdb"].lower() and unpack("I",raw+20)[0] == meta["age"]
        if not identity:
            return {}
        exports, ex_size = directory(0)
        pdata, pd_size = directory(3)
        if not exports or not pdata:
            return {}
        pa = offset(pdata)
        bounds = {a:z for a,z,_ in struct.iter_unpack("<III", b[pa:pa+pd_size-pd_size%12]) if a < z}
        ex = offset(exports)
        nf, nn, funcs, names, ords = unpack("IIIII",ex+20)
        funcs, names, ords = map(offset,(funcs,names,ords))
        result = {}
        for i in range(nn):
            ord_idx = unpack("H",ords+2*i)[0]
            if ord_idx >= nf:
                continue
            start = unpack("I",funcs+4*ord_idx)[0]
            if start not in bounds or exports <= start < exports+ex_size:
                continue
            off = offset(unpack("I",names+4*i)[0])
            name = b[off:b.find(b"\0",off)].decode("ascii",errors="replace")
            result.setdefault(start, (bounds[start], name))
        return result


def resolver(modules):
    tables = {}
    for key, meta in modules.items():
        try:
            values = named_ranges(meta["path"],meta)
        except (OSError, ValueError, struct.error):
            values = {}
        tables[key] = (sorted(values), values, meta["name"])
    def symbol(key, rva):
        if key not in tables:
            return "unknown", None
        starts, entries, name = tables[key]
        i = bisect.bisect_right(starts, rva)-1
        if i >= 0:
            end, label = entries[starts[i]]
            if rva < end:
                return name, label
        return name, None
    return symbol
