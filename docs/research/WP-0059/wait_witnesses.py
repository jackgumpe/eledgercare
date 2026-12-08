"""Small keyed witnesses for interpretation of the three earlier switch-outs."""
import bisect
import hashlib
import json
import struct
import sys
from pathlib import Path
from kernel import validate
from operator_join import read_rows
from time_join import load,bounds

def pe_tables(raw):
    def u(fmt,at):return struct.unpack_from("<"+fmt,raw,at)
    nt=u("I",60)[0];opt=nt+24
    section=[u("IIII",opt+u("H",nt+20)[0]+40*i+8) for i in range(u("H",nt+6)[0])]
    def at(r):return next(p+r-v for _,v,n,p in section if v<=r<v+n)
    # Sorted RUNTIME_FUNCTION records on x64; keep exact containing span.
    p,n=u("II",opt+112+8*3); p=at(p)
    table=sorted((a,b) for a,b,_ in struct.iter_unpack("<III",raw[p:p+n-n%12]) if a<b)
    a,_=u("II",opt+112);f=at(a)
    nf,nn,fr,nr,ordr=u("IIIII",f+20)
    aliases={}
    for i in range(nn):
        idx=u("H",at(ordr)+2*i)[0]
        if idx>=nf:continue
        start=u("I",at(fr)+4*idx)[0]
        nz=at(u("I",at(nr)+4*i)[0])
        aliases.setdefault(start,[]).append(raw[nz:raw.index(b"\x00",nz)].decode("ascii"))
    return table,aliases

def main(out,private,kernel,trace):
    t=load(trace);v,w=bounds(t)
    ops=load(out/"operators.json.gz")["ops"]
    sites={x["id"]:x["root_candidates"] for x in read_rows(out/"operator-site-map.jsonl.gz")}
    raws=json.loads(private.read_bytes());kr=json.loads(kernel.read_bytes())
    img={}
    def tables(path):
        if path not in img:img[path]=pe_tables(Path(path).read_bytes())
        return img[path]
    aliases={}
    named=json.loads((out/"page-02-kernel.json").read_bytes())
    for event in named["events"]:
        for f in event["kernel_frames"]:
            if "symbol" in f:
                m=kr["modules"][f["image"]]
                assert validate(m["path"],m)==named["images"][f["image"]]["sha256"]
                aliases[f["symbol"]]=tables(m["path"])[1].get(f["begin"],[])
    result=[]
    for a in json.loads((out/"wait-selection.json").read_bytes())["waits"]:
        l,h=a["out_ns"],a["end_wait_ns"]
        prev=max((r for r in ops if r["end"]+w<=l),key=lambda r:r["end"])
        nxt=min((r for r in ops if h<=r["start"]+v),key=lambda r:r["start"])
        def row(r,gap):return dict(id=r["id"],ev=r["ev"],name=r["name"],source_candidates=sites.get(r["id"],[]),distance_ns=gap)
        event,=[e for e in raws["events"] if e["ns"]==l and e["kind"]=="out"]
        d,key,rva=next((d,k,r) for d,(k,r) in enumerate(event["frames"]) if k in raws["modules"])
        m=raws["modules"][key];meta=dict(guid=m["pdb"],size=m["size"],age=m["age"])
        try:
            sha=validate(m["path"],meta);qualification="CodeView matched"
        except ValueError:
            with Path(m["path"]).open("rb") as image:
                sha=hashlib.file_digest(image,"sha256").hexdigest()
            qualification="unqualified local candidate; archive CodeView absent or different"
        tab,names=tables(m["path"])
        i=bisect.bisect_right(tab,(rva,2**32))-1
        containing=tab[i] if i>=0 and rva<tab[i][1] else None
        user=dict(depth=d,module=m["name"],module_sha256=sha,guid=m["pdb"],age=m["age"],pc_rva=rva,
                  local_unwind_candidate=containing,qualification=qualification,exact_names=names.get(containing[0],[]) if containing and qualification=="CodeView matched" else [])
        result.append(dict(out_ns=l,end_ns=h,previous=row(prev,[l-prev["end"]-w,l-prev["end"]-v]),
            subsequent=row(nxt,[nxt["start"]+v-h,nxt["start"]+w-h]),first_user_frame=user))
    (out/"wait-witnesses.json").write_bytes((json.dumps(dict(kernel_export_aliases=aliases,waits=result),indent=2)+"\n").encode())

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
