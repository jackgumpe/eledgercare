"""Catalogue potential digit-start fragments, with no model calls."""
import hashlib
import json
from pathlib import Path
import re
import sys
from tokenizers import Tokenizer
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranks


def catalogue(path):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ranks.TOKENIZER
    assert json.loads(data)['decoder']['type'] == 'ByteLevel'
    tok = Tokenizer.from_file(str(path))
    special = {k for k,t in tok.get_added_tokens_decoder().items() if t.special}
    def decode(ids):
        return tok.decode(ids, skip_special_tokens=False)
    assert decode([14]) == ','
    starts = []
    missing = []
    for k in range(ranks.N):
        if tok.id_to_token(k) is None:
            missing.append(k)
            continue
        if k in special:
            continue
        text = decode([k])
        # The last ID is a complete ASCII comma at every measured boundary.
        assert decode([14,k]) == ','+text
        if re.match(r'\s*\d',text):
            starts.append([k,text])
    assert missing == list(range(ranks.N-len(missing),ranks.N))
    tails = {s:tok.encode(s,add_special_tokens=False).ids for s in ranks.TAILS}
    for page,h,_,_ in ranks.samples():
        if page == 4:
            continue
        before = decode(h)
        assert before.endswith(ranks.START) and h[-1] == 14
        for k,text in starts:
            assert decode(h+[k]) == before+text
            if '\ufffd' not in text:
                for end,ids in tails.items():
                    assert decode(h+[k]+ids) == before+text+end
    return dict(pin=ranks.TOKENIZER, checked=ranks.N, missing=len(missing),
                special=len(special), digit_starts=starts)


if __name__ == '__main__':
    print(json.dumps(catalogue(Path(sys.argv[1])),sort_keys=True,indent=1))
