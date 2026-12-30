# Can a stronger restart penalty replace the veto?

**Retain immediate I.** On inset far the soft rule preferred a line feed (LF) whose next greedy token restarted the block. The veto saved that page. Across the four challenges I already passed every page. A better choice among these two returns could at most tie it.

## Why soft lost two orders

At the common first opportunity, let $L$ be first mode choosing LF 201 and $I$ the distinct certified horizontal alternative, here two spaces 262. Let $z_s$ be the original logit of side $s$ and $x_{sk}$ its guarded next logit for token $k$ among 129,280 IDs starting at zero. Write $B=128828$ for BLOCK, $t_s$ for the greedy next ID (lower ID wins ties) and

$$
q_s=\frac{\sum_{k\ne B}\exp(x_{sk})}{\sum_k\exp(x_{sk})},\qquad
d=z_L-z_I,\qquad c=\log(q_I/q_L).
$$

The [unit-weight soft rule S](predict.md) chooses L when $d-c>0$. At position 196 in [inset far](evidence/trial-10.json), LF ranked 19th and two spaces 56th. The initial lead was $11.625-8.6875=2.9375$ logits. The next non-restart masses were 0.101701 and nearly one. The ratio $e^d q_L/q_I$ was still 1.919, giving L a log advantage of 0.651778. The problem is that $q_L$ credits **every losing token** when BLOCK wins.

[L's actual output](evidence/output-9.json) opened `<BLOCK>text[214,` twice. Only the second header closed. The [diagnostic](../../coordination/WP-0125/causal.txt) found that changing the LF alone left the page broken. Removing either duplicate opener passed. No modified output received credit. The [I path](evidence/output-10.json) supplied top 170 and registered both orders. S lost that page. Primary P excluded L because $t_L=B$ and $t_I=8778$.

## How much can a weight change?

For weight $w\ge0$, choose L when $d-wc>0$, exactly the comparison of $e^{z_s}q_s^w$. The certified search visits L before I, so $d\ge0$. If $c>0$ the switch to I occurs at $w_*=d/c$, including equality. For $c=0$ only $d$ matters. For $c<0$, L wins unless $d=w=0$.

| Pair | $d$ | $c$ | $w_*$ | S | Weight 1.5 | Weight 2 |
| --- | ---: | ---: | ---: | --- | --- | --- |
| WP-0125 inset far | 2.9375 | 2.285722 | 1.285152 | L | I | I |
| WP-0125 prior control | 2.4375 | 3.158451 | 0.771739 | I | I | I |
| WP-0124 near | 2.6875 | 2.650100 | 1.014113 | L | I | I |
| WP-0124 far | 5.6875 | 3.822381 | 1.487947 | L | I | I |
| WP-0124 inset near | 4.4375 | 2.733383 | 1.623446 | L | L | I |
| WP-0124 inset far | 3.0000 | 3.298207 | 0.909585 | I | I | I |
| WP-0124 prior control | 2.4375 | 3.158451 | 0.771739 | I | I | I |

Only the first two rows have complete paired L and I returns here. The archive supplies next decisions from cancelled LF attempts, with the same prior control scores repeated. Weights 1.5 and 2 are retrospective illustrations. **No nonnegative weight guarantees avoidance.** Give L next masses 40% on BLOCK and 30% each on two other tokens. Give I 45% on BLOCK and 55% on a digit. Then $q_L>q_I$, yet only L restarts. For any $d>0$ all weights pick L. Arbitrarily small positive tails on other tokens preserve these strict inequalities.

## What the veto buys

P chooses I if L restarts, L if only I restarts and S otherwise. Two rules can omit scoring. $V_L$ keeps L unless L restarts. $V_I$ keeps I unless only I restarts. Both keep I on two restarts. **Every measured distinct pair above had just L restart.** P, $V_L$ and $V_I$ all choose I. No continuous score decided P on these pairs.

[Reviewer /001](../../agent-reports/eld-owner-probe/WP-0125/001_2026-12-30_review_eld-owner-probe.md#limits-on-interpretation) identified the remaining restriction. When neither branch restarts, each winner carries at least the BLOCK mass. Thus $q_s\ge1/2$, $c\le\ln2$ and $d-wc\ge d-w\ln2$. At unit weight a lead above 0.693147… forces P to keep L in this case. Smaller leads permit either choice. With two digit winners, $q_L=0.51$, $q_I=0.99$ and $d=0.3$, P chooses I. Interchanging the masses gives L. No observed pair tested that distinction.

## Decision and next test

On WP-0125 near, far and offset there was no fork. Inset near already chose two spaces. All routes therefore default to I there. Across the four challenges S retained 22/24 orders, 11/12 pages and 3/4 windows. P, I and reference A each retained 24, 12 and 4. The alternate weights and both veto defaults also select I throughout. Offset and prior each score 6/6 orders, 3/3 pages and 1/1 window for all these routes. I used four challenge prompts and 1,513 token forwards. The buffer used eight and 3,032. Offline rerouting proves no time saving. No branch can supply an additional passing page where I is already perfect.

A decisive fresh case for scoring would have two non-restart winners, a distinct eligible LF, $d\le\ln2$ and exactly one passing continuation. For example, if LF alone registers the order and $d>c$, P and $V_L$ gain a page over I. If I alone passes, they lose it. A sole I restart with a correct LF would support the veto alone. Compare complete registered paths over three pages and six orders per predeclared window. Count abstentions and failed pages, require a normal complete window, and reject any loss of an I success. No such experiment is released.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/weights125.py`. The [check](weights125.py) uses the coordinator's [decimal partition and pairing audit](claims125.py), [fixed grades](../../coordination/WP-0125/results.json) and [plan](../../coordination/WP-0125/plan.md) at `65494a6206c26db90e62c87de17acdd73d8b77a1`.
