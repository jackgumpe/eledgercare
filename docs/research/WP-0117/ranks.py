"""Check score ordering and native context on a fixed, documented set. No model imports."""
import ast
import base64
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import zlib

HERE = Path(__file__).resolve().parent
R = HERE.parent
C = R.parent/'coordination'
N = 129280
LIMIT = 128
TOKENIZER = 'c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589'
CASES = [(114, 2, 4, 236), (114, 23, 67, 447), (114, 42, 124, 656),
         (114, 62, 184, 864), (116, 62, 186, 1995)]
START = '<BLOCK>text[56,'
TAILS = ['1, 999, 999]<FORK>', ', 999, 999]<FORK>']


def read(f):
    return json.loads(f.read_bytes())


PARTS = read(C/'WP-0115/pieces.json')['parts']


def join(ids):
    return ''.join(PARTS[str(k)] for k in ids)


def bans(h):
    return sorted({h[i] for i in range(max(0,len(h)-1024)+34, len(h))
                   if h[i-34:i] == h[-34:]})


def vector(item):
    raw = zlib.decompress(base64.b64decode(item['zlib_b64'], validate=True))
    assert hashlib.sha256(raw).hexdigest() == item['sha256']
    return struct.unpack(f'<{N}f', raw)


def samples():
    for packet, w, page, j in CASES:
        base = R/f'WP-0{packet}/evidence'
        out = read(base/f'output-w{w:02}.json')
        cap = read(base/f'scores-w{w:02}.json')
        if packet == 116:
            assert cap['exceptions'] == [864]
            cap = cap['observations'][-1]
        t = cap['target']
        h = out['token_ids'][:j]
        assert j == t['position'] and out['token_ids'][j] == t['emitted']
        assert hashlib.sha256(struct.pack(f'<{j}I',*h)).hexdigest() == t['prefix']
        assert out['raw'] == join(out['token_ids']) and out['expected'] == 3
        assert out['kwargs']['max_page_tokens'] == 20000 and out['kwargs']['max_new_tokens'] == 24000
        markers = [i for i,k in enumerate(h) if k == 128827]
        assert page == (w-1)*3+len(markers) and j < 3000
        assert t['state'] == dict(scanned=j, marker_cum=len(markers), page_len=j-markers[-1]-1)
        s, m, p = (vector(cap['vectors'][k]) for k in ('before','repeat','page'))
        assert all(map(math.isfinite,s))
        assert bans(h) == [t['excluded']]
        expected = list(s)
        expected[t['excluded']] = -math.inf
        assert tuple(expected) == m
        free = list(s)
        if len(markers) < 3:
            expected[1] = free[1] = -math.inf
        assert tuple(expected) == p
        order = sorted((k for k in range(N) if math.isfinite(p[k])),key=lambda k:(-p[k],k))
        assert order[0] == t['emitted']
        win = free.index(max(free))
        if page == 4:
            assert win == order[0] and t['excluded'] != 223
        else:
            assert win == 223 and t['excluded'] == 223 and free.count(free[win]) == 1
            assert join(h).endswith(START) and join(order[:1]) in (',', 'poly')
        yield page,h,order,free
