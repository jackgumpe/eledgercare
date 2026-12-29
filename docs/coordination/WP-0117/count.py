"""Second calculation. Count rivals above each ID directly and check historical witnesses."""
import ast
import base64
import json
import math
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[3]
R = ROOT/'docs/research'
C = ROOT/'docs/coordination'
read = lambda f:json.loads(f.read_bytes())
pieces = read(C/'WP-0115/pieces.json')['parts']
join = lambda ids: ''.join(pieces[str(k)] for k in ids)
src = ROOT/'research/astra/sources/hf-modeling_unlimitedocr.py.txt'
node, = [n for n in ast.parse(src.read_bytes()).body if isinstance(n,ast.FunctionDef)
         and n.name=='_uocr_no_repeat_ngram']
ns = {}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(src),'exec'),ns)
guard = ns[node.name]


class Collector(set):
    def __setitem__(self, keys, value):
        assert value == -math.inf
        self.update(keys)


def excluded(seq):
    return guard(Collector(),seq,35,1024,set())


def witness(prefix):
    # Use only earlier closures at precisely the same left coordinate.
    for end,k in enumerate(prefix):
        if k != 128829 or end < 14:
            continue
        pos = end-9
        if prefix[pos]!=223 or join(prefix[pos-4:pos])!='<BLOCK>text[56,':
            continue
        tail = prefix[pos:end+1]
        if any(t in excluded(prefix+tail[:i]) for i,t in enumerate(tail) if i):
            continue
        import re
        m = re.fullmatch(r' (\d+), (\d+), (\d+)\]<FORK>',join(tail))
        if m and 0 <= int(m[1]) < int(m[3]) <= 999 and 56 < int(m[2]) <= 999:
            return pos,tail
    raise AssertionError('no prior suffix')


sites = [(114,23,67,447,434,201,10,19,120727,28212,42768),
         (114,42,124,656,638,262,6,19,105608,28212,23358),
         (114,62,184,864,842,262,2,31353,122083,28212,37877),
         (116,62,186,1995,964,201,2,7792,17444,80984,6002)]
for packet,w,p,j,old,b,br,c,cr,d,dr in sites:
    root = R/f'WP-0{packet}/evidence'
    out = read(root/f'output-w{w:02}.json')
    h = out['token_ids'][:j]
    t = read(root/f'scores-w{w:02}.json')
    vec = t.get('observations',[t])[-1]['vectors']['page']
    values = [v for v, in struct.iter_unpack('<f',zlib.decompress(base64.b64decode(vec['zlib_b64'])))]
    assert len(values)==129280 and values[223]==-math.inf
    assert excluded(h)=={223} and join(sorted(excluded(h+[223])))==str(old)
    assert not any(excluded(h+[k]) for k in (b,c,d))
    if packet==116:
        assert h[j-34:j]!=h[864-34:864]  # not an already released key
    pos,tail = witness(h)
    print(p,'prior witness',pos,repr(join(tail)), 'shifted exclusion',old)
    for k,rank in [(b,br),(c,cr),(d,dr)]:
        assert 1+sum(v>values[k] or (v==values[k] and i<k) for i,v in enumerate(values))==rank
        print(' ',k,rank,values[k])
print('Twelve ranks and all four prior witnesses and next masks agree.')
