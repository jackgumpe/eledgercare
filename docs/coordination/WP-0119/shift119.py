"""Post-run ID analysis on exact observations. No extra model, logits or altered treatments."""
from pathlib import Path
import base64
import json
import struct
import zlib

C = Path(__file__).resolve().parent
E = C.parents[1]/"research/WP-0119/evidence"


def read(key,i):
    return json.loads((E/f"{key}-{i}.json").read_bytes())


def scores(event):
    return struct.unpack("<129280f",zlib.decompress(base64.b64decode(event["raw"]["zlib_b64"])))


def excluded(h):
    return sorted({h[k+34] for k in range(max(0,len(h)-1024),len(h)-34)
                   if h[k:k+34]==h[-34:]})


def scan():
    for control,i,b in ((0,2,3),(1,4,5)):
        out,log = read("output",i),read("scores",i)
        h = out["token_ids"]
        event,after = log["events"]
        assert event["position"]==196 and event["earlier"]==[70] and after["position"]==197
        assert h[:196]==read("output",control)["token_ids"][:196]==read("output",b)["token_ids"][:196]
        assert h[70:74]==[223,10925,14,223] and h[196]==223
        assert excluded(h[:197])==[10925] and 10925 in after["decision"]["blocked"]
        v = scores(after)
        top = max(v)
        winners = [k for k,s in enumerate(v) if s==top]
        # Neither leading score belongs to EOS. Native argmax uses the first ID on ties.
        assert 1 not in winners and winners[0]==after["decision"]["free"]
        assert h[197]==max((k for k in range(len(v)) if k not in (10925,1)),key=v.__getitem__)
        print(out["case"],"A at 197","highest",winners,top,"barred 172",v[10925],
              "emitted",log["spelling"][str(h[197])],v[h[197]])
        old = round(172*1224/999,3)
        new = round(int(log["spelling"][str(h[197])])*1224/999,3)
        ref = 212.4 if i==2 else 392.4
        print(" grid to PDF points",old,new,"signed errors",round(old-ref,3),round(new-ref,3))
        assert excluded(h[:198])==[]
        # Conditional statement about one different prefix on the aligned path only.
        if i==2:
            alternative = h[:197]+[10925]
            assert excluded(alternative)==[14]
            assert excluded(alternative+[14])==[223]
            print(" conditional after 172, barred at 198",excluded(alternative),
                  "and if comma follows, barred at 199",excluded(alternative+[14]))
        first,second = read("scores",b)["events"]
        y = read("output",b)["token_ids"]
        assert y[196:198]==[201,128828] and second["decision"]["blocked"]==[]
        assert second["decision"]["free"]==second["decision"]["native"]==128828
        assert read("scores",b)["spelling"]["201"]=="\n"
        assert read("scores",b)["spelling"]["128828"]=="<BLOCK>"
        print(" B newline rank",first["decision"]["rank"],"score",scores(first)[201],
              "next block score",scores(second)[128828],"without repeat exclusions")


if __name__=="__main__":
    scan()
