"""Offline acceptance controls, standard library. Use no inference or device."""
from copy import deepcopy
from pathlib import Path
from collections import Counter
import hashlib
import re
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import protocol113 as p
import fixture113 as f
import quality113 as q
import clocks113 as c
import register113 as reg
import precheck111
from audit import encode


def reject(fn,*args):
    try:
        fn(*args)
    except (RuntimeError,ValueError):
        return
    raise AssertionError("bad control accepted")


def confirm():
    assert p.SLOTS==278 and p.FIRST==22
    assert p.CASES==f.CASES==c.CASES and p.ORDER==c.ORDER
    assert p.DENSE==f.DENSE==c.DENSE and p.EXPANDED==f.EXPANDED==c.EXPANDED
    assert p.SCHEDULE[22:]==[[case,arm,None] for arm in p.ORDER for case in p.CASES]
    precheck111.confirm()
    print("Prior qualification retained. Four passes, 256 register windows and 22 admission slots.")
    print("Register identity",reg.identity())
    rasters=reg.validate(json.loads((reg.PLAN/"rasters.json").read_bytes()))
    truth=json.loads(reg.TRUTH.read_bytes())
    ids=[]
    groups=[]
    seen=set()
    for j,case in enumerate(p.CASES):
        group=[]
        for i,r in enumerate(rasters[case]):
            t=truth[3*j+i]
            assert r["page"]==t["page"]==3*j+i+1 and t["case"]==case
            assert [t["width"],t["height"]]==r["points"]
            assert t["label"] not in seen
            seen.add(t["label"])
            lines=[v[0] for v in t["lines"]]
            value="\n".join(lines)
            codes=re.findall(r"\bOrder ([0-9]{3})\b",value)
            assert len(codes)==(22 if case in p.DENSE else 1)
            ids.extend(codes)
            group.append(dict(source_page=t["page"],output=dict(text=value,spans=[])))
        groups.append(group)
    assert len(seen)==192 and len(ids)==444 and Counter(Counter(ids).values())=={1:414,2:15}
    digests=[hashlib.sha256(encode(group)).hexdigest() for group in groups]
    joined=p.assemble(groups,digests)
    stats=q.accuracy(joined,truth)
    assert (stats["exact_pages"],stats["missing_ids"],stats["extra_ids"],stats["edits"])==(192,0,0,0)
    assert stats["expected_ids"]==444 and stats["ids_in_order_pages"]==192
    changed=deepcopy(joined)
    for page in changed["pages"]:
        v=page["output"]["text"]
        numbers=re.findall(r"Order ([0-9]{3})",v)
        if len(numbers)!=len(set(numbers)):
            dup=next(k for k,count in Counter(numbers).items() if count==2)
            page["output"]["text"]=v.replace("Order "+dup,"Order 999",1)
            break
    wrong=q.accuracy(changed,truth)
    assert wrong["missing_ids"]==1 and wrong["extra_ids"]==1 and wrong["exact_pages"]==191
    reject(p.assemble,groups[::-1],digests)
    reject(reg.validate,{**rasters,"w64":rasters["w01"]})
    print("192 rasters, 444 orders, 429 codes and synthetic scoring controls checked")
    docs=[]
    for d,arm in enumerate(p.ORDER):
        t=1000*d
        ws=[dict(case=case,output=digests[j],tokens=100+j,start_ns=t+3*j+2,
                 end_ns=t+3*j+3) for j,case in enumerate(p.CASES)]
        docs.append(dict(arm=arm,windows=ws,joined=hashlib.sha256(encode(joined)).hexdigest(),
                         start_ns=t+1,end_ns=t+300))
    assert c.verify(docs)["comparisons"]["all_vs_stock"]["total"]["outcome"]=="unresolved"
    tokens=p.lengths(docs[0])
    assert p.counts(64,tokens)==dict(prompt=[64]*11,decode=[sum(range(100,164))]*11)
    bad=deepcopy(docs)
    bad[2]["windows"][-1]["output"]="1"*64
    reject(c.verify,bad)
    bad[0]["windows"]=bad[0]["windows"][:-1]
    reject(p.lengths,bad[0])
    print("First stock lengths, equal clocks and mismatched final window checked")


if __name__=="__main__":
    confirm()
