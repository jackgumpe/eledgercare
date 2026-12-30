# When can P stop one continuation early?

**The selected text can be reproduced with fewer token forwards under deterministic replay. I still uses less work.** On the [frozen pairs](../../coordination/WP-0125/claims.txt), P chose I every time. Only two windows offered different actions. On both, seeing L's next winner already decides P. This conclusion concerns final IDs and text. Omitting a suffix cannot reproduce the complete experiment, including that suffix's grade or evidence of a later runtime failure.

## Why two comparisons remained

At zero-based position $j$ the repetition guard bans an earlier successor $x_k$ when the preceding 34 generated IDs match, $34\le k<j$ and $j-k\le990$. Compare the slices $x[36:70]$ and $x[162:196]$ before the corresponding Cedar and Maple decisions. The end index is excluded.

| Window | Observed lefts, Cedar / Maple | At 196 | Next decision |
| --- | --- | --- | --- |
| near, far | 41 / 40 | No repeat, space 223 | No prediction |
| inset_near | 214 / 214 | Both choose two spaces 262 | ID 16704, top 480, passes |
| inset_far | 214 / 214 | LF 201 versus 262 | BLOCK versus 8778, top 170 |
| offset control | 41 / 214 | No repeat, space 223 | No prediction |
| prior control | 55 / 55 | LF 201 versus 262 | BLOCK versus 18085, top 279 |

In near and far the same printed left of 36 points produced grid 41 versus 40. IDs 3286 and 1484 at positions 68 and 194 break the match. Offset differs at the same place. There are no other matching predecessors there. In the other three windows the only match is $k=70$, removing the preferred space. Inset near's guarded winner `poly` gives way to rank-five two spaces in both searches. Inset far's guarded winner ` on` leaves LF at rank 19 and two spaces at rank 56. These next decisions have no repeat bans or edits, two page markers and 70 tokens on the current page. The page guard bars EOS without forcing a transition.

In both differing windows L restarts a still-open header, so the strict reader rejects Maple before registration. I's decimal continues a valid registered page. [Deleting either duplicate opener](../../coordination/WP-0125/causal.txt) passes as a text diagnostic only. There was no live case of a surviving LF decimal followed by a registration loss. A decimal alone cannot guarantee registration, as the [constructed wrong bottom](layout.md#what-a-stale-box-can-conceal) shows.

## A serial schedule without a saved cache

Keep the [approved eligibility](../../coordination/WP-0125/plan.md) and [predictor](predict.md). L takes the first-mode choice. I takes the certified horizontal alternative if available. At their sole opportunity compare LF 201 against distinct horizontal whitespace only. Let $t_s$ be branch $s$'s next guarded greedy winner, ties to the lowest ID. Let $q_s$ be the unit-temperature softmax mass outside BLOCK $B=128828$, and $z_s$ the original fork logit. For valid pairs the primary rule selects L exactly when

$$t_L\ne B\quad\text{and}\quad (t_I=B\ \text{or}\ z_L-z_I+\log q_L-\log q_I>0).$$

A mandatory transition, repeat ban, next edit or next winner in {0, EOS, PAGE, FORK} on either branch overrides this condition with I.

1. Run a single shared prefix. Without an opportunity, finish it. For equal, unavailable or unsupported actions continue I. Consume the opportunity once. Earlier decisions agree by induction because both rules use identical first mode.
2. For a supported split try L privately through its next score. If L is protected or $t_L=B$, P must keep I regardless of I's winner, including a double restart. Stop L **before** emitting that winner. Otherwise finish L privately because it might still win.
3. Rebuild I from the original prompt in either split case. Compare prompt, rasters, prefix IDs, raw scores, masks, earlier events, guard state and certificates through the fork. At I's own next score use the saved L evidence and the original decision. If P chooses L, stop I before emission and use the buffered L. Otherwise finish I. No third pass.

Assume valid complete baseline pairs, deterministic clean initialization, exact prefix replay and no effects from truncating a private request. Reset attention, routing, position, page and repeat state, monitors and streamers. Preserve cumulative resource limits. Reject any observed mismatch, failed cleanup, invalid score or incomplete selected return. Publish once after completion. Under these assumptions the winning branch runs uninterrupted to its own stop from the same prefix, proving equality by induction. The archive checks these choices and counts. Actual cancellation safety remains unverified.

**Why finish L if it survives?** Hold $z_L-z_I=0.125$. Give L a decimal logit 0 and block logit −0.01 with negligible other mass. If I has decimal 0 and block 1, L wins. Change only I's block score to −10 and the gap is about −0.563, so I wins. L's first two choices alone cannot decide. Discarding a viable L early risks a third prompt and another $j+1$ prefix forwards to recover L.

## Work and decision

Count prompts and token forwards separately as in [WP-0121](../WP-0121/state.md). A complete stopped path $s$ costs $(1,n_s)$ for $n_s$ emitted IDs. Through the next score costs $(1,j+1)$. Add the costs of both attempts on a split. For inset far, $j=196$, so the serial proposal spends $(1,197)+(1,378)=(2,575)$ against $(2,762)$ buffered.

| Sample | Observed I | Observed buffered P | Conditional serial P |
| --- | ---: | ---: | ---: |
| Four challenges | 4 / 1513 | 8 / 3032 | 5 / 1710 |
| Offset | 1 / 378 | 2 / 756 | 1 / 378 |
| Prior | 1 / 378 | 2 / 762 | 2 / 575 |

A is separate. I, P and A pass 24/24 challenge orders, 12/12 pages and 4/4 windows plus each six-order control. L loses Maple in inset far and prior. Soft also loses inset far. No missed rescue exists on these paths. Keep I. No timing or population claim follows.

The smallest useful new pair would have a passing L page lost to I. Require P to take it without losing any passing I page or window including controls. Keep all failures and abstentions, with zero credit on rejected pages. Compare full and abbreviated P through stop on the same pair and a reversed control. Any different selected ID or text refutes equivalence.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/shortcut125.py`. Evidence, the chair's [offline audit](claims125.py) and the policy author's [numerical selector](predict125.py) are pinned at `65494a6206c26db90e62c87de17acdd73d8b77a1`. No runtime change is released.
