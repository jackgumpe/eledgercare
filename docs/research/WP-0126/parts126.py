"""Extract only encountered spellings for the offline narrow check. CPU only."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe126 as p
from tokenizers import Tokenizer


def main(tokenizer):
    assert p.digest(tokenizer.read_bytes())==p.p.b.TOKENIZER
    obj=Tokenizer.from_file(str(tokenizer))
    records={}
    known=set(obj.get_added_tokens_decoder())
    safe={128827,128828,128829}
    def include(k):
        if k not in records:
            s=obj.id_to_token(k)
            t=obj.decode([k],skip_special_tokens=False)
            part=t if s and t and "\ufffd" not in t and k not in known-safe else None
            records[k]=dict(part=part,raw=s if k not in known else None)
    for k in (19,14,8834,63,128829,223):
        include(k)
    for i in range(p.SLOTS):
        trace=p.read(HERE/f"evidence/scores-{i}.json")
        for q in trace["discarded"]+[trace]:
            events=q["events"].copy()
            if q["alert"] and q["alert"]["candidate"]:
                events.append(q["alert"]["candidate"])
            for event in q["events"]:
                events.extend(event.get("comparison",{}).values())
            for e in events:
                for k in {*e["parts"],*e["spellings"]}:
                    include(int(k))
                include(e["decision"]["choice"])
                h=q.get("ids",p.read(HERE/f"evidence/output-{i}.json")["token_ids"])
                for k in h[e["position"]:e["position"]+2]:
                    include(k)
                if e["displaced"]:
                    include(e["decision"]["free"])
    print(json.dumps(records,indent=2,sort_keys=True,ensure_ascii=True))


if __name__=="__main__":
    assert len(sys.argv)==2 and __debug__
    main(Path(sys.argv[1]))
