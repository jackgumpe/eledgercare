# Can the OCR decoder use its own text to get ahead?

**It recovered correctly throughout both synthetic windows. It was slower in five of six timed pairs.** Even on the dense window, where 981 of 1,326 guesses were right, prediction removed 34.09% of decoding rounds while increasing the number of positions processed per layer by 11.99%. Median paired elapsed time rose 10.91% there and 11.45% on the short window. Keep the serial comparator and investigate the work inside each two-row attempt before scaling this implementation.

## What makes a guess safe?

The [earlier verifier](../WP-0100/primed/findings.md) used seven supplied guesses. The question here is whether a decoder can find its own guesses, discard a wrong branch and keep doing that throughout a window. The comparator uses the same native Linux generator, completed summaries, ordered Entmax, graph lifetime and observers with no guesses. [Plan](../../coordination/WP-0101/plan.md) and [independent proposal rule](oracle.md) fix the experiment before the run. The [state argument](../../coordination/WP-0100/plan.md) and [stopping conditions](../WP-0097/amendment.md) at `6aedb22bb193d47b62241bb041e3f895c3027924` still apply.

Let $x_0,\ldots,x_{t-1}$ be the $t$ IDs emitted so far. The first ID comes from the prompt. Let $b=\max(0,t-1024)$ be the earliest index the predictor may see. It finds the lexicographically greatest pair of length $L$ and endpoint $e$ such that

$$
2\le L\le 8, \qquad b\le e-L, \qquad e+k\le t, \qquad
(x_{e-L},\ldots,x_{e-1})=(x_{t-L},\ldots,x_{t-1}).
$$

The rule takes the longest suffix, breaking ties by recency. It proposes only $d=x_e$, or abstains if no match exists. With either $k=1$ or $k=2$ known followers, $e<t$. No future ID, prompt text, remaining length or saved answer enters [lookup](proposal.py). A history spans pages within one request and resets between requests. Requiring two known followers can remove only the endpoint $t-1$. A match there needs $x_{t-1}=x_{t-2}$. Neither reference has adjacent duplicates, so both policies must agree by induction if the outputs agree. After three copies of ID 7, only the one-follower rule predicts 7. This counterexample is why we cannot rank the policies on the measured windows.

Write $F(C,u)=(C_1,h_1)$ for advancing cached state $C$ with the last emitted ID $u$, and $G(x,h_1)=a$ for the guarded greedy choice on prefix $x$. The [two-row operation](../WP-0100/transaction.py) also stages $F(C_1,d)=(C_2,h_2)$. If $a=d$ and the generator continues, the serial input to the next step is exactly $d$. Reuse $C_2,h_2$ and evaluate $G$ on the extended prefix. If $a$ differs, discard the second branch and advance from $C_1$ with the actual choice, or stop. A first-row stop never publishes a draft. This argument assumes the numerical rows, guards and all retained state match serial, and rejected work cannot change them. Under those conditions induction over rounds gives the same sequence. Finite checks challenge the assumptions. They cannot prove them for unobserved states or other documents.

For example, at zero-based choice 70 of the short window a length-two match offered ID 128828 from index 23. The guard and model chose page marker 128827. After the discard, the decoder handled the new page, abstained once and got the next guess right at choice 72. A corrupt page coordinate could preserve text for a step and still spoil later routing.

## Where did the work go?

Count $D$ post-prompt decisions through the stop, $S$ abstentions, $B$ guesses, $H$ hits and $X=B-H$ discarded guesses. A hit verifies two choices, a miss or abstention just one. The rounds partition the decisions. Each attempt processes two physical positions in each layer, even when only one survives.

$$
D=S+B+H, \qquad R=S+B=D-H, \qquad P=S+2B=D+X.
$$

Here $R$ counts rounds of work in the decoder body and $P$ counts positions processed per layer. They exclude the 827-position prompt. The outer generator still calls its wrapper in order for every cached input and evaluates the vocabulary head for all $D+1$ choices including the first. The wrapper can return a prepared row on a hit. A smaller $R$ alone says nothing about GPU time.

| One predictive request | $D$ | $S$ | $B$ | $H$ | $X$ | $R$ | $P$ | Visits across 12 layers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short, w09, pages 25–27 | 210 | 100 | 73 | 37 | 36 | 173 | 246 | 2,952 |
| Dense, w02, pages 4–6 | 2,878 | 571 | 1,326 | 981 | 345 | 1,897 | 3,223 | 38,676 |

