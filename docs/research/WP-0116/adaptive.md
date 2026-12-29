# Does the model leave the repeated sequence on its own?

**I would test the syntax proposal first for these broken headers.** A broader comparator can ask whether the model wants to repeat one more token and then diverge immediately. Its advantage would be reach beyond headers. Its liability is changing a valid choice with no evidence that the page needs repair.

## What changed with the new evidence?

[WP-0115](../WP-0115/findings.md) restored pages 67, 124 and 184 with three exact exceptions. Page 186 then failed. My [earlier diagnosis](../WP-0115/causality.md) lacked the local ranking. The [matched observation](../../coordination/WP-0116/summary.json) fills it. After order 701 on page 186, space 223 scored 45.25 against comma 14 at 17.375, a gap of **27.875 logit units**. Only space was excluded. This identifies displacement at index 1995. It leaves the next choice after space unknown. No score magnitude establishes safe repetition.

## Allow one step only if the second escapes

Count generated IDs from zero within the three-page window, ignoring the prompt. At step $j$, native suppression excludes each $x_i$ where

$$
\max(0,j-1024)+34\le i<j,\qquad x_{i-34:i}=x_{j-34:j}.
$$

Slices exclude their right endpoint. Keep history across page boundaries. A free winner means the unique highest finite score after the page rule alone, with all incoming logits finite. Preserve native page constraints and limits throughout.

1. Use native decoding unless there is exactly one matching index, $j-i\ge35$, and its follower $b=x_i$ is the free winner. Require both matching fragments to lie within their respective pages, no page marker inside either, and no marker or stop as $b$. Require two steps of remaining budget, an active expected page and no prior attempt on it. Ambiguity, ties or unavailable private state mean abstention.
2. Spend that page's attempt even on rejection. Stage $b$ privately. Restore all native exclusions immediately. Accept only if the next free winner exists, is an ordinary token and survives those exclusions. Commit both transitions in order. Otherwise discard the branch and resume the original native choice. Record every abstention and rejection. A failed restoration or invalid scores invalidate the window.
3. Keep one spent bit per expected page, at most three trials. Each trial needs one private forward, guard checks and isolation of all mutated cache, position, history and callback state. Delay publication until commitment. Charge copying, wasted computation and recovery. No efficient snapshot or latency benefit is assumed.

Appending $b$ shifts the matching 34 IDs by one. The earlier slice now starts at $i-33\ge j+1-1024$, so $x_{i+1}$ is certainly banned. An accepted branch cannot extend this particular match to 36 IDs. Nonoverlap already excludes short periods below 35 from eligibility. Neither fact prevents loops in general.

For [order 677](../../coordination/WP-0115/pairs.json) the gap between positions 822 and 864 was 42 IDs. After the space, the observed top coordinate 883 beat the forbidden 842 by 28.1875 logit units. This meets the divergence test. For 701 the matching positions 1909 and 1995 span pages 185 and 186. A provisional space would expose the earlier footer top 964 as a ban. Its rank on that branch is unknown. Even on page 69, where native output had valid top 107, the excluded 964's free rank was unrecorded. The broader rule could intervene there.

## A loop and its indistinguishable rival

At a qualifying prefix, a confident copying loop wants both $b$ and the old next ID. Reject even at arbitrarily large margins. A legitimate duplicate sharing the next ID suffers the same rejection. Conversely, a hallucinated duplicate that changes a coordinate by one token passes this local check exactly like a real new row.

```python
# Toy IDs. In this example there are no markers, ties or budget limits.
key = list(range(2, 36))
history = key + [223, 842] + key

def bans(h):
    return [h[i] for i in range(max(0, len(h)-1024)+34, len(h))
            if h[i-34:i] == h[-34:]]

assert bans(history) == [223]
after = bans(history + [223])
assert after == [842]
for scores in ({842: 100, 883: 0}, {842: 0, 883: 100}):
    print(max(scores, key=scores.get) not in after)  # False, then True
```

## What would reverse my preference?

The syntax author's veto on impossible header continuations avoids touching a legal coordinate on page 69. The chair's newline alternative can also preserve the ban. Legal whitespace alone cannot establish the next box or text. The spatial author's longer check can inspect a full box but must roll back more state and can accept an invented lower row.

Compare all alternatives against native and the three historical exceptions on their original cases. Freeze rules before fresh matched challenges with same-page and cross-page duplicates, legitimate longer runs, ambiguous suffixes and confident copying with and without coordinate drift. Keep historical exceptions confined to their exact prefixes. Require identical printed text, correct per-page multiplicity, strict structure and normal stops. Include all failed windows, abstentions, excess repeats, box drift and title changes. I would prefer adaptive checking if it also fixes non-header collisions that syntax misses, with no lost controls, added loops or layout regressions. A single new strict failure defeats full recovery. No continuation or policy is authorized here.
