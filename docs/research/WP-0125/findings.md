# Should we predict the spacing or act immediately?

**Keep immediate horizontal selection (I).** We integrated one-step prediction into the research decoder and ran it on real model outputs. The probability score alone (S) lost one fresh page. Adding a restart veto (P) recovered that page. P selected I's exact return in all six windows and took two complete requests per window. There was no extra passing page available from the other path. This is evidence for the fallback on these fixtures. It leaves open whether a useful newline exists on harder inputs.

## The comparison

The [previous experiment](../WP-0124/findings.md) cancelled a newline attempt at the first sign of a block restart. We needed both complete outputs to learn whether prediction could select a better one. We held the weights, guards, reader, registration tolerances and occurrence counts fixed. For each [three-page placement](layout.md), we let L keep the first eligible choice, let I take its certified horizontal alternative immediately, then ran reference A separately. L is the original first-mode path and can itself select spaces. The two predictive rules chose between L and I using one extra decoding step. No scores were fitted on these six windows.

| Rule | Four challenges, orders / 24 | Pages / 12 | Whole windows / 4 | Offset control / 6 | Historical control / 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · reference | 24 | 12 | 4 | 6 | 6 |
| I · immediate baseline | 24 | 12 | 4 | 6 | 6 |
| L · first mode | 22 | 11 | 3 | 6 | 4 |
| S · probability score | 22 | 11 | 3 | 6 | 6 |
| P · score plus restart veto | 24 | 12 | 4 | 6 | 6 |

Every failed page received zero credit for both order occurrences and all six lines. A, I and P registered 72/72 challenge lines. L and S registered 66/72. Every scheduled request returned and stopped normally. Malformed headers still failed the strict reader. No control was pooled into the challenge result. The five fresh windows share nine distinct page images, so the appearances are dependent. The historical A output matched the earlier text and token IDs. See the [full grades](../../coordination/WP-0125/results.json) and [paired reconstruction](../../coordination/WP-0125/claims.txt).

## Where prediction actually ran

The model read each window independently on L and I. The predictor saw only the original scores for the two certified choices and the next guarded score vector for each, after equality checks on the shared prefix. The [tap](probe125.py) made the decision inside I's next guard, before returning that token. The [worker](worker125.py) bound each choice to a complete output by digest before A ran. Grading happened offline. This measures actual selection between buffered outputs. Both predictions use the same two requests.

| Window | First relevant choice, L / I | Next winner, L / I | S | P | Page change relative to I |
| --- | --- | --- | --- | --- | --- |
| Near | No eligible event | — | I | I | None |
| Far | No eligible event | — | I | I | None |
| Inset near | Two spaces / two spaces | Equal | I | I | None |
| Inset far | LF / two spaces | BLOCK / 170 | L | I | S lost Maple |
| Offset | No eligible event | — | I | I | None |
| Historical | LF / two spaces | BLOCK / 279 | I | I | None |

LF denotes a single line feed. All three opportunities occurred at zero-based generated position 196. Only one fresh window and one historical control had two distinct candidates. The other four windows cannot establish a predictive advantage. In the fresh disagreement, LF ranked 19th and two spaces ranked 56th among unbanned choices. They were the first viable and first horizontal choices respectively. A [separate mask calculation](../../coordination/WP-0125/cross.txt) reconstructed all 18 captured decisions, including the same-choice case.

## Why the score lost a page

For choice b, let z be its original logit and q the next guarded softmax probability mass outside BLOCK. S chooses L when the log ratio

    gap = (z_L − z_I) + log(q_L) − log(q_I)

is positive. P first excludes a sole greedy BLOCK winner and retains I on a double restart. The [derivation](predict.md) and [frozen plan](../../coordination/WP-0125/plan.md) cover the guards, ties and abstentions. The probability of avoiding one token is only a proxy for completing a well-placed box. The decoder actually takes the highest-scoring allowed token.

For [inset far](evidence/trial-10.json), LF had an initial logit lead of 11.625 − 8.6875 = 2.9375. Only 0.101701 of its next probability mass avoided BLOCK. The next horizontal mass was nearly one. Subtracting the penalty of 2.285722 left a positive gap of **0.651778**. S retained LF even though the very next greedy choice restarted the block. For [the historical control](evidence/trial-16.json) the initial lead was 2.4375 and the penalty 3.158451. S chose I by 0.720951. The veto chose I in both.

The fresh [L output](evidence/output-9.json) opened the same coordinate box twice. I finished a single box. These excerpts preserve the line break and the two spaces.

