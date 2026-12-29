# Would the next box fit below the repeated row?

I would test **syntax first**, with a bounded spatial veto as its challenger on single-column pages. Syntax catches the immediate error cheaply. The question for a more expensive test is whether a plausible separator starts another pass over the same row. [Three fixed exceptions](../WP-0115/findings.md) recovered pages 67, 124 and 184 but left page 186 unreadable. [The matched replay](../../coordination/WP-0116/summary.json) showed that space beat comma there by $45.25-17.375=27.875$ logit units before masking. No continuation after that space was measured.

## One private header

At zero-based choice $j$, keep the [native exclusion](../../coordination/WP-0116/plan.md) of every earlier follower $x_i$ whose preceding 34 generated IDs equal the current suffix, with $\max(0,j-1024)+34\le i<j$. A page marker leaves this history intact. Spend at most one attempt per page, including rejected attempts.

1. Require a valid committed prefix ending in `<BLOCK>text[x,` with an integer left edge. Require a unique match blocking space 223. With only 223 restored and the page guard unchanged, space must win uniquely. Adopt the syntax proposal's dead-end check. The entire native winning fragment must make header completion impossible. Digits and newline 201 can legally follow a comma. Keep native stops and page transitions.
2. Both matched contexts must follow complete text blocks with identical payloads. On one page require the second box strictly below the first. Across consecutive request pages require an intervening legal page transition and restart vertical comparisons on that page. Require a valid sequence of disjoint, descending boxes so far on each involved page. All tests use committed positions, never reference codes or future coordinates.
3. The interrupted header belongs to the **following** block. Privately take space, then run ordinary greedy decoding with both guards through `<FORK>`. Accept only the narrow form ` y, r, d]<FORK>` after the original comma, with one to three ASCII digits per integer. At most 16 emitted IDs suffice with nonempty fragments and a single fork ID (three spaces, nine digits, two commas, bracket and fork). Reject ambiguous boundaries. Require $0\le x<r\le999$ and $b<y<d\le999$, where $b$ is the last committed bottom on this page. This proves vertical separation in the generated grid only.

Abstain to native on failed prerequisites. Buffer effects and isolate all mutable attention, router, history, guard, position and stop state. On malformed output, cap, stop or page marker inside the probe, discard it and take the saved native choice. On success adopt the private state and release IDs once in order. Require passive callbacks and enough remaining budget. Honor cancellation immediately. Unknown isolation means no probe. Failed restoration aborts. Charge state snapshots, memory, waits and up to 15 additional decisions per rejection, 45 across three pages. [Equal cache lengths can hide corruption](../WP-0100/primed/findings.md).

## What this can miss

On page 67 the two copies of order 432 span vertical grid intervals 393–425 and 434–466. The observed next top 475 clears 466. A constructed 435 would differ from the newly banned 434 and could win freely, satisfying immediate divergence while overlapping the second box. The spatial veto rejects it. Conversely 475 followed by a fabricated third copy passes even this check. One attempt bounds exceptions, not hallucinations. Legitimate overlapping rows can also lose.

Order 701 ends page 185 and opens page 186. The last bottom on 186 is 99. At index 1995 even the next top is unknown. Appending just space would ban the earlier footer top 964. The chair's legal newline would avoid that particular match but changes the prefix too. Neither choice establishes recovery.

## Offline check and deciding comparison

Use isolated Python from the repository root at the [panel](../../coordination/WP-0116/panel.md) freeze. The first three continuations are observed. The last calculation changes only a list in memory.

```python
from pathlib import Path
import json
read = lambda path: json.loads(Path(path).read_bytes())
piece = read("docs/coordination/WP-0115/pieces.json")["parts"]
for w,j,b in [(23,447,466),(42,656,671),(62,864,874),(62,1995,99)]:
    x = read(f"docs/research/WP-0115/evidence/output-w{w:02}.json")["token_ids"]
    t = [piece[str(k)] for k in x]
    prev = "".join(t[:j]).split("<BLOCK>")[-2].split("<FORK>")[0]
    assert prev.endswith(f", {b}]")
    z = x[:j]+[223]
    prior = lambda a: [(i,piece[str(a[i])]) for i in range(max(0,len(a)-1024)+34,len(a))
                       if a[i-34:i] == a[-34:]]
    assert len(prior(x[:j])) == 1 and prior(x[:j])[0][1] == " "
    print(w,j,b,prior(z))
    if j == 1995:
        assert prior(z) == [(1910,"964")] and x[j] == 14
    else:
        assert x[j] == 223 and int(t[j+1]) > b and x.index(128829,j)-j+1 <= 16
assert 435 != 434 and 435 < 466 < 475
```

In a later authorized comparison, include all eight [duplicate pairs](../../coordination/WP-0115/pairs.json), fresh boundary repeats, genuine overlapping rows and same-row and advancing loops. Compare native, fixed exceptions, syntax alone and its spatial challenger. Require strict pages, exact ordered text and multiplicities, normal stops and rollback state equality. Count every failure and abstention. Track illegal headers, loops, box movement, title levels and cost. Prefer the veto only if it prevents additional actual loops without sacrificing any correct pages. No speed or release claim.
