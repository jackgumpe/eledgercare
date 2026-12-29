"""Test the moderator's fixed-prefix exhibits from archived scores and candidate fragments."""
from pathlib import Path
import ast
import json
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import ranks as r

P = r.C/'WP-0117'
source = (r.R/'WP-0015/astra/formats.py').read_bytes()
node, = [n for n in ast.parse(source).body if isinstance(n,ast.Assign)
         and getattr(n.targets[0],'id',None) == 'BLOCK']
BLOCK = re.compile(ast.literal_eval(node.value.args[0]))
frags = r.read(P/'fragments.json')
catalogue = r.read(P/'numeric.json')
assert frags['pin'] == catalogue['pin'] == r.TOKENIZER
assert catalogue['checked'] == r.N and set(frags['tails']) == set(r.TAILS)
digits = dict(catalogue['digit_starts'])
assert len(digits) == len(catalogue['digit_starts'])
assert all(re.match(r'\s*\d',s) for s in digits.values())
original = {k for k,s in digits.items() if re.fullmatch(r'[ \t]*[1-9][0-9]{0,2}',s)
            and int(s) <= 998}
assert len(original) == 998


def valid(text):
    m = BLOCK.fullmatch(r.START+text)
    if m is None:
        return False
    left, top, right, bottom = map(int,m.groups()[1:])
    return 0 <= left < right <= 999 and 0 <= top < bottom <= 999


def certificate(history, token, text, tail):
    # This proves existence of one locally valid string. No next score is available.
    assert valid(text+tail)
    witness = frags['tails'][tail]
    assert len(history)+1+len(witness) < 20000  # stricter than both active limits here
    seq = history + [token]
    for k in witness:
        assert k not in r.bans(seq) and k not in (1,128827)
        seq.append(k)
    return len(witness)


def fixed():
    print('Candidate catalogue',r.N,'score slots,',catalogue['missing'],'unassigned,',
          catalogue['special'],'special,',len(digits),'ordinary decimal starts,',
          len(original),'original C fragments')
    print('Rank starts at 1 among finite survivors. Original scores are in logit units.')
    for page,h,order,free in r.samples():
        if page == 4:
            print('Page 4 control, winner unchanged',order[0],repr(r.join(order[:1])))
            continue
        pieces = frags['fragments'][str(page)]
        assert [k for k,_,_ in pieces] == [223]+order[:r.LIMIT]
        assert pieces[0] == [223,'stable',' ']
        # A bounded witness: every higher fragment than the first whitespace must
        # already be impossible after this comma. Fail closed on any uncertainty.
        for k,state,text in pieces[1:]:
            assert state == 'stable' and text and '\ufffd' not in text
            if text.isspace():
                b,space = k,text
                break
            assert not re.match(r'\s*\d',text) and text.lstrip()
        else:
            raise AssertionError('no certified survivor')
        assert not set(order[:r.LIMIT]).intersection(digits)
        first = next(k for k in order if k in original)
        extended = next(k for k in order if k in digits)
        assert re.fullmatch(r'\s*\d+',digits[extended]) and int(digits[extended]) <= 998
        assert '\ufffd' not in digits[extended]
        assert first not in r.bans(h) and b not in r.bans(h) and extended not in r.bans(h)
        print('Page',page,'position',len(h),'native',order[0],repr(r.join(order[:1])),
              'finite survivors',len(order))
        for label,k,text,tail in [('A',223,' ',r.TAILS[0]),('B',b,space,r.TAILS[0]),
                                   ('C',first,digits[first],r.TAILS[1]),
                                   ('C revised',extended,digits[extended],r.TAILS[1])]:
            n = certificate(h,k,text,tail)
            blocked = r.bans(h+[k])
            rank = 'excluded' if k == 223 else order.index(k)+1
            print(' ',label,'ID',k,repr(text),'rank',rank,'score',free[k],
                  'gap to space',free[223]-free[k],'next exclusions',
                  [r.PARTS[str(t)] for t in blocked], 'tail length',n)
        ties = [k for k in order if free[k] == free[b]]
        assert min(ties) == b
        assert [k for k in order if k in original and free[k]==free[first]] == [first]
        assert [k for k in order if k in digits and free[k]==free[extended]] == [extended]
        print('  Same score as B',ties,'number-start IDs in first 128',0)
    out = r.read(r.R/'WP-0115/evidence/output-w23.json')
    ids = out['token_ids']
    assert r.bans(ids[:1996]) == [33415] and ids[1996] == 7792
    assert r.join(ids[:1997]).endswith('<BLOCK>text[57, 107')
    print('Page 69 control, 107 is viable and the exclusion was 964. No free ranking inferred.')


def counterexamples():
    # Counterexamples are constructed fragments, independent of the tokenizer inventory.
    for s,ok in [(' 107, 624, 140]<FORK>',True),(' 107,, 624, 140]<FORK>',False),
                 ('0, 624, 140]<FORK>',True),('999, 624, 999]<FORK>',False),
                 ('\n, 624, 140]<FORK>',False),('１０7, 624, 140]<FORK>',True)]:
        assert valid(s)==ok
    assert int('１０7') == 107
    print('Constructed fused, zero, impossible top, whitespace, and mixed-digit controls passed.')


if __name__ == '__main__':
    fixed()
    counterexamples()
