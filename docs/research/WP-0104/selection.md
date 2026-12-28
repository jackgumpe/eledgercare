# Should the decoder try every available pair?

The previous [whole-window comparison](../WP-0103/findings.md) found no predictive win over serial. Selecting fewer attempts is an independent branch. It changes **where** the decoder speculates. Grouping or dispatch changes **how much each attempt costs**. We should test their interaction. This note replays saved synthetic IDs on CPU and constructs explicit, falsifiable cost examples. It contains no new inference time.

## Recompute the walk

Use [the one-follower proposal](../WP-0101/proposal.py) and [its proof and independent oracle](../WP-0101/oracle.md). At a start after $t$ committed IDs, take the last at most 1,024 IDs. Search for the longest matching suffix of length two through eight, breaking ties toward the latest occurrence that has a known following token. If the length is below $k$, take one ordinary step. Otherwise try its follower. Test every integer $k$ from 2 through 8. Setting $k=2$ restores the observed policy.

A hit advances two decisions. A discarded guess or abstention advances one. Both first-row stop and second-row stop terminate without an additional start. Only prefix IDs enter the decision. Reveal the actual next choice after choosing the action. Given the same committed prefix, abstention keeps the next actual choice. An attempt keeps that choice and advances an additional choice only on a verified hit. Induction thus tiles the same target sequence, **conditional on exact verification**. The replay proves path counts on the saved target. A different projection shape or stale branch could change real choices and invalidate that assumption.

Example with four emitted copies of ID 7 followed by stop. At $t=3$ two earlier matching IDs have a known follower, so $k=2$ guesses 7, hits and reaches stop on row two. With $k=3$ the third step is single. It now reaches $t=4$, proposes 7 and discards the draft at stop. Removing a hit can expose another attempt.

| Minimum match | Short attempts | Hits | Discards | New starts with a guess | Dense attempts | Hits | Discards | New starts with a guess |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2, observed | 73 | 37 | 36 | 0 | 1,326 | 981 | 345 | 0 |
| 3 | 44 | 34 | 10 | 23 | 1,146 | 921 | 225 | 248 |
| 4 | 35 | 26 | 9 | 13 | 1,003 | 821 | 182 | 126 |
| 5 | 26 | 19 | 7 | 14 | 894 | 670 | 224 | 198 |
| 6 | 19 | 14 | 5 | 6 | 715 | 654 | 61 | 132 |
| 7 | 14 | 9 | 5 | 9 | 675 | 530 | 145 | 501 |
| 8 | 9 | 5 | 4 | 1 | 551 | 493 | 58 | 64 |

“New” counts attempted positions absent from the original attempt set. On dense, filtering old attempts of length at least six would retain 711. The actual replay attempts 715, of which only 583 are in common. The same issue applies to a future overlap histogram measured only on original attempts. Going from six to seven even increases discards from 61 to 145. Raising the cutoff need not improve the trade.

## Where does the preferred policy change?

Let $D$ be the number of post-first-choice decisions including stop. It is 210 on short and 2,878 on dense. Let $B_k,H_k$ be attempts and hits. For a simplified model, an ordinary decoder round costs $v>0$ ms. Attempting a pair adds $u$ ms to a round. A hit avoids one subsequent round. $F$ ms is fixed incremental predictor cost, and $A$ is the full serial mean in ms. Hold these quantities constant within a window. Because there are $D-H_k$ rounds, the predicted time difference from serial is

$$
G_k=F+B_k u-H_k v.
$$

This is an assumption about exposed elapsed costs including packing and disposal. GPU execution and host submission can overlap. Durations of individual calls need not add. With $F=0$, minimize the gap by maximizing $H_k-zB_k$ for $z=u/v$ against serial's zero. Intersect the pairwise linear inequalities. For example on dense the tie between three and six is $(921-654)/(1146-715)=267/431$. Every other candidate must also be compared. At an endpoint the adjacent choices tie.

