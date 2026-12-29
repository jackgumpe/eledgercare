# Did the repetition rule change the winner on page 186?

**Space was unavailable. Whether it would have won is unknown.** The [strict endpoint](../../coordination/WP-0115/endpoint.txt) recovered pages 67, 124 and 184 but lost page 186. Its rejection withheld 22 orders. The [unchanged reader](../WP-0086/headings.py) requires a complete header for every block. The candidate has `text[56,, 107, 624, 140]` before order 702. A second comma breaks that header regardless of the remaining text.

## Same page opening, different histories

Count generated IDs from zero within w62, excluding the prompt. The first difference was at 864 on page 184, the sole exception. The [candidate](evidence/output-w62.json) and [Stock](../WP-0114/evidence/output-w62.json) then agree on all 71 IDs from the page 186 marker up to the disputed choice. Stock emits space 223 at 2003. The candidate emits comma 14 at 1995. Their full prefixes and positions differ. The earlier exception changed the trajectory under the matched execution assumptions. Stock's later choice cannot supply a missing score on the changed trajectory.

At candidate position 1995, the 34 preceding IDs match exactly one earlier suffix ending just before 1909 inside the last 1,024 IDs. Its continuation 223 is excluded. Stock's corresponding exclusion set is empty. Three markers have occurred and 70 tokens follow the last, below 20,000. The [page rule](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L624) leaves every score alone, including EOS. These masks follow from the recorded IDs and settings. The [monitor](tap115.py) counted calls but saved w62 score vectors only at 864 and 865.

## Two explanations with the same observed comma

Assume finite pre-guard logits $s$ and the [greedy first-maximum rule](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1181). Comma leads all survivors. Restoring only space at this fixed prefix changes the choice exactly when $s_{223}>s_{14}$. Equality favors 14. The following constructed scores in logit units illustrate both mechanisms and the tie. Every other entry is zero. These are witnesses to missing information, not estimates of the checkpoint's scores.

```python
from pathlib import Path
import json

def read(packet, name):
    return json.loads(Path(f"docs/research/WP-{packet}/evidence/{name}-w62.json").read_bytes())

a, b = [read(p, "output")["token_ids"] for p in ("0114", "0115")]
def matches(x, j):
    return [(i, x[i]) for i in range(j-1024+34, j) if x[i-34:i] == x[j-34:j]]

assert a[:864] == b[:864] and (a[864], b[864]) == (59799, 223)
assert a[1932:2003] == b[1924:1995] and (a[2003], b[1995]) == (223, 14)
assert [k for k in range(1995) if b[k] == 128827] == [0, 962, 1924]
assert matches(a, 2003) == [] and matches(b, 1995) == [(1909, 223)]
t = read("0115", "scores")
assert t["calls"] == [2889, 2889] and t["exceptions"] == [864]
assert [v["target"]["position"] for v in t["observations"]] == [864, 865]
for space in (5, 3, 4):
    s = [0] * 129280
    s[14], s[223] = 4, space
    free = s.index(max(s))
    s[223] = float("-inf")
    print(space, s.index(max(s)), free)
```

Run the block from the repository root with isolated Python 3.12. The guarded winner is always 14. Without the exclusion the winners are 223, 14 and 14. In all three examples the entire post-mask vector is identical, so even that vector alone would be insufficient.

**Stopping rule.** The minimum discriminator is the single pre-mask comparison bit above, bound to this exact candidate prefix and execution with confirmed masks, finiteness and selected ID. A positive result establishes a local switch only. Otherwise comma already wins. No such observation survives in [the archive](evidence/scores-w62.json). Stop at an unresolved local effect. A changed decision would change the subsequent input, so even a switch could not establish full page recovery.
