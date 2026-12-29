"""Describe the earlier candidates an especially conservative reader would refuse to skip."""
from pathlib import Path
import hashlib
import json
import sys
from tokenizers import Tokenizer
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ranks as r


def flags(path):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == r.TOKENIZER
    assert json.loads(data)['decoder']['type'] == 'ByteLevel'
    tok = Tokenizer.from_file(str(path))
    special = {i for i,t in tok.get_added_tokens_decoder().items() if t.special}
    missing, flagged = [], []
    for k in range(r.N):
        if tok.id_to_token(k) is None:
            missing.append(k)
        elif k not in special:
            t = tok.decode([k],skip_special_tokens=False)
            assert tok.decode([14,k],skip_special_tokens=False) == ','+t
            if not t or '\ufffd' in t:
                flagged.append(k)
    first = {}
    for page,h,order,_ in r.samples():
        if page == 4:
            continue
        flagged_ids = set(flagged)
        k = next(i for i in order if i in flagged_ids)
        before = tok.decode(h,skip_special_tokens=False)
        text = tok.decode([k],skip_special_tokens=False)
        assert before.endswith(r.START) and tok.decode(h+[k],skip_special_tokens=False)==before+text
        first[str(page)] = [k,text]
    return dict(pin=r.TOKENIZER,missing=missing, special=sorted(special), flagged=flagged, first=first)


if __name__=='__main__':
    print(json.dumps(flags(Path(sys.argv[1])),sort_keys=True,indent=1))
