# Does requiring a second known follower change the first prediction?

The [warmed decoder study](../WP-0100/primed/findings.md) supplied each guess. This [offline oracle](oracle.py) predicts from committed output only. Compare one required follower with the [earlier two-follower rule](../WP-0097/proposals/README.md), proposing only the first ID in either case. One serial decision per round is the baseline. Requiring two followers can exclude the newest match even though its first follower is known.

## What information can a round use?

Let x contain N emitted nonterminal IDs indexed from zero. Choice N is EOS (1), which is never appended. Choice zero follows prefill. For N positive, the first decode round starts at t = 1 and there are D = N serial decode decisions through EOS. If prefill stops, there are no rounds.

At start t let b = max(0, t − 1024). The predictor receives only the tuple x[b:t] and the required follower count k in {1,2}. Choose the greatest pair (L,e), ordered first by length then by recency, satisfying

    2 ≤ L ≤ 8,    b ≤ e − L,    e + k ≤ t,    x[e−L:e] = x[t−L:t].

Slices exclude their upper endpoint. The record is [t,L,e,x[e]] with absolute first follower index e, or [t,0,null,null] on abstention. Overlap is legal. Even the last required follower has index e + k − 1 < t. For each candidate end, comparing backward to the first mismatch gives its longest valid length up to eight. Scanning ends newest first and keeping only strict length improvements implements the prescribed order. A local index becomes absolute by adding b.

For example, after three 7s, k = 1 can use the first two with follower index 2. The k = 2 policy abstains. If a fourth 7 then EOS follow, the first policy consumes both choices at t = 3. The second attempts a draft at t = 4 that loses to EOS. Looking only at starts shared by both would conceal the extra round.

## What is counted?

Record the draft before reading the target. On a first hit consume the second target as well, even when it stops. A miss consumes only the correction or stop. An abstention consumes one choice. Start the next round from the actual committed prefix, retaining history across pages and resetting per request. For example, on 2 3 9 3 4 5 2 3 4 5, both rules miss with 9 at t = 8. The correction 4 enables a new draft 5 at t = 9 and EOS on row two.

Each round advances by one plus its hit indicator. These consecutive intervals cover every decode decision once, ending just after EOS. For R rounds, S abstentions, B attempts, H hits and X misses,

    R = S + B,    B = H + X,    D = R + H,    S + 2B = D + X.

The last identity counts evaluated rows assuming two per attempt, including rejection, and one per abstention. It says nothing about elapsed time. Report the final stop as a singleton abstention, first-row miss or second-row stop. The two windows have sufficient token and context budgets. These counts apply only to the pinned choices.

## Reproduce and challenge

Run `python3 -I -B docs/research/WP-0101/oracle.py` from the repository root. The script checks SHA-256 pins for WP-0092 [w09](../WP-0092/evidence/output-25.json) and [w02](../WP-0092/evidence/output-18.json) and their choice traces at base `17b450b733c65efba43c6ad311355917efb82c04`. It enumerates both policies on all binary prefixes through length ten and tests changed futures, rejection, overlap, expiry and reset. Each output digest covers the complete row list encoded as compact UTF-8 JSON without a newline.

Compare every field with an independently recorded live round after checking the serial control. A mismatch in any draft, abstention, choice or retained state blocks a parity claim. The [startup difference](../WP-0100/findings.md) shows why matching text alone is insufficient. A failed or incomplete window stays unresolved. No model or timing measurement runs here.
