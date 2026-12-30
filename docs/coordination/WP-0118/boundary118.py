"""After the trials, inspect one abstention. Does not implement or run a successor policy."""
import base64
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import zlib

C = Path(__file__).resolve().parent
D = C.parents[1]/"research/WP-0118/evidence"
TOKENIZER = "c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589"


def load(path):
    return json.loads(path.read_bytes())


def observation():
    event, = load(D/"scores-8.json")["events"]
    j = event["position"]
    assert j==196 and event["decision"]["reason"]=="unknown_candidate"
    assert event["parts"]["227"] is None and "201" not in event["parts"]
    h = load(D/"output-8.json")["token_ids"][:j]
    assert h.count(128827)==2 and h[-1]==14 and event["decision"]["blocked"]==[223]
    for i in (6,7):
        assert h==load(D/f"output-{i}.json")["token_ids"][:j]
        comp = load(D/f"scores-{i}.json")["events"][0]
        assert comp["position"]==j
        assert all(event[k]==comp[k] for k in ("prefix","raw","repeat","page"))
    b = zlib.decompress(base64.b64decode(event["raw"]["zlib_b64"],validate=True))
    assert sha256(b).hexdigest()==event["raw"]["sha256"]
    values = struct.unpack("<129280f",b)
    first = sorted((k for k in range(len(values)) if k not in (1,223)),
                   key=lambda k:(-values[k],k))[:10]
    assert first==[343,16,14,285,260,710,288,565,227,201]
    return h,first,values,event


def extract(path):
    from tokenizers import Tokenizer
    h,first,_,_ = observation()
    assert sha256(path.read_bytes()).hexdigest()==TOKENIZER
    tokenizer = Tokenizer.from_file(str(path))
    def decode(ids):
        return tokenizer.decode(ids,skip_special_tokens=False)
    assert load(path)["decoder"]["type"]=="ByteLevel"
    assert 227 not in tokenizer.get_added_tokens_decoder()
    inputs = [14,129,227,201,223,9049,18369,3661,3351,19,8834,63,128829]
    data = dict(pin=TOKENIZER,decoder="ByteLevel",before=decode(h)[-15:],
                enc=tokenizer.encode("\u0082",add_special_tokens=False).ids,
                raw=[tokenizer.id_to_token(k) for k in [129,227]],
                pair=decode([129,227]),parts={str(k):decode([k]) for k in inputs+first},
                appended=[decode(h+extra)[len(decode(h)):] for extra in
                          ([227],[227,19],[201],[201,19,14,8834,14,8834,63,128829])])
    print(json.dumps(data,sort_keys=True,indent=2))


def check():
    _,first,values,e = observation()
    x = load(C/"byte-parts.json")
    assert x["pin"]==TOKENIZER and x["decoder"]=="ByteLevel"
    assert x["before"]=="<BLOCK>text[55," and x["parts"]["14"]==","
    assert x["raw"]==["\u00c2","\u0124"] and x["enc"]==[129,227]
    assert x["pair"]=="\u0082" and x["pair"].encode("utf8")==bytes([0xc2,0x82])
    assert x["appended"]==["\ufffd","\ufffd1","\n","\n1,999,999]<FORK>"]
    assert [x["parts"][k] for k in ("9049","18369","3661","3351")]==["131","278","56","57"]
    for i,k in enumerate(first,1):
        piece = x["parts"][str(k)]
        if i<9:
            assert piece==e["parts"][str(k)] and not piece.lstrip()[0].isdecimal()
        print(i,k,values[k],ascii(piece))
    assert first[8:]==[227,201] and x["parts"]["201"]=="\n"
    assert all((b",\x82"+bytes([n])).decode("utf8",errors="replace").startswith(",\ufffd")
               for n in range(256))
    print("All three positions and score stages agree before choice. Observed B abstention at rank 9.")
    print("Byte 82 hex at a fresh boundary cannot begin UTF-8. Rank 10 is a newline. No continuation tested.")


if __name__=="__main__":
    if len(sys.argv)==2:
        extract(Path(sys.argv[1]))
    else:
        check()
