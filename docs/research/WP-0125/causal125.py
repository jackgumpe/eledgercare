"""Test an isolated textual counterfactual on the two malformed returns.
Original raw evidence, parser, selected branches and official scores stay fixed.
"""
from pathlib import Path
import re
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe125 as r
from grade118 import one


def main():
    bad=[]
    for slot,(case,arm) in enumerate(r.SCHEDULE):
        out=r.read(HERE/f"evidence/output-{slot}.json")
        rows=r.read((r.OLD if case=="prior" else HERE)/"truth.json")
        for p in out["parsed"]:
            truth=rows[p["source_page"]-1]
            raw=p["raw"]
            before=one(case,truth,raw)
            if before["passed"]:
                continue
            bad.append((slot,truth["page"]))
            assert arm=="L" and before["failure"]=="malformed token"
            # Require an exact second header start for the same left coordinate.
            partial,=re.finditer(r"<BLOCK>text\[(\d+),\n(?=<BLOCK>text\[\1,)",raw)
            assert raw.count("<BLOCK>")==raw.count("<FORK>")+1==5
            after=raw[:partial.start()]+raw[partial.end():]
            # Leaving the duplicate opener but replacing LF with spaces still fails.
            spaces=raw[:partial.end()-1]+"  "+raw[partial.end():]
            assert one(case,truth,spaces)["failure"]=="malformed token"
            repaired=one(case,truth,after)
            assert repaired["passed"]
            # Retain the original LF and remove only the second duplicate opener.
            n=len(partial[0])-1
            assert raw[partial.end():partial.end()+n]==partial[0][:-1]
            keep_lf=raw[:partial.end()]+raw[partial.end()+n:]
            assert one(case,truth,keep_lf)["passed"]
            print(case,"slot",slot,"page",truth["page"],"partial",repr(partial[0]),
                  "raw fails, spaces alone fail, removing either opener passes")
            print("following edges (pt)",repaired["geometry"]["rows"][2]["delta_pt"])
    assert bad==[(9,11),(15,5)]
    print("These character deletions are diagnostic only. No modified output received credit.")


if __name__=="__main__":
    main()
