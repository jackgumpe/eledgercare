"""Test access to the page 186 prefix. No alternative continuation is inferred."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'research/WP-0117'))
import ranks as r

stock = r.read(r.R/'WP-0114/evidence/output-w62.json')['token_ids']
later = r.read(r.R/'WP-0116/evidence/output-w62.json')['token_ids']
trials = r.read(r.R/'WP-0116/evidence/scores-w62.json')
earlier = r.read(r.R/'WP-0114/evidence/scores-w62.json')
assert trials['exceptions']==[864]
assert trials['observations'][0]['vectors']['before'] == earlier['vectors']['before']
assert next(j for j,(a,b) in enumerate(zip(stock,later)) if a!=b)==864
assert (stock[864],later[864]) == (59799,223)
assert later[1995]==14 and r.bans(later[:864])==[223]
# Independent enumeration of all earlier matching contexts on the recorded path.
previous = {}
hits = {}
for j in range(34,1996):
    key = tuple(later[j-34:j])
    matches = [i for i in previous.get(key,[]) if j-i<=1024-34]
    if matches:
        hits[j] = [(i,later[i]) for i in matches]
    previous.setdefault(key,[]).append(j)
assert hits == {864:[(822,223)],865:[(823,30802)],1995:[(1909,223)]}
assert r.join([30802])=='842' and r.join([later[865]])=='883'
assert r.join(later[:864]).endswith(r.START)
frag = r.read(r.C/'WP-0117/fragments.json')['fragments']['184']
assert frag[:3]==[[223,'stable',' '],[59799,'stable','poly'],[262,'stable','  ']]
for page,history,ordered,_ in r.samples():
    if page==184:
        assert history==later[:864] and ordered[:2]==[59799,262] and 223 not in ordered
        print('Common history through 863, position 864 excludes 223. Stock chose 59799.')
        print('The recorded exception chose 223. B would choose 262 if certified.')
print('Matches through 1995 as (earlier continuation index, ID)',hits)
print('B cannot reach the recorded prefix at 1995 from the start. Its generation after 864 is unknown.')
