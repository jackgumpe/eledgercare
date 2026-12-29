"""Extract context-checked fragments for four archived score rankings, without inference."""
from pathlib import Path
import hashlib
import json
import sys
from tokenizers import Tokenizer
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ranks


def extract(path):
    pin = hashlib.sha256(path.read_bytes()).hexdigest()
    assert pin == ranks.TOKENIZER
    tok = Tokenizer.from_file(str(path))
    def decode(ids):
        return tok.decode(ids, skip_special_tokens=False)
    special = {i for i,t in tok.get_added_tokens_decoder().items() if t.special}
    suffixes = {}
    for text in ranks.TAILS:
        ids = tok.encode(text, add_special_tokens=False).ids
        assert decode(ids) == text and ids[-1] == 128829
        suffixes[text] = ids
    table = {}
    for page, history, ordering, _ in ranks.samples():
        if page == 4:
            continue
        before = decode(history)
        assert before.endswith(ranks.START) and before == ranks.join(history)
        rows = []
        for k in [223] + ordering[:ranks.LIMIT]:
            fragment = decode([k])
            stable = (tok.id_to_token(k) is not None and fragment and
                      '\ufffd' not in fragment and decode(history+[k]) == before+fragment)
            if stable and k not in special:
                for text, ids in suffixes.items():
                    stable = stable and decode(history+[k]+ids) == before+fragment+text
            status = 'special' if k in special else ('stable' if stable else 'uncertain')
            rows.append([k, status, fragment])
        table[str(page)] = rows
    print(json.dumps(dict(pin=pin, fragments=table, tails=suffixes),indent=1,sort_keys=True))


if __name__ == '__main__':
    extract(Path(sys.argv[1]))
