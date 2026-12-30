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
D = R/"WP-0118"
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


def check():
    details = load(C/"details.json")["results"]
    assert len(details)==9
    total = 0
    for i in range(9):
        expected = ("w62","aligned","moved")[i//3]
        arm = "SAB"[i%3]
        out = load(E/f"output-{i}.json")
        log = load(E/f"scores-{i}.json")
        assert out["case"]==expected and log["arm"]==arm and out["stop"]=="stop"
        assert out["count"]==len(out["token_ids"])==log["calls"]-1
        if i==0:
            assert (E/"output-0.json").read_bytes()==(R/"WP-0114/evidence/output-w62.json").read_bytes()
        if i<3:
            assert out["token_ids"][:864]==load(E/"output-0.json")["token_ids"][:864]
        print(i,expected,arm,"ids",out["count"])
        edits = choices(out,log)
        report = details[i]
        assert [j for j,_,_ in edits]==report["changes"]
        total += out["count"]
        pages = out["raw"].split("<PAGE>")
        assert len(pages)==4 and pages[0]==""
        truth = load((R/"WP-0113" if i<3 else D)/"truth.json")
        k = (183,0,3)[i//3]
        for j,body in enumerate(pages[1:]):
            row = truth[k+j]
            parts = parse(body)
            text = " ".join(t for t,_ in parts)
            actual = report["pages"][j]
            assert bool(parts)==(actual["failure"] is None)
            assert (text==" ".join(t[0] for t in row["lines"]))==actual["literal"]
            assert re.findall(r"\b[0-9]+\b",text)==actual["ids"]["observed"]
            if parts:
                assert [y for _,y in parts]==[box[1] for box in actual["boxes"]]
            if i>=3 and j==1:
                top = [y for t,y in parts if t.startswith("Order 703 ")]
                ref = row["lines"][3][3]-13.6
                print("  703 top",top,"reference",ref)
                if top and actual["passed"]:
                    assert len(top)==1 and abs(top[0]-ref)<=8
    print("Nine histories independently scanned, total returned IDs",total)


if __name__=="__main__":
    check()
