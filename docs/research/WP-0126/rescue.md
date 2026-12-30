# Can a line feed save the page where it appears?

[WP-0125](../WP-0125/findings.md) measured a change of preference at the first comma of an order box. For the same left position, a following order printed at baseline 224 points drew a line feed (LF) and a restart. At 604 points both rules chose spaces. Could an intermediate placement produce a registered page only on the LF path? If so, what does the continuous score add to a simple veto?

## Separate preference from evidence of a rescue

Use the [frozen fork and guard definitions](../../coordination/WP-0125/plan.md) and [one-step calculation](../WP-0125/predict.md). Each window provides complete first-mode L and immediate horizontal I paths, reference A and two recorded selections over L and I. The first eligible position $j$ is zero-based. For the common pre-edit vector $z$ of 129,280 float32 logits, the displayed lead is $d=z_{201}-z_h$ where ID 201 spells LF and $h$ is I's horizontal whitespace ID. This descriptive margin exists even when L already chose $h$.

| Archived Maple baseline, points | LF logit | Two-space logit | Lead | L and I next winners |
| --- | ---: | ---: | ---: | --- |
| [224](../WP-0125/evidence/scores-9.json) | 11.625 | 8.6875 | +2.9375 | BLOCK and ID 8778 |
| [604](../WP-0125/evidence/scores-6.json) | 9.25 | 11.0625 | −1.8125 | ID 16704 on both |

At both endpoints $j=196$ and $h=262$. At 604 the LF continuation is unobserved. Even opposite signs imply no monotonicity, continuous interpolation or intervening eligible pair. Changing a line position can break the repeated history entirely.

Count a supported pair only for an emitted single LF versus a distinct certified horizontal whitespace choice with both next decisions unforced, free of repeat bans, unedited and outside the protected controls. A missing fork, same choice, unsupported separator or protected follow defers to I. All page differences remain visible. Missing or inconsistent evidence stops the diagnostic before totals. A missing vector cannot stand in for an equal choice.

## When the continuous score matters

On branch $s$ in $\{L,I\}$ let $t_s$ maximize its guarded next logits $x_{sk}$, breaking ties by lowest token ID $k$. For block marker $B=128828$ write

$$
q_s=\frac{\sum_{k\ne B}\exp(x_{sk})}{\sum_k\exp(x_{sk})},\qquad
g=d+\log q_L-\log q_I.
$$

Soft S takes L when $g>0$, otherwise I. Primary P excludes a sole BLOCK winner, keeps I for two restarts and uses S when both avoid BLOCK. V is the [LF-first veto](../WP-0125/weights.md#what-the-veto-buys) without the continuous score. It takes L unless L restarts. Outside the supported domain V follows I.

When neither winner is BLOCK, a single non-block token has mass at least that of BLOCK on each path. Thus $1/2\le q_s\le1$. L preceded I in the certified ordering, so $d\ge0$. It follows that

$$
g\ge d-\ln 2,\qquad
P\ne V \iff t_L\ne B,\ t_I\ne B,\ g\le0
$$

on supported pairs. Consequently $d\le\ln2$ with two non-restarts is necessary for a change. This is the bound proposed by [eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0125/001_2026-12-30_review_eld-owner-probe.md#limits-on-interpretation). A veto reversing S because L restarted is a different observation.

**Constructed change.** Set $d=0.125$. Give a digit logit zero on both paths, BLOCK logits −0.01 and −10 on L and I, and all other logits −1000. Both digits win. Then $q_L\approx0.5025$, $q_I\approx0.99995$, $g\approx-0.563$ and P takes I while V takes L. Swap the two BLOCK logits. The same initial lead and winners now give $g>0$, so P agrees with V. Even a genuine decision change need not improve registration.

## Measuring benefit without cancelling losses

For route $a$, let $R_{ap}$ be the frozen strict pass bit of page $p$ numbered 1–3 in its window. A gain over I has $R_{ap}=1,R_{Ip}=0$, a loss the opposite. Each failed page loses two orders. Count an available LF rescue only for an L gain on a supported pair. The fork page is the number of PAGE markers before $j$. Test its membership in that gain set separately. An L gain on page two and loss on page three can leave totals unchanged. Choosing L accepts both outcomes.

Report challenges over 12 pages, 24 order occurrences and four windows. Each control separately contributes three pages, six occurrences and one window. Keep all abstentions. Require a normally stopped, loop-free complete window. Report eligible windows, then both non-restarts (`quiet`), then small leads and actual changes among those quiet pairs. A denominator of zero means untested. `None` marks unavailable diagnostics. V uses the grades of its selected complete branch. It never changes the live record.

The smallest positive observation is one supported fork page passing only on L. To credit the score over V requires a real change to I that saves a passing page V would lose. To favor P over I requires at least one challenge page gained and no lost page or window anywhere, controls included. A single regression defeats that claim. Keep I otherwise. The shared page images and synthetic placements support no population or timing inference.

## Reproduction

Use CPython 3.12 at the repository root. The [diagnostic](rescue126.py) checks paired receipts and replays the unmodified predictor. It accepts the frozen summary’s page grades. Predecessor code and evidence are pinned at `ce4a27d55cbcfe50d5a084a531040ca1a4c0928b`. The [tests](rescue126_test.py) use only WP-0125 and constructed values.

```sh
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/rescue126_test.py
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/rescue126.py WP-0125
```

After the new summary and paired evidence exist, omit the argument to read WP-0126. Case labels follow the L slots in the supplied data.
