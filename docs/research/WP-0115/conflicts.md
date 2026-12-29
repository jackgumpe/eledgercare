# Why page 69 survived and page 186 failed

A footer on one page and an order on the next can start with identical box metadata. In two new windows the left coordinates agreed where Stock’s had differed. The repeated text before those boxes determines whether the 34-ID match reaches a coordinate or a separator.

## Count matches before exemptions

Use generated IDs \(x\) from one three-page window, zero-based, excluding the prompt. At decision \(j\), an earlier follower \(x_i\) is a [repeat candidate](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623) if

\[
\max(0,j-1024)+34\le i<j,\qquad x_{i-34:i}=x_{j-34:j}.
\]

Slices exclude the right endpoint. A page marker does not reset history. The earlier slice must start inside the window, hence \(j-i\le990\). Count matches before removing exempt space 223. Stock had four matches. The new streams have nine, including three exemptions. Neither arm matched at a final stop.

| Page | Earlier / current index in both arms | Stock emission | New emission | Next match in new arm, earlier / current and excluded → emitted |
|---|---|---|---|---|
| 4 | 195 / 236 | 271 | 271 | None. Both exclude 230 at 236 |
| 67 | 405 / 447 | comma | space | 406 / 448, 434 → 475 |
| 124 | 614 / 656 | `poly` | space | 615 / 657, 638 → 679 |
| 184 | 822 / 864 | `poly` | space | 823 / 865, 842 → 883 |

Numbers in the emission columns denote printed coordinates. Each exempt space extends the match by one ID. Dropping its first ID gives the next equal suffix. The restored rule excludes the preceding row’s top coordinate. The [saved checks](../../coordination/WP-0115/crosscheck.txt) show each new coordinate also won with just the page rule.

## Two later matches

Each repeated order closes the earlier page’s order list and opens the next. The shared run starts at `]` then `<FORK>`. The immediately preceding bottom coordinates differ (956 versus 99). Count through the payload, including its final period and newline, then `<BLOCK>`, `text`, `[` and any further matching IDs. The left coordinates below belong to the **following** footer and order boxes.

| Pages / order | Payload IDs | Left coordinates, Stock → new | Equal run in IDs, Stock → new |
|---|---:|---|---|
| 5–6 / 345 | 26 | 58/57 → 58/57 | 31 → 31 |
| 68–69 / 466 | 26 | 58/56 → 57/57 | 31 → 34 |
| 125–126 / 582 | 26 | 58/56 → 58/57 | 31 → 31 |
| 185–186 / 701 | 27 | 58/56 → 56/56 | 32 → 34 |

For 466, \(2+26+6=34\) reaches the space after `[57,`. The equal slices [1878,1912) and [1962,1996) are 84 IDs apart. The guard excluded footer top 964 (ID 33415). The emitted 107 (7792) begins a valid top coordinate for Order 467. Page 69 passed.

For 701, \(2+27+5=34\) ends at the comma after 56. The equal slices [1875,1909) and [1961,1995) are 86 IDs apart. The guard excluded space (223). Comma (14) produced `[56,, 107, 624, 140]` before Order 702. That malformed header cost [all 22 orders on page 186](../../coordination/WP-0115/recovery.json). Neither late decision has a saved pre-mask ranking. The records establish exclusion and output. They cannot establish which token would have won with only the page rule.

## Fixed-prefix check

At both late decisions a 35-ID suffix finds no match. At 33 IDs the previous step already matches and would exclude its recorded space or comma. Changing suffix length on frozen histories cannot predict a new trajectory.

Run with isolated Python 3.12 from the repository root at this memo’s revision. [Stock](../WP-0114/evidence/), [new records](evidence/) and [fragments](../../coordination/WP-0115/pieces.json) are pinned by `02265527f23ffbf6a2a0952a0748f94c59439f96`.

```python
import json
from pathlib import Path
read = lambda p: json.loads(Path(p).read_bytes())
parts = read("docs/coordination/WP-0115/pieces.json")["parts"]

def prior(x, j, k=34):
    return [i for i in range(max(0, j-1024)+k, j)
            if x[i-1] == x[j-1] and x[i-k:i] == x[j-k:j]]

for arm in (114, 115):
    total, cross = 0, []
    for w, code in [(2, "345"), (23, "466"), (42, "582"), (62, "701")]:
        row = read(f"docs/research/WP-0{arm}/evidence/output-w{w:02}.json")
        x = row["token_ids"]
        t = [parts[str(v)] for v in x]
        assert "".join(t) == row["raw"]
        a, b = [n-2 for n in range(len(t)) if t[n:n+3] == ["Order", " ", code]]
        run = next(d for d in range(36) if x[a+d] != x[b+d])
        print(arm, code, run, [t[t.index("<BLOCK>", s)+3] for s in (a, b)])
        for j in range(35, len(x)+1):
            for i in prior(x, j):
                assert j < len(x)
                total += 1
                print(w, i, j, x[i], x[j])
                if "<PAGE>" in t[i:j]:
                    cross.append((i, j, x[i], x[j]))
                    assert not prior(x, j, 35)
                    assert prior(x, j-1, 33) == [i-1] and x[i-1] == x[j-1]
    assert total == (4 if arm == 114 else 9)
    assert cross == ([] if arm == 114 else [(1912,1996,33415,7792), (1909,1995,223,14)])
```
