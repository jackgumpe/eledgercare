"""Verify recorded kernel image bindings and bound any named frames to image bytes."""
import bisect
import hashlib
import json
import struct
import sys
import uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"WP-0058"))
from symbols import named_ranges

def validate(path,meta):
    raw=Path(path).read_bytes()
    def u(fmt,at):return struct.unpack_from("<"+fmt,raw,at)
    nt=u("I",60)[0];opt=nt+24
    if raw[nt:nt+4]!=b"PE\0\0" or u("I",opt+56)[0]!=meta["size"]:raise ValueError("image size/signature")
    sect=[u("IIII",opt+u("H",nt+20)[0]+40*i+8) for i in range(u("H",nt+6)[0])]
    def offset(r):
        return next(raw0+r-va for _,va,n,raw0 in sect if va<=r<va+n)
    d,n=u("II",opt+112+6*8)
    for at in range(offset(d),offset(d)+n,28):
        if u("I",at+12)[0]!=2:continue
        p=u("I",at+24)[0]
        if raw[p:p+4]==b"RSDS" and str(uuid.UUID(bytes_le=raw[p+4:p+20])).lower()==meta["guid"].lower() and u("I",p+20)[0]==meta["age"]:
            return hashlib.sha256(raw).hexdigest()
    raise ValueError("CodeView mismatch")

def convert(private,out):
    src=json.loads(private.read_bytes())
    images={};tables={};obs=[]
    for k,m in src["modules"].items():
        record={z:m[z] for z in ("guid","size","age","name")}
        try:
            record["sha256"]=validate(m["path"],m)
            tab=named_ranges(m["path"],dict(size=m["size"],pdb=m["guid"],age=m["age"]))
            tables[k]=(sorted(tab),tab)
        except (OSError,ValueError,StopIteration,struct.error) as exc:
            record["verification_missing"]=type(exc).__name__
        images[k]=record
    for ev in src["events"]:
        frames=[]
        for f in ev["frames"]:
            depth,k,rva=f
            row=dict(depth=depth,image=k,rva=rva)
            if k in tables:
                starts,tab=tables[k];i=bisect.bisect_right(starts,rva)-1
                if i>=0:
                    lo=starts[i];hi,sym=tab[lo]
                    if rva<hi:row.update(symbol=sym,begin=lo,end=hi)
            frames.append(row)
        obs.append(dict(event_index=ev["index"],ns=ev["ns"],kind=ev["kind"],kernel_frames=frames))
    # Ready events interrupt arbitrary kernel contexts. Publish only the common
    # root-of-observation prefix for the three page readies; redact deeper tails.
    ready=[e for e in obs if e["kind"]=="target ready DPC kernel prefix"]
    if len(ready)>1:
        size=0
        for frames in zip(*(e["kernel_frames"] for e in ready)):
            if any(frame!=frames[0] for frame in frames):
                break
            size+=1
        for e in ready:
            e["withheld_noncommon_frames"]=len(e["kernel_frames"])-size
            e["kernel_frames"]=e["kernel_frames"][:size]
    out.write_bytes((json.dumps(dict(images=images,events=obs,event_types_checked=src["schema"],worker_event_kinds=src["worker_events"]),indent=2)+"\n").encode())

if __name__=="__main__":convert(*map(Path,sys.argv[1:]))
