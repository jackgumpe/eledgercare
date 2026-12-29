"""Analyze the captured IDs offline. No weights or runtime initialization."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import quality113


def conflicts(ids):
    # j is the zero-based position of the next decision. i is the position
    # of an earlier continuation of its 34-token prefix. Both are in this window.
    cache=defaultdict(list)
    for j in range(34,len(ids)):
        key=tuple(ids[j-34:j])
        for i in cache[key]:
            if i-34 >= max(0,j-1024):
                assert ids[i]!=ids[j]
                yield i,j
        cache[key].append(j)


def native_rule():
    # Isolate only the exact Python guard from the pinned source. No model imports.
    import ast
    path=HERE.parents[2]/"research/astra/sources/hf-modeling_unlimitedocr.py.txt"
    check="f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f"
    assert sha256(path.read_bytes()).hexdigest()==check
    fn,=[n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.FunctionDef)
         and n.name=="_uocr_no_repeat_ngram"]
    ns={}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),"exec"),ns)
    return ns[fn.name]


class Mask:
    def __init__(self):
        self.banned=set()

    def __setitem__(self,keys,value):
        assert value==float("-inf")
        self.banned.update(keys)


def material(evidence):
    for w in range(64):
        x=json.loads((evidence/f"output-0-{w}.json").read_bytes())
        cfg=x["kwargs"]
        assert (cfg["no_repeat_ngram_size"],cfg["ngram_window"],cfg["ngram_whitelist_token_ids"])==(35,1024,None)
        yield w+1,x["token_ids"],x["raw"]


def vocabulary(evidence,path):
    # Only used to create the offline fragment witness from the pinned tokenizer.
    from tokenizers import Tokenizer
    decoder=Tokenizer.from_file(str(path))
    parts={}
    for _,ids,raw in material(evidence):
        for v in set(ids):
            if str(v) not in parts:
                parts[str(v)]=decoder.decode([v],skip_special_tokens=False)
        assert decoder.decode(ids,skip_special_tokens=False)==raw=="".join(parts[str(t)] for t in ids)
    return dict(sha256=sha256(path.read_bytes()).hexdigest(),parts=parts)


def analyze(evidence,receipt):
    # Establish the fragment-to-text alignment from all 64 full strings again.
    assert receipt["sha256"]=="c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589"
    pieces=receipt["parts"]
    native=native_rule()
    hit=[]
    for w,ids,raw in material(evidence):
        tokens=[pieces[str(t)] for t in ids]
        assert "".join(tokens)==raw
        pairs=list(conflicts(ids))
        expected=defaultdict(set)
        for i,j in pairs:
            expected[j].add(ids[i])
        history=[]
        for j,value in enumerate(ids):
            mask=native(Mask(),history,35,1024,set()).banned
            assert mask==expected.get(j,set()) and value not in mask
            history.append(value)
        for i,j in pairs:
            assert ids[j-34:j]==ids[i-34:i] and j>=35
            before="".join(tokens[:j])
            after="".join(tokens[j:j+14])
            prefix="".join(tokens[j-34:j])
            hit.append(dict(window=w,page=3*(w-1)+before.count("<PAGE>"),earlier=i,position=j,
                            excluded_id=ids[i],excluded=tokens[i],emitted_id=ids[j],emitted=tokens[j],
                            prefix=prefix,following=after))
    return hit


def payload(evidence):
    # Content-only sensitivity check. Markup and field associations receive no credit.
    doc=json.loads((evidence/"document-0.json").read_bytes())
    truth=json.loads((HERE/"truth.json").read_bytes())
    orphan=[]
    for p in doc["pages"]:
        raw=p.pop("raw")
        assert raw.startswith("<PAGE><BLOCK>")
        parts=raw[6:].split("<BLOCK>")[1:]
        assert all(part.count("<FORK>")<=1 for part in parts)
        orphan.extend(dict(page=p["source_page"],block=part) for part in parts if "<FORK>" not in part)
        text=" ".join(part.split("<FORK>")[1] for part in parts if "<FORK>" in part)
        assert "<" not in text and ">" not in text
        p["output"]=dict(text=text,spans=[])
    score=quality113.accuracy(doc,truth)
    return dict(orphan_headers=orphan,
                metrics={k:v for k,v in score.items() if k not in ("pages","occurrences")})


def main():
    ev=HERE/"raw-evidence"
    if len(sys.argv)>1:
        assert len(sys.argv)==2
        return vocabulary(ev,Path(sys.argv[1]))
    frag=json.loads((HERE/"fragments.json").read_bytes())
    return dict(conflicts=analyze(ev,frag),payload=payload(ev))


if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True))
