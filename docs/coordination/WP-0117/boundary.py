"""Compare complete-fragment ranks with an explicitly conservative stopping condition."""
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'research/WP-0117'))
import ranks as r

co = r.C/'WP-0117'
categories = r.read(co/'flags.json')
n = r.read(co/'numeric.json')
assert categories['pin']==n['pin']==r.TOKENIZER
uncertain = set(categories['flagged'])
unassigned = set(categories['missing'])
controls = set(categories['special'])
assert len(unassigned)==n['missing'] and len(controls)==n['special']
assert len(uncertain | unassigned | controls)==sum(map(len,(uncertain,unassigned,controls)))
assert all(0<=k<r.N for k in uncertain|unassigned|controls)
digits = dict(n['digit_starts'])
assert not (set(digits)&(unassigned|controls))
original = {k for k,s in digits.items() if re.fullmatch(r'[ \t]*[1-9][0-9]{0,2}',s)
            and int(s)<=998}
print('Ordinary IDs flagged for empty text or a replacement character',len(uncertain))
for p,h,order,_ in r.samples():
    if p==4:
        continue
    first = next(k for k in order if k in uncertain)
    saved,text = categories['first'][str(p)]
    assert saved==first and (not text or '\ufffd' in text)
    b = next(k for k,status,t in r.read(co/'fragments.json')['fragments'][str(p)][1:]
             if status=='stable' and t.isspace())
    assert order.index(b)<order.index(first)
    print('Page',p,'first flag',first,'rank',order.index(first)+1,repr(text))
    for label,candidates in [('opening',original),('amended',digits)]:
        k = next(i for i in order if i in candidates)
        assert k not in uncertain
        prior = set(order[:order.index(k)])
        print(' ',label,'rank',len(prior)+1,'earlier unassigned',len(prior&unassigned),
              'special',len(prior&controls),'flagged',len(prior&uncertain),
              'conservative result','abstain' if prior&uncertain else 'reached candidate')
