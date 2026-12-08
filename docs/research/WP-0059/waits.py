"""Select three long waits on the archived worker and report only their filtered evidence."""
import collections
import hashlib
import json
import sys
from pathlib import Path
from intervals import Partition,scheduler
from time_join import bounds,load


def select(t):
    eta=bounds(t)
    lo=min(g["start"] for g in t["gpu"])+104154+eta[1]
    hi=max(g["end"] for g in t["gpu"])-10646+eta[0]
    changes=sorted((r for r in t["events"] if r[1]!="sample"),key=lambda r:r[0])
    pieces=Partition(scheduler(changes,(lo,hi)))
    scopes=[r for r in t["scopes"] if (r["pid"],r["tid"])==(9300,20168)]
    apis=[r for r in t["api"] if (r["pid"],r["tid"])==(9300,20168)]
    result=[]
    for l,h,state in pieces.cut(lo,hi):
        if state!="waiting" or h-l<5_000_000:
            continue
        possible=[a for a in apis if a["start"]+eta[0]<h and a["end"]+eta[1]>l]
        covers=sorted((s for s in scopes if s["start"]+eta[1]<=l and h<=s["end"]+eta[0]),key=lambda s:s["end"]-s["start"])
        inc=next((r for r in changes if r[0]>=h and r[1]=="switch" and r[2]),None)
        result.append(dict(out_ns=l,end_wait_ns=h,duration_ns=h-l,next_in_ns=inc[0] if inc else None,
                           full_enclosing_native=[s["name"] for s in covers],possible_api=[a["name"] for a in possible]))
    return dict(pid=9300,tid=20168,min_ns=min(r["out_ns"] for r in result),max_ns=max(r["next_in_ns"] for r in result),waits=result)


def describe(request,private):
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"WP-0058"))
    from symbols import named_ranges
    import bisect
    maps={};records=[];digests={}
    for k,m in private["modules"].items():
        try: ranges=named_ranges(m["path"],m)
        except (OSError,ValueError): ranges={}
        maps[k]=(sorted(ranges),ranges,m)
    for wait in request["waits"]:
        evs=[e for e in private["events"] if wait["out_ns"]<=e["ns"]<=wait["next_in_ns"]]
        packed=[]
        for e in evs:
            # Unrelated process stacks are never collected by the decoder.
            frames=[];modules=collections.Counter()
            for depth,(k,rva) in enumerate(e["frames"]):
                if k not in maps:modules["unresolved"]+=1;continue
                starts,ranges,m=maps[k];name=m["name"];modules[name]+=1
                i=bisect.bisect_right(starts,rva)-1
                if i<0:continue
                start=starts[i];end,label=ranges[start]
                if rva<end:
                    if k not in digests:
                        with Path(m["path"]).open("rb") as f:digests[k]=hashlib.file_digest(f,"sha256").hexdigest()
                    frames.append(dict(depth=depth,module=name,symbol=label,rva=rva,begin=start,end=end,
                                       module_sha256=digests[k],codeview_guid=m["pdb"],age=m["age"]))
            packed.append(dict(**{k:v for k,v in e.items() if k!="frames"},frame_count=len(e["frames"]),modules=modules,verified=frames))
        assert any(e["kind"]=="out" and e["ns"]==wait["out_ns"] for e in packed)
        records.append(dict(**wait,events=packed))
    return dict(events_lost=private["event_loss"],qpc_hz=private["frequency"],waits=records)


if __name__=="__main__":
    op,source,out=sys.argv[1:4]
    result=select(load(Path(source))) if op=="select" else describe(json.loads(Path(source).read_bytes()),json.loads(Path(sys.argv[4]).read_bytes()))
    Path(out).write_bytes((json.dumps(result,indent=2)+"\n").encode())
