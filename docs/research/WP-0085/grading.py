"""Judge independent synthetic truth separately from stock equivalence."""
import re
from audit import read, require, sha
from fixture import TRUTH, LABELS


def words(s):
    return re.findall("[a-z0-9]+",s.lower())


def distance(a,b):
    prior = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row = [i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,prior[j]+1,prior[j-1]+int(x!=y)))
        prior = row
    return prior[-1]


def assemble(pieces,digests):
    pages = [p for group in pieces for p in group]
    require(len(digests)==len(pieces)==4 and all(len(group)==3 for group in pieces)
            and [p["source_page"] for p in pages]==list(range(1,13)),"source coverage")
    return dict(outputs=digests,pages=pages)


def accuracy(doc):
    results = []
    truth = read(TRUTH)
    require(len(truth)==len(doc["pages"])==12,"document")
    names = {k.lower() for k in LABELS}
    for t,p in zip(truth,doc["pages"],strict=True):
        require(t["page"]==p["source_page"],"truth link")
        label = t["label"].lower()
        ref = words(" ".join(v[0] for v in t["lines"]))
        got = words(p["output"]["text"])
        matches = set(got)&names
        expected_ids = [w for w in ref if w.isdigit()]
        actual_ids = [w for w in got if w.isdigit()]
        results.append(dict(expected_ids=expected_ids,actual_ids=actual_ids,
                   ids_in_order=actual_ids==expected_ids,
                   normalized_lines=sum(" "+" ".join(words(row[0]))+" " in " "+" ".join(got)+" "
                                        for row in t["lines"]),
                   source_lines=len(t["lines"]),page=t["page"],name=label,case=t["case"],words=len(ref),
                   observed=len(got),edits=distance(ref,got),exact=ref==got,anchors=sorted(matches),
                   owned=matches=={label} and got.count(label)==2,label_count=got.count(label),
                   text_hash=sha(" ".join(got).encode())))
    edits = sum(r["edits"] for r in results)
    n = sum(r["words"] for r in results)
    return dict(pages=results,words=n,edits=edits,word_error_pct=100*edits/n,
                exact_pages=sum(r["exact"] for r in results),
                all_identified=all(r["owned"] for r in results) and
                len({r["text_hash"] for r in results})==12)
