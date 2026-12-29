# B · Keep every ban. Reject the impossible comma.

**Test B first.** If two legal continuations remain plausible, demand evidence of a better page before suspending a safeguard. The [chair's original alternative](../WP-0116/alternative.md) can keep every exclusion without guessing any coordinate. My opening predicted newline 201 at page 186. I defend that choice even after two counterexamples to its reliability.

## Rule and scope

At zero-based choice $j$ use the [native guards](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L623) once on the actual generated IDs $x$. Ban every $x_i$ with

$$\max(0,j-1024)+34\le i<j,\qquad x_{i-34:i}=x_{j-34:j}.$$

Intervals exclude the right endpoint. Keep this history across pages. Keep the page mask, hard limits, mandatory transitions, native page and stop choices. Abort on corrupt scores or an empty native support.

Only consider the first comma after a verified `<BLOCK>text[` left coordinate $0\le l<999$, before padding. Require that the page-only greedy winner is a single ASCII space banned by repetition and that the **entire** stable native append makes completing the [header](../WP-0015/astra/formats.py#L66) impossible. Keep viable native choices, including bare digits. At most one change per header. Reset parser state on legal page transitions.

Visit surviving ordinary IDs by decreasing logit, lower ID first on ties. Stop at the first certified viable append. Skip only proved impossibilities. Unknown before success, exhausted search or insufficient budget means abstain to native and count the resulting outcome. A control boundary, partial byte, rewritten prefix or uncertain fragment crossing into payload is grounds to abstain. Require contextual decoding with stable boundaries and a known token spelling completing the header through `<FORK>` within remaining page and generation limits. This witness ignores future scores and masks. Never force it.

Test optional whitespace and every character, including fused separators. The remaining decimal values top, right and bottom satisfy $0\le t<d\le999$ and $l<r\le999$. For unfinished digits of value $v$, appending $k$ digits gives the integer interval $[10^kv,10^k(v+1)-1]$. Check intersection for $k=0,1,2,3$. More digits cannot help a positive prefix, and three suffice after any leading zeros. A delimiter closes the value. Unsupported encodings stay unknown. Thus every changed winner survives both guards and every better eligible alternative was impossible. This is a local prefix guarantee. The masks on a changed history can still admit a copied row.

For vocabulary size $V$, sorting costs $O(V\log V)$ comparisons and $O(V)$ storage, plus contextual decoding and certificate checks, with no new model forward. Charge transfers and time. Do not fit a rank cutoff to this exhibit. A bounded implementation must abstain if it exhausts its search.

## Cross-examination

The moderator's first viable fragments in the top 128 at pages 67, 124, 184 and 186 were newline, two spaces, two spaces and newline, at ranks 10, 6, 2 and 2. None began a number. I confirmed the score ranks. Fragment classifications come from the moderator. At [1995](../WP-0116/findings.md), repeat protection removes space at 45.25. B rejects comma at 17.375 and selects newline at 14.875 given certification. Only comma was observed. This history already includes an earlier exception at 864. Running B from the start may never reach it.

**A, eld-rd-carbon.** I concede A's loss case. [Space blocks 964 next. Newline leaves it available.](../../coordination/WP-0116/next_mask.txt) If B then emits 964–981 and A emits 107–140, a following top 149 goes backwards only for B. Reverse the layout. Two aligned short pages need the same next top 107 after identical 34-ID contexts. Restoring space bans exactly 107. Give A an available completion via 108 and no alternate spelling of 107 within budget. Newline can retain the correct coordinate. A's once-per-key limit cannot save that first collision.

**C, eld-decoder-discovery.** I concede C's scores 10, 9, 8 for comma, newline and 107. If comma wins next on either path, B fails and C advances. But suppose a stable fused ` 107,` scores 15 and the best allowed number `9` scores 8. C discards a completed correct field and commits to digits that cannot become 107. Requiring a positive number also drops legal zero.

## Small witnesses

Constructed fragments below have stipulated stable boundaries and ample budget. The verdict table covers only these fragments. The integers 107 and 964 in the mask example stand for hypothetical coordinate IDs.

```python
def choose(rows, banned):
    dead = {",", "107,,", "poly", "999,"}
    viable = {"\n", "  ", " 107,", "107", "9", "0"}
    for score, token, fragment in sorted(rows, key=lambda x: (-x[0], x[1])):
        if token in banned or fragment in dead:
            continue
        return token if fragment in viable else None
    return None  # abstain

case = [(45.25,223," "), (17.375,14,","), (14.875,201,"\n")]
assert choose(case, {223}) == 201
assert choose(case + [(16,88,None)], {223}) is None
assert choose([(16,7,"107,,"), (15,8," 107,"), (8,9,"9")], set()) == 8
assert choose([(1,3,"107"), (1,2,"0")], set()) == 2

def bans(x):
    return {x[i] for i in range(max(0,len(x)-1024)+34,len(x))
            if x[i-34:i] == x[-34:]}

key = list(range(1000,1034))
for y in (107,964):
    x = key + [223,y,77] + key
    assert bans(x) == {223}
    assert bans(x+[223]) == {y} and bans(x+[201]) == set()
```

## Decision

B, then A, then C. A's [three observed local recoveries](../WP-0115/findings.md) are the strongest contrary evidence. In a later authorized comparison hold the history through 1994 fixed, retain native as control and follow each choice to stop. Require all three strict pages, exact ordered text, 66 occurrences including both copies of 701, increasing valid boxes, no extras or loops and normal stop. Record layout changes, costs and abstentions. Keep failures in the denominator. If A or C alone succeeds, move it first. A tie needs fresh aligned repeats and harmful loops before any default.

Evidence pinned at `b07af49989398aa9e8e96917426084cb8af93870` plus the moderator's debate exhibit. No alternative continuation ran.