```text
L    <BLOCK>text[214,
     <BLOCK>text[214, 170, 764, 205]<FORK>Order 703 …
I    <BLOCK>text[214,  170, 765, 205]<FORK>Order 703 …
```

The duplicate left the page with five block starts and four completed headers. The [reader](../WP-0086/headings.py) rejected it. We changed one detail at a time in memory on the two failed L pages. Replacing LF with spaces still failed. Deleting the second opening while **keeping LF** passed, as did removing the incomplete first opening. The remaining text and all four edges then passed registration. The [diagnostic](causal125.py) and [output](../../coordination/WP-0125/causal.txt) isolate the duplicate opener on these strings. They do not show what the model would generate after a different token. No modified page received credit.

## What could still be gained?

For each page p let Lₚ and Iₚ denote strict pass bits. A router choosing L for its whole window can add a passing page only where Lₚ = 1 and Iₚ = 0. We found zero such pages, and two losses on L, one on the challenges and one on the historical control. Even an oracle choosing the higher-scoring window could return at most 24/24 challenge orders and 12/12 control orders. I already reached both bounds.

On the four challenges, I used four prompt passes and 1,513 generated-token forwards. The buffered predictor used eight and 3,032. Across six windows, the comparison was six and 2,269 versus twelve and 4,550. That is **six additional prompts and 2,281 additional token forwards**. These counts exclude the common warm-up and the independent A reference. S and P share the same measured work. They are two choices over the paired returns. No latency or shared-cache result follows.

## Could a different score or cheaper implementation help?

**Changing the score.** The [source reviewer](../../agent-reports/eld-owner-probe/WP-0125/001_2026-12-30_review_eld-owner-probe.md) identified a useful bound. When BLOCK loses on both sides, at least one other token has as much mass as BLOCK on each path. Both non-restart masses are then at least 1/2. Since neither exceeds one, the gap is at least the initial LF advantage minus ln 2. For a lead above 0.69315 the score always picks LF in that regime. Neither live scored pair tested that regime. In both, a veto alone sufficed.

The [policy author](weights.md) tested a weight β on the log-mass difference. On inset far the critical weight is 2.9375 / 2.285722 ≈ 1.28515. At or above the exact threshold the score selects I. This retrospective adjustment is fragile. A BLOCK winner with probability 0.40 can face three ordinary tokens at 0.20 each. A second branch can have a digit at 0.55 and BLOCK at 0.45. The first branch has *more* non-restart mass, 0.60 against 0.55. With a positive initial lead every nonnegative weight would still prefer the restart. This constructed failure separates the mass proxy from the actual greedy choice.

**Reducing the work.** The [systems author](shortcut.md) traced why near and far never entered the comparison. The printed left edge was unchanged. Its decoded grid value was 41 on Cedar and 40 on Maple. That single token broke the required 34-token equality. Where the history repeated on inset near, the first viable substitution was already two spaces.

Under deterministic replay, an L-first procedure can finish once when both choices coincide. On the observed LF restarts, P must retain I whatever I's continuation. End L just before the restart and issue a fresh I request. Each such stop discards one prompt and 197 token forwards. Across six windows that would use **8 prompts and 2,663 forwards**, still above I. This is a calculation on recorded paths. It requires private buffering, stable replay and a complete accounting of deferred and protected cases. No shortcut, shared cache or timing experiment ran on the model.

## Decision and smallest useful next test

Return to immediate I as the research baseline and retain A as a separate reference. Keep the experimental selector reproducible here. No production change. The comparison failed the predeclared gain requirement. In addition, S lost a previously passing page.

The next informative observation would be a paired history where LF completes a fully registered page that I loses. To isolate the value of continuous scoring, seek two non-restart winners with an LF lead at most ln 2 and only one passing continuation. Keep both complete continuations, check the entire page and report whether the first different decision was a restart, a plausible but wrong coordinate or a later failure. A single such example would disprove the claim that these paths never offer a rescue. A proposed rule would still need a prospective comparison including unchanged controls. Further retuning on this sample cannot establish a gain.

[Assignment](../../coordination/WP-0125/assignment.md) · [CPU diagnosis](../../coordination/WP-0125/alternatives.md) · [Three-page brief](brief.pdf). Source `7fdde92d9f31966281f469ac055f8bc04a79f6de`, [one-use release](../../coordination/WP-0125/release.json) `8faee5c984d0e91f813cf36e67bc076866fea7cc`, native evidence `a2f93f546178cdb8e43d011ea050c423752cdf5c`, grades and diagnostics `65494a6206c26db90e62c87de17acdd73d8b77a1`. The GPU was returned after 18/18 slots. No other inference is open.
