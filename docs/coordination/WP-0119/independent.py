"""Second calculation from archived IDs, score bytes and raw markup. No selector or scorer imports."""
import base64
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import zlib

C = Path(__file__).resolve().parent
R = C.parents[1]/"research"
D = R/"WP-0119"
E = D/"evidence"
def load(p):
    return json.loads(p.read_bytes())


def choices(out, log):
    ids = out["token_ids"]
    events = log["events"]
    by = {e["position"]:e for e in events}
    assert len(by)==len(events)
    prev = defaultdict(list)
    follow = False
    seen, edits = [], []
    used = set()
    for j, issued in enumerate(ids+[1]):
        if j<34:
            continue
        context = tuple(ids[j-34:j])
        hits = [k for k in prev[context] if j-k<=990]
        prev[context].append(j)
        if not hits and not follow:
            continue
        e = by[j]
        seen.append(j)
        assert follow==e["follow"] and hits==e["earlier"]
        banned = {ids[k] for k in hits}
        d = e["decision"]
        assert d["blocked"]==sorted(banned)
        raw = zlib.decompress(base64.b64decode(e["raw"]["zlib_b64"],validate=True))
        assert sha256(raw).hexdigest()==e["raw"]["sha256"]
        s = struct.unpack("<129280f",raw)
        pages = ids[:j].count(128827)
        assert j<20000 and pages<=3
        order = sorted(range(len(s)),key=lambda k:(-s[k],k))
        available = [k for k in order if k!=1 or pages==3]
        legal = [k for k in available if k not in banned]
        assert (available[0],legal[0],issued)==(d["free"],d["native"],d["choice"])
        follow = issued!=legal[0]
        if follow:
            assert 223==available[0] and 223 in banned
            if log["arm"]=="A":
                assert context not in used and issued==223
                used.add(context)
            else:
                assert log["arm"]=="B" and issued in legal
                assert legal.index(issued)+1==d["rank"] and set(e["cut"])==set(legal[:d["rank"]-1])
            edits.append((j,legal[0],issued))
        print(" ",j,"earlier",hits,"free/native/out",available[0],legal[0],issued,
              "scores",s[available[0]],s[legal[0]],s[issued],"banned",sorted(banned))
    assert seen==list(by)
    return edits


def parse(raw):
    # This receipt-specific independent grammar covers only the title and text boxes observed.
    blocks = raw.split("<BLOCK>")
    assert not blocks[0]
    parts = []
    for block in blocks[1:]:
        header,mark,body = block.partition("<FORK>")
        hit = re.fullmatch(r"(?:title(?:<LEVEL\d+>)?|text)\s*\[\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\]",header)
        if not mark or not hit or not body.strip() or "<" in body or ">" in body:
            return []
        x,y,r,b = map(int,hit.groups())
        if not (0<=x<r<=999 and 0<=y<b<=999):
            return []
        parts.append((" ".join(body.split()),round(1224*y/999,3)))
    return parts


def qualify(out,trace,order):
    """Match by completed payload and character offsets, then check the exact window in ID space."""
    ids = out["token_ids"]
    words = [trace["spelling"][str(k)] for k in ids]
    if any(not v or "\ufffd" in v for v in words) or "".join(words)!=out["raw"]:
        return []
    prefix = [""]
    for w in words:
        prefix.append(prefix[-1]+w)
    pattern = re.compile(r"<FORK>\s*"+r"\s+".join(map(re.escape,order.split()))+
                         r"\s*<BLOCK>text\s*\[\s*\d+,$")
    # Restrict to native collisions at an ID boundary, even if they make later parsing fail.
    candidates = []
    for e in trace["events"]:
        j = e["position"]
        if e["decision"]["free"]!=223 or prefix[j].count("<PAGE>")!=2 or not pattern.search(prefix[j]):
            continue
        for k in range(max(j-990,34),j):
            if ids[k]==223 and tuple(ids[k-34:k])==tuple(ids[j-34:j]) and \
               prefix[k].count("<PAGE>")==1 and pattern.search(prefix[k]):
                candidates.append([k,j])
    return candidates


