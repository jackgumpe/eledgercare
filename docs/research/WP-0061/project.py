"""Normalize saved raw ETW samples; absolute addresses and system-wide maps stay private."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json

from pefacts import image_facts


def load(p):
    return json.loads(p.read_bytes())


def bind_image(m):
    captured = (m["guid"].lower(), m["age"])
    try:
        pe=image_facts(m["path"])
    except (OSError,ValueError,IndexError):
        return "binary_unavailable",None
    identity = {k:v for k,v in pe.items() if k!="functions"}
    if (pe["size"],pe["stamp"],pe["checksum"])!=(m["image_size"],m["stamp"] & 0xffffffff,m["checksum"] & 0xffffffff):
        return "image_header_mismatch",identity
    if list(captured) not in pe["rsds"] or not captured[1]:
        return "no_matching_captured_codeview",identity
    return "exact",identity


def project(directory, row, ranges):
    w=load(directory/"worker.json")
    raw=[line.split("\t") for line in (directory/"raw.tsv").read_text("utf8").splitlines()]
    maps=load(directory/"maps.json")
    reference=load(directory/"reference-witness.json")
    trace_hash=row["trace_sha256"]
    target=defaultdict(list)
    for old in maps["target"]:
        target[(old["q"],old["cpu"],int(old["pc"],16))].append(old["leaf"])
    witness=defaultdict(list)
    for old in reference["ntdll"]:
        witness[old["q"]].append(old)
    modules=maps["modules"]
    used_images={}
    events=[]
    marker=sorted([int(x[1][-1]),int(x[2])] for x in raw if x[0]=="M")
    life=[[x[1],int(x[2]),int(x[3])] for x in raw if x[0]=="L"]
    headers=[[int(v) for v in x[1:]] for x in raw if x[0]=="H"]
    samples=[x for x in raw if x[0]=="S"]
    expected=Counter((int(q),int(cpu)) for q,cpu in reference["samples"])
    seen=Counter()
    comparison=Counter()
    mstart={kind:q for kind,op,q in life if op==1}
    mstop={kind:q for kind,op,q in life if op==2}
    for x in samples:
        _,ix,q,cpu,ver,width,length,typed,payload,target_tid,decoded_tid,decoded_pid,task,op=x
        ix,q,cpu,ver,width,length=map(int,(ix,q,cpu,ver,width,length))
        inside=all(k in mstart and k in mstop and mstart[k]<=q<=mstop[k] for k in ("process","thread"))
        if int(decoded_pid)!=w["pid"] and not (inside and int(decoded_pid)==-1):
            comparison["outside_other_pid"]+=1
            continue
        seen[(q,cpu)]+=1
        a=int(payload,16) if payload else 0
        good=bool(payload and typed and int(payload,16)==int(typed,16) and int(target_tid)==int(decoded_tid)==w["tid"])
        common=dict(ordinal=ix,q=q,cpu=cpu,version=ver,width=width,bytes=length,
                    in_lifetime=inside,source_tid_matches=(target_tid==decoded_tid),payload_equal=good,
                    high_bit=bool(a & (1<<(8*width-1))) if a and width in (4,8) else None)
        typed_pc=int(typed,16) if typed else 0
        refs=target.get((q,cpu,typed_pc),[])
        if len(refs)!=1:
            corroboration="ambiguous_or_missing_etlx"
        elif refs[0] is None:
            corroboration="no_stack"
        else:
            corroboration="agrees" if int(refs[0],16)==a else "differs"
        comparison[corroboration]+=1
        common.update(stack_comparison=corroboration,etlx_pc_match=bool(refs))
        low=0<a<=0x00007fffffffffff
        high=a>=0xffff800000000000
        hits=[]
        if good and a and (low or high):
            for m in modules:
                if low and m["pid"]!=w["pid"] or high and m["pid"] not in (0,4):
                    continue
                base=int(m["base"],16)
                if m["start"]<=q<m["end"] and base<=a<base+m["image_size"]:
                    status,pe=bind_image(m)
                    desc=dict(name=m["name"],image_size=m["image_size"],stamp=m["stamp"]&0xffffffff,
                              checksum=m["checksum"]&0xffffffff,guid=m["guid"],age=m["age"],
                              start=m["start"],end=m["end"],binding=status,local=pe)
                    token=hashlib.sha256(json.dumps(desc,sort_keys=True).encode()).hexdigest()[:24]
                    if token in used_images and used_images[token]!=desc:raise ValueError("image key collision")
                    used_images[token]=desc
                    hits.append(dict(image=token,name=m["name"],rva=a-base,status=status,
                                     pinned_crc_image=status=="exact" and pe["sha256"]==ranges["image"]["sha256"]))
        common.update(mode="user" if good and low else ("kernel" if good and high else "unknown"),
                      rva=None,module=None,identity="user_only" if good and low else "missing",
                      reason="no_unique_qualified_image",candidates=hits)
        if not payload or not a or not good:
            common.update(mode="unknown",identity="missing",reason="zero_or_missing_pc" if not a else "payload_contradiction")
        elif len(hits)==1:
            hit=hits[0]
            common.update(rva=hit["rva"],module=hit["name"].lower(),reason=hit["status"])
            if hit["status"]=="exact" and (hit["name"].lower()!="ntdll" or hit["pinned_crc_image"]):
                common["identity"]="kernel_image" if high else "exact"
            elif hit["name"].lower()=="ntdll" and not hit["pinned_crc_image"]:
                common["reason"]="ntdll_build_unqualified"
        elif len(hits)>1:
            common["reason"]="overlapping_image_lifetimes"
        prior=[r for r in witness[q] if r["name"]=="crc32_sse42_simd_" and r["caller"]=="crc32_z"]
        common["prior_crc_leaf_match"]=None
        if prior:
            common["prior_crc_leaf_match"]=len(prior)==1 and len(refs)==1 and prior[0]["rva"]==common["rva"] and common["module"]=="ntdll" and corroboration=="agrees"
        events.append(common)
    checks=dict(raw_frequency_and_type=bool(headers) and all(f==w["freq"] and ty==1 for f,ty,_,_ in headers),
                matched_lifetime=sorted(life)==sorted(row["life"]),markers=marker==row["trace_marks"],
                exact_base_count=len(events)==row["expected_count"],prior_tick_cpu_multiset=seen==expected,
                unsigned_payload=all(x["payload_equal"] for x in events),
                etlx_target_pcs=all(x["etlx_pc_match"] for x in events) and len(events)==len(maps["target"]),
                original_ordinals_unique=len({x["ordinal"] for x in events})==len(events))
    metadata={k:v for k,v in row.items() if k not in ("life","trace_marks")}
    return dict(**metadata,pid=w["pid"],tid=w["tid"],freq=w["freq"],worker_marks=w["markers"],
                trace_marks=marker,life=life,headers=headers,images=used_images,
                phases=[[p["name"],p["start"],p["end"]] for p in w["phases"] if p["calls"]],
                events=events,checks=checks,comparison=dict(comparison),
                raw_record_count=int(next(x[1] for x in raw if x[0]=="N")))
