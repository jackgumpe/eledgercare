"""Independent extent check for ntdll CRC symbols (eld-owner-probe, WP-0061).

Reads the on-disk PE and the GUID/age-matched PDB with this file's own parsers
(no TraceEvent, DIA or chair pefacts.py). Emits only image-relative facts.

  python -I -B symbols_check.py --dll PATH --pdb PATH [--disasm DUMPBIN] > out.json

Checks, per target symbol:
  * PDB info/DBI GUID+age vs PE CodeView RSDS; SHA-256 of both files.
  * S_PUB32 start RVA, the next/previous public symbol (adjacency only, never a length).
  * The .pdata RUNTIME_FUNCTION that begins at the start RVA, its unwind flags, and every
    other .pdata entry whose CHAININFO chain resolves to it (disjoint/cold fragments).
  * The DBI section contribution containing the start RVA (compiland-level enclosure).
  * Optional: dumpbin disassembly of [begin, end) with all direct branch targets
    classified inside / outside the extent, plus the bytes between neighbouring entries.
"""
import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
import uuid
from bisect import bisect_right
from pathlib import Path

TARGETS = ("crc32_sse42_simd_", "crc32_z", "RtlComputeCrc32")


def u(fmt, data, off):
    return struct.unpack_from("<" + fmt, data, off)