def check():
    data = load(C/"details.json")
    results = {q["slot"]:q for q in data["results"]}
    total = 0
    expected = [0,1]
    truth = load(D/"truth.json")
    schedule = [("aligned","S"),("moved","S"),("aligned","A"),("aligned","B"),
                ("moved","A"),("moved","B")]
    for i,(case,arm) in enumerate(schedule):
        info = data["summary"][i]
        assert (info["case"],info["arm"])==(case,arm)
        if i not in expected:
            assert info["skipped"] and i not in results
            assert not any((E/f"{key}-{i}.json").exists() for key in ("output","scores","trial","start","valid"))
            print(i,"skipped as expected")
            continue
        assert not info["skipped"]
        out = load(E/f"output-{i}.json")
        log = load(E/f"scores-{i}.json")
        assert out["case"]==case and log["arm"]==arm and out["stop"]=="stop"
        ids = out["token_ids"]
        assert out["count"]==len(ids)==log["calls"]-1
        print(i,case,arm,"ids",len(ids))
        edits = choices(out,log)
        report = results[i]
        assert [j for j,_,_ in edits]==report["changes"]
        total += len(ids)
        pages = out["raw"].split("<PAGE>")
        assert len(pages)==4 and pages[0]==""
        first = 0 if case=="aligned" else 3
        if i<2:
            order = " ".join(t[0] for t in truth[first]["lines"][1:3])
            hits = qualify(out,log,order)
            print(" gate hits",hits)
            g = data["gates"][case]
            assert (len(hits)==1)==g["eligible"]
            if len(hits)==1:
                k,j = hits[0]
                assert (k,j)==(g["earlier"],g["position"])
                expected.extend([2+2*i,3+2*i])
                assert ids[k]==223 and ids[k+1]==g["prior_id"]
        else:
            s = 0 if case=="aligned" else 1
            ref = load(E/f"output-{s}.json")
            ctrl = load(E/f"scores-{s}.json")
            assert ref["rasters"]==out["rasters"] and ref["prompt"]==out["prompt"]
            first_edit = edits[0][0] if edits else len(ids)
            assert (ids[:first_edit]==ref["token_ids"][:first_edit] and
                    (not edits and ref==out or edits and ids[first_edit]!=ref["token_ids"][first_edit]))
            for v in log["events"]:
                if v["position"]<=first_edit:
                    n, = [e for e in ctrl["events"] if e["position"]==v["position"]]
                    assert v["raw"]["sha256"]==n["raw"]["sha256"]
            for j,_,token in edits:
                if arm=="A":
                    assert token==223
                    a = [s for s in range(max(34,j-990),j)
                         if ids[s]==223 and ids[s-34:s]==ids[j-34:j]]
                    follow, = [e for e in log["events"] if e["position"]==j+1]
                    assert a and all(ids[s+1] in follow["decision"]["blocked"] for s in a)
        for j,body in enumerate(pages[1:]):
            row = truth[first+j]
            parts = parse(body)
            text = " ".join(t for t,_ in parts)
            actual = report["pages"][j]
            assert bool(parts)==(actual["failure"] is None)
            assert (text==" ".join(t[0] for t in row["lines"]))==actual["literal"]
            assert re.findall(r"\b[0-9]+\b",text)==actual["ids"]["observed"]
            if parts:
                assert [y for _,y in parts]==[box[1] for box in actual["boxes"]]
            if j==1:
                top = [y for t,y in parts if t.startswith("Order 703 ")]
                ref = round(row["lines"][3][3]-13.6,3)
                print("  703 top",top,"reference",ref)
                if actual["passed"]:
                    assert len(top)==1 and abs(top[0]-ref)<=8
    assert expected==load(E/"terminal.json")["valid"]==sorted(results)
    print(len(expected),"histories independently scanned, total returned IDs",total)


if __name__=="__main__":
    check()
