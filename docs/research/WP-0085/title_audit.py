"""Secondary, post-observation title audit. Never changes primary timing or qualification."""
import ast
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import series
from audit import encode,read,require,sha
from formats import BLOCK,native_page
from grading import accuracy,assemble
from fixture import TRUTH

TELEMETRY = "6b9e6d942673278e160d083bf3b63cd67d20fafb13ca12e1bdf84094129d51fe"
FORMAT = "b832a7ee452f807a01a4acaa4d63fed927241f73b75fc1a47c7ae830ce28c0a6"


def load_rule():
    # Extract the earlier sensitivity rule without executing the old engine.
    src = (HERE.parent/"WP-0016/engine/g0_telemetry.py").read_bytes()
    fmt = (HERE.parent/"WP-0015/astra/formats.py").read_bytes()
    require(sha(src)==TELEMETRY and sha(fmt)==FORMAT,"historical rule")
    candidates = [n for n in ast.parse(src).body if isinstance(n,ast.Assign)
                  and getattr(n.targets[0],"id",None)=="TITLE_LEVEL_RE"]
    node, = candidates
    return re.compile(ast.literal_eval(node.value.args[0]))


def decode(raw,points,rule):
    require(raw.startswith("<PAGE>") and raw.count("<PAGE>")==1,"page structure")
    body = raw[6:]
    adapted,count = rule.subn(r"\1",body)
    labels = list(BLOCK.finditer(adapted))
    require(len(labels)==body.count("<BLOCK>")==body.count("<FORK>")>0,"malformed token")
    require(labels[0].start()==0 and all(0<=int(m[2])<int(m[4])<=999 and
            0<=int(m[3])<int(m[5])<=999 for m in labels),"bounding box")
    clean = native_page("<PAGE>"+adapted,points)
    literal = " ".join(BLOCK.sub(" ",adapted).split())
    require(literal==" ".join(clean["text"].split()),"literal transcription")
    return clean,count,len(labels),literal


def test(rule):
    x = "<PAGE><BLOCK>title<LEVEL1>[1,2,30,40]<FORK>Case 334"
    for candidate in (x,x.replace("LEVEL1","LEVEL2"),x.replace("<LEVEL1>","")):
        require(decode(candidate,[612,792],rule)[-1]=="Case 334","body digits")
    for bad in (x.replace("LEVEL1","LEVELX"),x.replace(",30",""),x.replace("30","1001"),
                x+"<FORK>",x.replace("1,2,30","31,2,30")):
        try:
            decode(bad,[612,792],rule)
        except RuntimeError:
            continue
        raise AssertionError("invalid header passed")


def audit(folder,count=16):
    rule = load_rule()
    test(rule)
    truth = read(TRUTH)
    results = []
    for j in range(count):
        literal_ok = boxes = titles = 0
        pieces,digests = [],[]
        for w in range(4):
            slot = 4*j+w+1
            row = read(folder/f"output-{slot}.json")
            require(row["raw"]==read(folder/f"raw-{slot}.json")["raw"],"raw linkage")
            digests.append(sha(encode(row)))
            group = []
            empty,*texts = row["raw"].split("<PAGE>")
            require(not empty and len(texts)==3,"structure")
            for k,text in enumerate(texts):
                p = 3*w+k
                source = row["rasters"][k]
                require(source["page"]==truth[p]["page"]==p+1,"page link")
                out,title,blocks,literal = decode("<PAGE>"+text,source["points"],rule)
                literal_ok += int(literal==" ".join(z[0] for z in truth[p]["lines"]))
                titles += title
                boxes += blocks
                group.append(dict(source_page=p+1,output=out))
            pieces.append(group)
        quality = accuracy(assemble(pieces,digests))
        results.append(dict(quality=quality,titles=titles,blocks=boxes,matching_case_and_punctuation=literal_ok))
    require(all(r==results[0] for r in results),"inconsistent repetitions")
    return dict(rule=TELEMETRY,format=FORMAT,documents=count,**results[0])


if __name__=="__main__":
    print(json.dumps(audit(HERE/"evidence"),indent=2))