The short window accepted 50.68% of guesses. Rounds fell by 17.62% and positions increased by 17.14% relative to 210 serial steps. Dense accepted 73.98% of guesses. Its 981 hits removed 34.09% of rounds, while 344 wrong guesses and a stop on the first row added 11.99% to positions. The short request ended on an abstention. The proposal never drafts the stop ID. Requiring two known followers produced the same guesses and abstentions as requiring one, so only the latter entered timing.

## What happened across page changes and repeated misses?

All eight audits completed before timing. For each window two serial controls and both prediction rules agreed on the prompt and output, streamed IDs, stop, guard history, refreshes and final text, including the pinned [short](../WP-0092/evidence/output-25.json) and [dense](../WP-0092/evidence/output-18.json) serial outputs. The current serial controls also supplied the numerical reference. Each audited request has 211 or 2,879 pairs of raw and guarded vocabulary digests and 210 or 2,878 hidden-row digests. The retained records agree within each window.

The [sampling plan](design.py) compared the cache, page coordinates, masks, routing and summaries across all twelve layers at 17 short and 22 dense positions per audited request, including the final position. For each policy, 3 of 7 staged samples on short and 6 of 10 on dense were subsequently accepted. Those agreed with the retained snapshots. Full history was not hashed between samples. Agreement is on this checkpoint, startup, build and these synthetic inputs. It does not establish OCR accuracy against independent labels.

The following breakdowns describe the one-follower audit after the fact. They were not used to select the policy or timing slots.

- **Reuse after correction.** In the [short audit](evidence/trial-2.json) the longest hit run was six. Eight of 36 misses led immediately to another guess, all eight correct. In the [dense audit](evidence/trial-6.json) 155 of 344 ordinary misses led directly to a hit, three to another miss and 186 to a single step. The longest run of hits was 14. At choice 1,919 the draft 128828 lost to the page marker. At 1,920 a new match proposed 128828 and won. The last guess, at 2,878, lost to the stop ID.
- **History expiry.** At starts strictly above 1,024, the dense audit recorded 704 hits, 234 ordinary misses, 210 singles and the first-row stop. The hit starting exactly at 1,024 covers two decisions. Counting by round start keeps it out of this subgroup.
- **Earlier pages.** Treat a page marker as opening its page. A source ID comes from an earlier page if another marker lies strictly after the source and before the guess. On short, 35 of 49 such guesses hit, compared with 2 of 24 from the same page. On dense, 412 of 525 hit from an earlier page and 569 of 801 from the same page. Suppressing same-page guesses would change later starts. These counts cannot predict the result of that change.

## Did the full request get faster?

In each fixed pair A is serial and B is a complete one-follower request. Compute $100(T_B/T_A-1)$ from unrounded nanoseconds. A positive change means more elapsed time. The clock ran from image rendering through synchronized cleanup with fresh per-request graph sets and streams. It includes guards, observers, capture, lookup, streaming and branch disposal. It excludes resident model loading, verification after the call and evidence writes. The [timing slots](evidence/) omit hidden and score hashing and sampled snapshots on both sides. They still check outputs, guards, physical visits, callbacks, stops and refreshes.

| Pair | Window | Ran first | Serial seconds | Predictive seconds | Change |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Short | Serial | 9.481 | 10.676 | +12.61% |
| 2 | Short | Predictive | 11.426 | 11.045 | −3.33% |
| 3 | Short | Predictive | 9.565 | 11.115 | +16.21% |
| 4 | Short | Serial | 9.858 | 10.871 | +10.28% |
| 5 | Dense | Serial | 119.969 | 132.166 | +10.17% |
| 6 | Dense | Predictive | 120.317 | 134.343 | +11.66% |

| Window | Total serial (s) | Total predictive (s) | Median paired change | Faster pairs |
| --- | ---: | ---: | ---: | ---: |
| Short | 40.329 | 43.708 | +11.45% | 1/4 |
| Dense | 240.285 | 266.509 | +10.91% | 0/2 |

The [schedule](design.py) balanced the first arm across matched pairs in orders AB, BA, BA, AB for short and AB, BA for dense. All eight audits and all twelve timed calls completed without a control failure, retained discrepancy or aborted request. No exclusions or retries. The fixed rule required an improvement in every pair before considering a larger timing study. That screen failed. Neither audit durations nor the time for the initial warm-up enter the table.

## What would the verifier have to save?