| Window | Minimum match 2 | Minimum match 3 | Minimum match 6 | Stay serial |
| --- | --- | --- | --- | --- |
| Short | 0 to 3/29 | 3/29 to 17/22 | Never | Above 17/22 |
| Dense | 0 to 1/3 | 1/3 to 267/431 | 267/431 to 654/715 | Above 654/715 |

For instance at $z=0.8$ dense six earns $654-0.8(715)=82$ round equivalents. Short stays serial. At $z=0.5$ dense three earns 348, beating six at 296.5. A common positive $F$ reduces every predictive score by $F/v$ relative to serial. A different implementation may change that ranking. When $v=0$ and $F,u\ge 0$, no positive benefit is possible under this model.

## Can a different cutoff alone close the measured gap?

Under constant costs fitted to the four-request means, **none of these cutoffs closes it**. This conditional negative result has a narrow margin on dense. Assume $F\ge0$ is unchanged and $0\le Dv\le A$ because serial also pays nonnegative common costs. Use the observed $G_2$ for the original predictor P or the changed predictor C separately. Eliminate $u$ using $G_2=F+B_2u-H_2v$. Then

$$
G_k=\frac{B_k}{B_2}G_2+
\left(1-\frac{B_k}{B_2}\right)F-
\left(H_k-\frac{B_k}{B_2}H_2\right)v.
$$

On these paths $B_k\le B_2$ and $H_k/B_k\ge H_2/B_2$. Thus setting $F=0$ and $v=A/D$ gives a lower bound for each observed window. The [offline check](check.py) uses exact rational arithmetic, verifies all 14 counts against the original clock and identity controls where applicable and reports all bounds. It uses the positive part of the last coefficient for the general bound.

Dense C has $G_2=10{,}913.836$ ms, $A=127{,}605.966$ ms and $A/D=44.3384$ ms. At six, substituting the counts leaves at least **341.305 ms** per request. Starting from P leaves at least 1,472.751 ms. Even in this favorable C scenario a pair improvement above $341.305/715=0.477$ ms is needed for a win. The unfiltered C threshold is 8.231 ms. Neither number measures a kernel cost. The 341 ms modeled margin is far smaller than the observed multi-second spreads. Fitting the four individual triples instead yields lower bounds of −1,517, −806, +1,846 and +1,843 ms. A negative lower bound permits a win without predicting one.

## A counterexample that changes the decision

Use $v=40$ ms and $F=0$ on dense. The serial common work is $A-2878v>0$. Fitting C gives $u=(G_2+981v)/1326=37.8234$ ms. The constant-cost case puts six **883.735 ms behind** serial. Now make the premium 2 ms cheaper whenever the known suffix length is at least six, and $2(711/615)$ ms dearer otherwise. The original path has 711 long and 615 shorter matches, so the cost changes cancel exactly. The observed A and C means remain identical. Every attempt on the new path gets the discount, so the new gap is $883.735-2(715)=-546.265$ ms. Six now **beats serial** in the constructed model. Both schedules use only information available at the attempt. Neither cost law is measured.

## How to decide

Compare the broad policy and one selective challenger using the same verifier, then cross both with a candidate two-row implementation. Keep $k=3$ short and $k=6$ dense as discovery probes. Preserve serial A and both P and C baselines, full recovery checks, failed runs and synchronized disposal. Recompute proposals on each path, including the newly exposed positions. Also test the same fixed policy on both windows when estimating portability. Count physical rows, hits, misses, first callback and complete-request time. A lower discard count with no net time saving falsifies the speed argument on that workload. Separately measure whether an implementation changes which policy is best. These windows have been used for selection. Any general claim requires independently chosen, longer documents.

The [executable reconstruction](check.py) replays the [WP-0103 evidence](../WP-0103/evidence) using both the deployed proposal and the independent prefix search. The operative sources are pinned to the [parent revision](https://github.com/jackgumpe/eledgercare/tree/b76ed94986a86f0ba99654179a5bfe48362c5792).