# ---------------------------------------------------------------- PE
class PE:
    def __init__(self, data):
        self.data = data
        pe = u("I", data, 0x3C)[0]
        assert data[pe:pe + 4] == b"PE\0\0"
        self.machine, nsec, self.stamp = u("HHI", data, pe + 4)
        optsz = u("H", data, pe + 20)[0]
        opt = pe + 24
        assert u("H", data, opt)[0] == 0x20B, "PE32+ expected"
        self.image_base = u("Q", data, opt + 24)[0]
        self.size = u("I", data, opt + 56)[0]
        self.checksum = u("I", data, opt + 64)[0]
        self.dirs = [u("II", data, opt + 112 + 8 * i) for i in range(16)]
        self.sections = []
        for i in range(nsec):
            o = opt + optsz + 40 * i
            name = data[o:o + 8].rstrip(b"\0").decode("ascii", "replace")
            vsize, va, rawsize, rawptr = u("IIII", data, o + 8)
            ch = u("I", data, o + 36)[0]
            self.sections.append((name, va, vsize, rawptr, rawsize, ch))

    def off(self, rva):
        for _, va, vs, rp, rs, _ in self.sections:
            if va <= rva < va + max(vs, rs):
                if rva - va >= rs:
                    return None
                return rp + rva - va
        return None

    def bytes_at(self, rva, n):
        o = self.off(rva)
        return self.data[o:o + n]

    def section_of(self, rva):
        for s in self.sections:
            if s[1] <= rva < s[1] + s[2]:
                return s
        return None

    def rsds(self):
        rva, n = self.dirs[6]
        out = []
        for i in range(n // 28):
            o = self.off(rva) + 28 * i
            typ, length, _, ptr = u("IIII", self.data, o + 12)
            if typ == 2 and self.data[ptr:ptr + 4] == b"RSDS":
                g = str(uuid.UUID(bytes_le=self.data[ptr + 4:ptr + 20]))
                out.append([g, u("I", self.data, ptr + 20)[0]])
        return out

    def pdata(self):
        rva, n = self.dirs[3]
        o = self.off(rva)
        return [u("III", self.data, o + 12 * i) for i in range(n // 12)]

    def unwind(self, unwind_rva):
        """Return (version, flags, chained RUNTIME_FUNCTION or None)."""
        b = self.bytes_at(unwind_rva & ~0, 4)
        ver, flags = b[0] & 7, b[0] >> 3
        ncodes = b[2]
        chained = None
        if flags & 0x4:  # UNW_FLAG_CHAININFO
            o = self.off(unwind_rva) + 4 + 2 * ((ncodes + 1) & ~1)
            chained = u("III", self.data, o)
        return ver, flags, chained


# ---------------------------------------------------------------- PDB (MSF 7.0)
class PDB:
    MAGIC = b"Microsoft C/C++ MSF 7.00\r\n\x1aDS\0\0\0"

    def __init__(self, data):
        assert data[:32] == self.MAGIC
        self.data = data
        bs, _, nblocks, ndir, _, bmap = u("IIIIII", data, 32)
        self.bs = bs
        ndb = (ndir + bs - 1) // bs
        dblocks = u("%dI" % ndb, data, bmap * bs)
        directory = b"".join(data[b * bs:(b + 1) * bs] for b in dblocks)[:ndir]
        nstreams = u("I", directory, 0)[0]
        sizes = u("%dI" % nstreams, directory, 4)
        pos = 4 + 4 * nstreams
        self.streams = []
        for s in sizes:
            if s == 0xFFFFFFFF:
                self.streams.append((0, []))
                continue
            nb = (s + bs - 1) // bs
            self.streams.append((s, u("%dI" % nb, directory, pos)))
            pos += 4 * nb

    def stream(self, i):
        size, blocks = self.streams[i]
        return b"".join(self.data[b * self.bs:(b + 1) * self.bs] for b in blocks)[:size]

    def info(self):
        s = self.stream(1)
        ver, sig, age = u("III", s, 0)
        return dict(version=ver, age=age, guid=str(uuid.UUID(bytes_le=s[12:28])))

    def dbi(self):
        s = self.stream(3)
        (vsig, vhdr, age, gsi, build, psi, dllver, symrec, rbld, modsz, scsz, smsz, srcsz,
         tsmsz, mfc, dbgsz, ecsz, flags, machine) = u("iIIHHHHHHiiiiiIiiHH", s, 0)
        hdr = 64
        mods = []
        p = hdr
        end = hdr + modsz
        while p < end:
            sc_sect = u("H", s, p + 4)[0]
            q = p + 64
            name_end = s.index(b"\0", q)
            mname = s[q:name_end].decode("latin1")
            q = name_end + 1
            obj_end = s.index(b"\0", q)
            oname = s[q:obj_end].decode("latin1")
            q = obj_end + 1
            mods.append((mname, oname))
            p = (q + 3) & ~3
        contribs = []
        p = hdr + modsz
        ver = u("I", s, p)[0]
        esz = 32 if ver == 0xEFFE0000 + 20140516 else 28
        q = p + 4
        while q + esz <= p + scsz:
            sec, _, off, size, ch, mod = u("HHiiIH", s, q)
            contribs.append((sec, off, size, ch, mod))
            q += esz
        return dict(age=age, symrec=symrec, machine=machine, mods=mods, contribs=contribs,
                    contrib_version=ver)

    def publics(self, symrec):
        s = self.stream(symrec)
        p = 0
        out = []
        while p + 4 <= len(s):
            ln, kind = u("HH", s, p)
            if ln < 2:
                break
            if kind == 0x110E:  # S_PUB32
                flags, off, seg = u("IIH", s, p + 4)
                e = s.index(b"\0", p + 14)
                out.append((seg, off, flags, s[p + 14:e].decode("latin1")))
            p += 2 + ln
        return out


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


BR = re.compile(r"^\s*([0-9A-F]{16}):\s+(?:[0-9A-F]{2} )+\s*(\w+)(?:\s+(.*))?$")


def disasm(dumpbin, dll, pe, begin, end, names=None):
    names = names or {}
    lo, hi = pe.image_base + begin, pe.image_base + end
    out = subprocess.run([dumpbin, "/NOLOGO", "/DISASM", "/RANGE:0x%x,0x%x" % (lo, hi - 1), dll],
                         capture_output=True, text=True, check=True).stdout
    ins = []
    for line in out.splitlines():
        m = BR.match(line)
        if m:
            ins.append((int(m.group(1), 16) - pe.image_base, m.group(2), (m.group(3) or "").strip()))
    targets = []
    for rva, mnem, ops in ins:
        if mnem.startswith("j") or mnem == "call":
            t = re.match(r"^([0-9A-F]{16})", ops)
            if t:
                tr = int(t.group(1), 16) - pe.image_base
                targets.append(dict(at=rva, op=mnem, target=tr, inside=begin <= tr < end))
            elif ops in names:  # dumpbin printed a public name (PDB beside the DLL)
                tr = names[ops]
                targets.append(dict(at=rva, op=mnem, target=tr, symbol=ops, inside=begin <= tr < end))
            else:
                targets.append(dict(at=rva, op=mnem, target=None, operand_kind="indirect"))
    return dict(instructions=len(ins), first=ins[0][:2] if ins else None,
                last=ins[-1][:2] if ins else None,
                last_text=re.sub(r"\b([0-9A-F]{16})\b", lambda t: "rva:%d" % (int(t.group(1), 16) - pe.image_base),
                                 ins[-1][2]) if ins else None,
                branches=targets,
                returns=sum(1 for _, m, _ in ins if m == "ret"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dll", required=True)
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--disasm")
    a = ap.parse_args()
    pe = PE(Path(a.dll).read_bytes())
    pdb = PDB(Path(a.pdb).read_bytes())
    info, dbi = pdb.info(), pdb.dbi()
    secs = pe.sections
    pubs = sorted((secs[seg - 1][1] + off, name, flags) for seg, off, flags, name in pdb.publics(dbi["symrec"])
                  if 1 <= seg <= len(secs))
    starts = [p[0] for p in pubs]
    names = {}
    for r, n, _ in pubs:
        names.setdefault(n, r)
    pdata = pe.pdata()
    begins = {b: (b, e, w) for b, e, w in pdata}

    def chain_root(entry, depth=0):
        ver, flags, chained = pe.unwind(entry[2])
        if chained is None or depth > 32:
            return entry
        return chain_root(chained, depth + 1)

    roots = {}
    for ent in pdata:
        roots.setdefault(chain_root(ent)[0], []).append(ent)
    contrib_rva = sorted((secs[sec - 1][1] + off, size, mod) for sec, off, size, ch, mod in dbi["contribs"]
                         if 1 <= sec <= len(secs))
    crva = [c[0] for c in contrib_rva]
    result = dict(
        pe=dict(sha256=sha(a.dll), size=pe.size, stamp=pe.stamp, checksum=pe.checksum, machine=pe.machine,
                rsds=pe.rsds(), pdata_entries=len(pdata)),
        pdb=dict(sha256=sha(a.pdb), info=info, dbi_age=dbi["age"], dbi_machine=dbi["machine"],
                 publics=len(pubs), modules=len(dbi["mods"]), contributions=len(dbi["contribs"]),
                 contribution_version=dbi["contrib_version"]),
        match=dict(guid=[info["guid"], info["age"]] in pe.rsds() or [info["guid"], dbi["age"]] in pe.rsds()),
        targets={})
    pdata_sorted = sorted(pdata)
    pbeg = [p[0] for p in pdata_sorted]
    for name in TARGETS:
        hits = [p for p in pubs if p[1] == name]
        rec = dict(publics=[[r, f] for r, _, f in hits])
        if len(hits) == 1:
            r = hits[0][0]
            i = starts.index(r)
            same = [p[1] for p in pubs if p[0] == r]
            rec["aliases_at_start"] = same
            rec["prev_public"] = [pubs[i - 1][0], pubs[i - 1][1]] if i else None
            j = bisect_right(starts, r)
            rec["next_public"] = [pubs[j][0], pubs[j][1]] if j < len(pubs) else None
            ent = begins.get(r)
            rec["pdata"] = list(ent[:2]) if ent else None
            if ent:
                ver, flags, chained = pe.unwind(ent[2])
                rec["unwind"] = dict(version=ver, flags=flags, chained=chained is not None)
                rec["chained_fragments"] = sorted([e[0], e[1]] for e in roots.get(r, []) if e[0] != r)
                k = pbeg.index(r)
                rec["prev_pdata"] = list(pdata_sorted[k - 1][:2])
                rec["next_pdata"] = list(pdata_sorted[k + 1][:2])
                # bytes between the previous entry end and this begin, and this end and next begin
                pg = pe.bytes_at(pdata_sorted[k - 1][1], r - pdata_sorted[k - 1][1])
                ng = pe.bytes_at(ent[1], pdata_sorted[k + 1][0] - ent[1])
                rec["gap_before"] = dict(bytes=len(pg), distinct=sorted(set(pg)))
                rec["gap_after"] = dict(bytes=len(ng), distinct=sorted(set(ng)))
                # any pdata entry overlapping the extent other than itself
                rec["overlapping_pdata"] = [list(e[:2]) for e in pdata if e[0] < ent[1] and r < e[1] and e[0] != r]
                rec["publics_inside"] = [[p[0], p[1]] for p in pubs if r < p[0] < ent[1]]
            else:
                k = bisect_right(pbeg, r) - 1
                rec["enclosing_pdata"] = list(pdata_sorted[k][:2]) if k >= 0 and pdata_sorted[k][0] <= r < pdata_sorted[k][1] else None
                raw = pe.bytes_at(r, 16)
                rec["first_bytes_hex"] = raw.hex()
                if raw[0] == 0xE9:
                    rec["jmp_rel32_target"] = r + 5 + struct.unpack_from("<i", raw, 1)[0]
                elif raw[:2] == b"\x48\xff" or raw[:2] == b"\xff\x25":
                    rec["indirect_jump"] = True
            c = bisect_right(crva, r) - 1
            if c >= 0 and contrib_rva[c][0] <= r < contrib_rva[c][0] + contrib_rva[c][1]:
                cs, cz, cm = contrib_rva[c]
                rec["section_contribution"] = dict(begin=cs, end=cs + cz, module_index=cm,
                                                   module=Path(dbi["mods"][cm][0].replace("\\", "/")).name if cm < len(dbi["mods"]) else None,
                                                   publics_inside=[[p[0], p[1]] for p in pubs if cs <= p[0] < cs + cz])
            sec = pe.section_of(r)
            rec["section"] = sec[0] if sec else None
            if a.disasm and rec.get("pdata"):
                rec["disasm"] = disasm(a.disasm, a.dll, pe, *rec["pdata"], names=names)
        result["targets"][name] = rec

    def contribution(r):
        c = bisect_right(crva, r) - 1
        if c >= 0 and contrib_rva[c][0] <= r < contrib_rva[c][0] + contrib_rva[c][1]:
            cs, cz, cm = contrib_rva[c]
            return dict(begin=cs, end=cs + cz, module=Path(dbi["mods"][cm][0].replace("\\", "/")).name)
        return None

    def leaf_extent(start):
        """Linear disassembly from start to the first int3 after ret/jmp; reject if a branch leaves."""
        d = disasm(a.disasm, a.dll, pe, start, start + 96, names=names)
        out = subprocess.run([a.disasm, "/NOLOGO", "/DISASM", "/RANGE:0x%x,0x%x" % (pe.image_base + start, pe.image_base + start + 95), a.dll],
                             capture_output=True, text=True, check=True).stdout
        ins = [(int(m.group(1), 16) - pe.image_base, m.group(2)) for m in map(BR.match, out.splitlines()) if m]
        end = None
        for (r0, m0), (r1, m1) in zip(ins, ins[1:]):
            if m0 in ("ret", "jmp") and m1 == "int":
                end = r1
                break
        br = [b for b in d["branches"] if b.get("target") is not None and start <= b["at"] < (end or start)]
        return dict(begin=start, end=end, terminal=[m for r, m in ins if r < (end or start)][-1:],
                    branches=[dict(op=b["op"], target=b["target"], symbol=b.get("symbol"),
                                   inside=start <= b["target"] < end) for b in br],
                    pdata=[list(e[:2]) for e in pdata if e[0] <= start < e[1]],
                    publics_at=[p[1] for p in pubs if p[0] == start], contribution=contribution(start))

    # Where does the export jump land?
    t = result["targets"]["RtlComputeCrc32"].get("jmp_rel32_target")
    if t is not None:
        result["targets"]["RtlComputeCrc32"]["jmp_lands_on"] = [p[1] for p in pubs if p[0] == t]
        result["targets"]["RtlComputeCrc32"]["jmp_target_pdata"] = list(begins[t][:2]) if t in begins else None
    if a.disasm:
        z = result["targets"]["crc32_z"]["pdata"][1]
        gap = pe.bytes_at(z, result["targets"]["crc32_sse42_simd_"]["pdata"][0] - z)
        helper = z + next(i for i, b in enumerate(gap) if b != 0xCC)
        avx = names["crc32_avx512_simd_"]
        result["unnamed_and_neighbour_code"] = dict(
            export_jump_target=leaf_extent(t) if t is not None else None,
            crc32_z_callee_in_gap=leaf_extent(helper),
            crc32_avx512_simd_=dict(begin=avx, pdata=list(begins[avx][:2]) if avx in begins else None,
                                    contribution=contribution(avx)))
    json.dump(result, sys.stdout, indent=1, default=list)


if __name__ == "__main__":
    main()
