"""CPU-only audit of the pinned vocabulary, independently checking the DFA."""
import codecs
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe122 as p
from bytes119 import classify


def main(path):
    assert p.digest(path.read_bytes())==p.b.TOKENIZER
    t=p.read(path)
    assert t["decoder"]["type"]=="ByteLevel"
    added={x["id"] for x in t["added_tokens"]}
    ordinary={k:p.exact_bytes(s) for s,k in t["model"]["vocab"].items() if k not in added}
    counts=Counter()
    decoder=codecs.getincrementaldecoder("utf-8")
    for k,s in ordinary.items():
        try:
            d=decoder(errors="strict")
            d.decode(s,final=False)
            state="unknown" if d.getstate()[0] else "complete"
        except UnicodeDecodeError:
            state="impossible"
        counts[state]+=1
        assert classify(s,True)==state and classify(s,False)=="unknown"
        if state=="impossible":
            assert b"]" not in s
    assert ordinary[14]==b"," and ordinary[227]==bytes([130])
    print(len(ordinary),"ordinary",dict(sorted(counts.items())))
    print("All agree with the independent incremental decoder, no irreparable token contains ]")


if __name__=="__main__":
    assert len(sys.argv)==2 and __debug__
    main(Path(sys.argv[1]))
