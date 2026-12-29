# Did the new continuation move the text or its boxes?

**The same 288 field texts survived in each arm. The usable pages changed.** I compared the [archive](../WP-0114/evidence/) and [return](evidence/) against the [printed register](../WP-0113/truth.json) at `02265527f23ffbf6a2a0952a0748f94c59439f96`. Each of 12 source pages supplies a title, 22 two-sentence orders and a footer. From each raw page take the payload after each `<FORK>` up to the next block or page end. Every payload equals its printed group in order, including case and punctuation, with one space between sentences and a final newline. Ordinal pairing preserves duplicate copies but cannot identify which identical copy generated which payload.

This diagnostic gives no credit for bad headers. Archive pages 124 and 184 contain extra unfinished blocks without payloads. Page 67 has a double comma. All three became readable. The new page 186 has `text[56,, 107, 624, 140]` before order 702. Its rejection withholds all 22 orders, including 701 repeated from page 185. Strict delivery rose from 198 to 242 of 264 occurrences. The [endpoint](../../coordination/WP-0115/plan.md) failed.

## Which movement is observable?

Only eight pages passed in both arms. Pair by source page and zero-based block index after checking the text. Three control pages contribute 72 unchanged boxes. Five later pages contribute 120 pairs, with **116 changed boxes**. Counts on pages 68, 69, 125, 126 and 185 are 24, 23, 24, 24 and 21. This reproduces the [chair's geometry](../../coordination/WP-0115/geometry.json). The four pages changing acceptance supply no strict pairs. Page 125 block 0 also changed from `title<LEVEL2>` to `title<LEVEL1>`. The [reader](../WP-0086/headings.py#L27-L33) removes levels. The fixture supplies printed styling without reference hierarchy labels.

For grid coordinate $v$ use $q(v,s)=\operatorname{round}(vs/999,3)$ PDF points, with horizontal extent $s=792$ and vertical extent $s=1224$. The [source](../WP-0113/fixture113.py) places text at $(x,H-y)$ in PDF coordinates, so compare its stored $(x,y)$ directly with top-down boxes. Take each box's maximum absolute difference between corresponding projected edges. Among the 120 later pairs the median was 1.225 pt. The maximum was page 69 block 9, order 474. Its right edge moved from grid 597 to 593, or 473.297 to 470.126 pt, a 3.171 pt shift. Across 480 edges, 268 changed.

Every printed baseline start lay inside its own accepted box, 414/414 archive and 506/506 return. These are different populations. No glyph outlines were tested. For example, shortening order 474's right edge to grid 61 would still contain both starts at (48,496) and (48,516) while ending at 48.360 pt, just 0.360 pt past the starts. Conversely, the actual shift would exclude a point at (472,500), but that point could be blank. Establishing clipping would require checking reference ink in the lost strip. Neither localization accuracy nor harm follows from the shift alone.

## Offline reconstruction

Run this block from the repository root with Python 3.12. It checks the observed header forms directly without repairing any records or redefining acceptance.

```python
from pathlib import Path
import json, re, statistics
root = Path("docs/research")
truth = json.loads((root/"WP-0113/truth.json").read_bytes())
arms, types = [], []
for packet in ("WP-0114", "WP-0115"):
    boxes, tags, bad, margins = {}, {}, [], []
    for w in (2, 23, 42, 62):
        doc = json.loads((root/packet/f"evidence/output-w{w:02}.json").read_bytes())
        raw = doc["raw"].split("<PAGE>")
        assert len(raw) == 4 and raw[0] == ""
        for n, page in enumerate(raw[1:], 3*w-2):
            t = truth[n-1]
            assert (t["page"], t["width"], t["height"]) == (n, 792, 1224)
            lines = t["lines"]
            groups = [lines[:1]] + [lines[j:j+2] for j in range(1,45,2)] + [lines[-1:]]
            parts = [b.partition("<FORK>") for b in page.split("<BLOCK>")[1:]]
            assert [v for _,sep,v in parts if sep] == [" ".join(l[0] for l in g)+"\n" for g in groups]
            heads = [h for h,_,_ in parts]
            if len(heads) != 24 or any(not re.fullmatch(
                    r"(text|title<LEVEL[12]>)\[\d+, \d+, \d+, \d+\]", h) for h in heads):
                bad.append(n)
                continue
            for j, (h,g) in enumerate(zip(heads, groups, strict=True)):
                tag, coords = h.split("[")
                tags[n,j] = tag
                grid = json.loads("["+coords)
                box = [round(x*s/999,3) for x,s in zip(grid,[792,1224]*2,strict=True)]
                l,u,r,d = boxes[n,j] = box
                assert 0 <= l < r <= 792 and 0 <= u < d <= 1224
                margins.extend(min(x-l,r-x,y-u,d-y) for _,_,x,y in g)
    assert min(margins) > 0
    print(bad, len(margins), round(min(margins),3))
    arms.append(boxes)
    types.append(tags)
a,b = arms
keys = sorted(a.keys() & b.keys())
print(len(keys), [(k,types[0][k],types[1][k]) for k in keys if types[0][k]!=types[1][k]])
assert all(a[k]==b[k] for k in keys if k[0] <= 6)
delta = {k:[round(abs(x-y),3) for x,y in zip(a[k],b[k])] for k in keys if k[0]>6}
peak = {k:max(v) for k,v in delta.items()}
print(len(peak),sum(v>0 for v in peak.values()),sum(x>0 for v in delta.values() for x in v))
print(statistics.median(peak.values()),max(peak.values()),max(peak,key=peak.get))
```
