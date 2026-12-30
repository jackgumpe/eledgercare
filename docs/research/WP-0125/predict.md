# Can one next score protect a good line feed?

Immediate rule I takes the first distinct certified horizontal alternative. It recovered all 24 orders on the [four previous challenges](../WP-0124/findings.md). The [first logits alone](../WP-0124/gates.md) could favor a line feed (LF) even when the next winner would restart the block. Can two real next distributions identify a useful LF without giving those failures back?

## Predicting one transition

At the first eligible zero-based position $j$, use a common prefix of $j$ generated token IDs and common original logits. Consider only the first-mode single LF (L) and I’s distinct certified horizontal whitespace (I). Let $z_s$ be the original logit for side $s\in\{L,I\}$, before policy edits. After appending that side's token, $x_{sk}$ is its next logit for token ID $k$ after both native guards, with exclusions at $-\infty$. There are 129,280 IDs starting at zero. The block marker is $B=128828$.

The caller checks the [opportunity and certificate](../WP-0124/immediate.md), exact pairing, unforced next decisions, no next repeat bans or policy edits and no next control winners except $B$. Outside this domain retain I, including I’s own abstentions. Malformed evidence is an error. [decide](predict125.py) sees only the four numerical inputs.

At unit temperature let $q_s$ be the mass of every next token except $B$. Define

$$
q_s=\frac{\sum_{k\ne B}\exp x_{sk}}{\sum_k\exp x_{sk}},\qquad
g=z_L-z_I+\log q_L-\log q_I.
$$

The common partition at the fork cancels, so $g$ is the log ratio of the two weights $\exp(z_s)q_s$. These weights proxy choosing a separator and avoiding a restart in **sampled** two-step decoding. They also count wrong numbers, words and other non-block tokens. The actual continuation is greedy.

The diagnostic `soft` chooses L only for $g>0$. Let $t_s$ be the lowest ID maximizing $x_{sk}$. The primary `pick` chooses L exactly when

$$
t_L\ne B \,\land\, (t_I=B \,\lor\, g>0).
$$

Thus if just one greedy continuation restarts, the other wins regardless of mass. If neither restarts, use `soft`. If both restart keep I and record the failure. Under the caller's assumptions the winners are the actual greedy decisions. In an open comma field a new block before the decimal permanently breaks the [strict header](../WP-0086/headings.py#L27-L32). This proves exclusion of a sole immediate restart. The returned branch is selected intact without consulting later text or grades.

## Computing the score

For each side suppress $s$ and set $m=\max_{k\ne B}x_k$, $a=\sum_{k\ne B}\exp(x_k-m)$ and $d=(x_B-m)-\log a$. With finite non-block support, $1\le a\le129279$. Dividing both sums by $\exp(m)a$ gives

$$
\log q=-\log(1+\exp d)=-\max(0,d)-\log(1+\exp(-|d|)).
$$

Every exponent in the last form and in $a$ is nonpositive. `fsum` accumulates the shifted masses and gap, and `log1p` preserves small corrections. A masked block gives zero log penalty. With only a block and two other scores at $10000,-10000,-10000$, the log penalty is approximately $-20000+\log 2$, finite even when $q$ itself underflows. The comparison uses the computed binary64 gap with no tolerance. A score rounded to a tie goes to I in `soft`. Arithmetic outside representable range, no finite non-block support, invalid lengths, NaN and positive infinity are rejected. The calculation takes linear time and storage in the vocabulary size.

## Five archived decisions

At $j=196$ the [paired check](predict125_test.py) matches the initial LF records and horizontal certificates, verifies prefixes and reconstructs the next masks. Only EOS 1 was removed on page two. A separate 55-digit decimal computation sums the unshifted masses. The table uses natural logarithms. Every L winner was $B$ and every I winner a number. All five $\log q_I$ values were between $-8\times10^{-14}$ and zero.

| Window | $z_L-z_I$ | $\log q_L$ | $g$ | Soft | Primary | I next text |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Near | 2.6875 | −2.650100 | +0.037400 | L | I | 196 |
| Far | 5.6875 | −3.822381 | +1.865119 | L | I | 409 |
| Inset near | 4.4375 | −2.733383 | +1.704117 | L | I | 245 |
| Inset far | 3.0000 | −3.298207 | −0.298207 | I | I | 474 |
| Historical control | 2.4375 | −3.158451 | −0.720951 | I | I | 279 |

On near, $q_L\approx0.07064$. The LF's initial advantage still outweighed the non-restart penalty. Soft would select the restart on three of four challenges. Primary agrees with I at all five forks. Offset had no eligible fork. The LF records are cancelled G attempts, so this comparison establishes next choices only. It supplies no new LF window scores.

## What could change the decision?

A horizontal restart with a correct LF continuation can give a gain. A silent horizontal error can also yield a gain if both next winners avoid $B$ and $g>0$. Conversely, an LF can begin a viable decimal and still lose. As [the prior systems author showed](../WP-0124/forks.md#the-smallest-separation), on the old far page hold both next vectors fixed with top coordinate 410. A later bottom of 440 projects to 539.099 points and 499 to 611.387 against a target of 539.4 with eight points tolerance. Swapping those suffixes swaps the passing branch without changing any input to `decide`. The prediction cannot guarantee registration.

Use both complete, privately buffered paths per [scheduled window](../../coordination/WP-0125/assignment.md). Record the decision before grading. For page occurrence $p$ let $L_p,I_p$ be its strict pass bits and $r_p$ the bit for choosing L on its whole window. The gain in passed pages is $\sum_p r_p(L_p-I_p)$. A possible rescue requires $L_p=1,I_p=0$. Count such pages separately from rescues taken, missed or offset by losses on the same window. If I passes every page there is no gain available. If L could rescue a page but the rule retained I, distinguish an eligibility fallback, a block exclusion and a score decision.

Advance only with a gain over I on the four challenges and no lost passing page including either control. Keep A as reference. Count every abstention, each rejected page as zero orders, and all failures. Require all three passing pages, a normal stop and no loop for a complete window. Denominators are 24 orders, 12 pages and four challenge windows, then six orders, three pages and one window per control separately. No gain or any regression favors retaining I. Both paths cost work even on identical outputs. Compared with I alone the buffered comparison adds one L prompt and its token forwards per window. It needs no third prediction pass. No speed or general accuracy inference follows.

Reproduce the five old pairs and numerical controls with `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/predict125_test.py`. The [manifest](../../coordination/WP-0124/SHA256SUMS) at `76e5a19c2828c70141a4c462a04816cb63d9ed2e` pins abort slots 0, 3, 6, 9 and 15 and I slots one higher. All preceding eligibility, [mask and budget](../WP-0118/policy.md#decision), [witness](../WP-0123/select.md) and [registration](../WP-0118/layout.md) definitions apply at that revision.