For a simple cost model let $c$ be the time for one serial body step, $q$ for a two-row attempt, and $u$ the total extra cost outside those attempts, all in the same units. Assume constant costs, unchanged singles and the same total for shared work such as image rendering and vocabulary decisions. Subtract the common cost. Serial takes $Dc$, predictive takes $Sc+Bq+u$. Since $D-S=B+H$, for $B>0$ a speedup requires

$$
Bq+u < (B+H)c,\qquad \frac{q}{c}<1+\frac{H}{B}-\frac{u}{Bc}.
$$

With no overhead the pair must cost less than $110/73\approx1.507$ serial steps on short or $2307/1326\approx1.740$ on dense (rounded). Compared with simply doing two steps, this requires saving more than 24.66% or 13.01% respectively. Even a perfect predictor only ties serial if each attempt costs two full steps and overhead vanishes. No attempts means no opportunity to save work. Actual costs vary by position and the paired clocks cannot identify $c$, $q$ or $u$ separately.

The [verifier](../WP-0100/transaction.py) shares embedding, normalization and residual operations. It still runs each attention, router graph and expert path on one physical row at a time. It also copies branch metadata, slices and clones tensors, and reads the same device position with `pos.item()` once on entry and twice per layer. This is **25 extra scalar reads per guess**, 1,825 on short and 33,150 on dense, above the common position check in [the wrapper](probe.py). Those are source counts for the observed number of attempts. They do not measure how many reads stalled execution, or for how long.

The series exercised one synthetic short and one synthetic dense three-page window repeatedly in a single warm process. A dense window is still three pages. This does not establish stability across documents, a population speed difference, performance without observers, or a way to remove the serial decision chain. The earlier cold-start discrepancy is still unresolved.

## What should we test next?

Change one thing in the verifier while keeping the guesses, branch checks and the single-position attention and expert paths fixed. Pass the already verified host position $p = 827+t-1$ from the wrapper. Given an unchanged position tensor, the expected length after layer $i$ processes row $j$ is $p+1+j$ for zero-based $j$ in $\{0,1\}$. Check each length against that integer. This relies on the position being immutable during the pair. If a layer mutates it, a cached value can conceal the change, so inspect that premise and test deliberate corruption first.

Compare the original and revised verifier against a contemporaneous serial control. Require the same proposal sequence, physical work, outputs and state checks. A shorter request with those conditions would implicate this readback path. Little or no change would shift attention to work that still scales with both rows. The observed aggregate gaps are 3.379 s over 292 short attempts and 26.224 s over 2,652 dense attempts in the timing slots. Closing those gaps would require saving 11.57 ms and 9.89 ms per attempt on average if all other costs stayed fixed. The check costs themselves remain unknown. A directly timed serial comparison remains necessary before claiming a gain. This is a proposed experiment only.

## Reproduction

Run the following from a checkout of the evidence with CPython 3.12. These commands need only the standard library and do not start the model.

```sh
python3 -I -B docs/research/WP-0101/oracle.py
python3 -I -B docs/research/WP-0101/check.py
python3 -I -B docs/research/WP-0101/recount.py | diff - docs/coordination/WP-0101/summary.json
python3 -I -B docs/coordination/WP-0101/challenge.py
```

[Recount](recount.py) cross-checks the original [grader](judgment.py) with an absolute-slice reconstruction of every proposal, outcome and physical position sequence. It verifies the audit records, schedule, custody and paired clocks. [Summary](../../coordination/WP-0101/summary.json) contains the unrounded inputs to the tables. [Challenge](../../coordination/WP-0101/challenge.py) corrupts copies in memory. It tests stale page coordinates in each layer, a mismatched staged row, a mislabeled stop and two timed guard errors. Classify a failed serial timing control as inconclusive even though the generic machine label is “difference”.

The independent [oracle](oracle.py) came from eld-decoder-systems at `f097bf2862094e553aca753d829f6e30fd769066`. The chair froze the [candidate](probe.py) at `afd878efade12a0e13714c08a0ed628b9dd2a0ef`. [Opus review](../../coordination/WP-0101/source-review.json) preceded the [one supervised release](../../coordination/WP-0101/release.json) at `4d50c0aa297fad2a166cb6bc2f6f1d1023ae2f07`. [Platform](evidence/platform-S.json), [startup](evidence/warm-verified.json), [terminal](evidence/terminal.json) and [return](evidence/return.json) bind this series to native Linux, RTX 5070 Ti, Torch 2.13.0+cu130 and Unlimited OCR 2 revision `0480966938291445591f69f08a13b041c073a96a`. No training or production change.
