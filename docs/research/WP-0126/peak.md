# Does the strongest non-restart token predict a better branch?

No decision changed from S on these six archived windows. Three times the peak score favored an LF path for a token that path never emitted at the scored step. Immediate spacing I passed every page.

## What the alternative measures

Use the [registered pairs and grades](../../coordination/WP-0126/plan.md) at `43426695815a8232cf23ccd8bb7859faad010517`. Retain the [fork, guards and deferrals](../WP-0125/predict.md). At a supported shared fork let $d=z_L-z_I$ be the LF minus horizontal logit. After the first choice in each branch $b$, let $w_{bt}$ be its guarded logit for token ID $t$ (masked entries $-\infty$). With natural logs, unit temperature and BLOCK ID $B=128828$, define

$$
u_{bt}=\frac{\exp(w_{bt})}{\sum_j\exp(w_{bj})},\quad
q_b=\sum_{t\ne B}u_{bt},\quad
p_b=\max_{t\ne B}u_{bt},\quad
c_b=p_b/q_b.
$$

The denominator covers all 129,280 IDs, including BLOCK. S uses total mass and K uses the peak. Substitution gives

$$
g_S=d+\ln(q_L/q_I),\qquad
g_K=d+\ln(p_L/p_I)=g_S+\ln(c_L/c_I).
$$

Each takes L only at a strictly positive gap, otherwise I. Deferrals keep I. Thus concentration can move the gap in either direction. K ranks the best non-restart two-token extensions, yet returns an entire unchanged branch. Its peak is emitted only if it beats BLOCK under the native greedy rule, breaking ties by lowest ID. V vetoes L if its next winner is BLOCK and takes L otherwise on eligible pairs. Primary P agrees with V except that it uses S when both avoid BLOCK.

## Where the paths disagree

[Replay](peak126.py) uses [validated prefixes and masks](rescue126.py) and [frozen outcomes](../../coordination/WP-0126/results.json). All five distinct pairs fork at zero-based position 196 on page 2, IDs 201 and 262. At 197 every L scores ID 30 but emits BLOCK. Every I emits its scored ID. Gaps in nats are rounded for display.

| Window | d | Peak L / I | I ID | S gap | K gap | K and S |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| y404 | 4.1875 | .022664 / .706255 | 18573 | +.872 | +.748 | L |
| y424 | .8125 | .025676 / .499462 | 18822 | −2.497 | −2.155 | I |
| y444 | 6.46875 | .032611 / .598292 | 20964 | +3.411 | +3.559 | L |
| y464 | 3.5 | .030892 / .543831 | 21154 | +.255 | +.632 | L |
| prior | 2.4375 | .034877 / .695378 | 18085 | −.721 | −.555 | I |

For y464, $q_L=.038986$ and $q_I\approx1$. The small surviving LF mass is more concentrated (.7924 vs .5438), adding .3764 to the gap even as BLOCK commands .9610 of the LF distribution. K switches from V, P and I on y404, y444 and y464, losing Maple on each and gaining nothing. Offset has no fork and all defer to I. Prior keeps I.

| Population and rule | Orders | Lines | Pages | Windows | Prompts | Token forwards |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Challenges I | 24/24 | 72/72 | 12/12 | 4/4 | 4 | 1512 |
| Challenges V or P | 24/24 | 72/72 | 12/12 | 4/4 | 8 | 3048 |
| Challenges K or S | 18/24 | 54/72 | 9/12 | 1/4 | 8 | 3048 |
| Offset I | 6/6 | 18/18 | 3/3 | 1/1 | 1 | 378 |
| Offset each buffered rule | 6/6 | 18/18 | 3/3 | 1/1 | 2 | 756 |
| Prior I | 6/6 | 18/18 | 3/3 | 1/1 | 1 | 378 |
| Prior each buffered rule | 6/6 | 18/18 | 3/3 | 1/1 | 2 | 762 |

Only strict passing pages earn orders and lines. Work charges both full paths per buffered rule even on deferral, excluding warm-up and A. These are logical counts on existing records. The challenges share both flanking pages.

## A switch can make the decision worse

Construct next probabilities in order BLOCK then three ordinary tokens. Let L have (.60, .39, .008, .002), I have (.10, .34, .30, .26) and $d=.125$. Then $g_S=.125+\ln(.40/.90)=-.686$, but $g_K=.125+\ln(.39/.34)=+.262$. K alone among these rules takes the restarting path. If that restart duplicates a header and I completes a valid page, K loses the page. This disproves a guarantee that the peak will prevent such errors. Both inequalities survive sufficiently small added tail mass.

Retain I. A fresh paired case with opposite gap signs, both greedy winners ordinary and unequal fork-page grades would isolate concentration from restarts. A benefit over I requires an added challenge page without any page or window loss anywhere, with complete pairs and controls. These observations already falsify that benefit here. No new rule qualifies from this retrospective check.

Reproduce from the repository root with `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/peak126.py`.
