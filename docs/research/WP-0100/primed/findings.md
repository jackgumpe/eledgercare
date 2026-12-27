# A guessed page change can be undone

**All seven two-position trials retained the serial response and the sampled state.** The strongest evidence is the wrong guess. It changed the apparent page, allowed image blocks and stored values at every layer. After rejection the real continuation agreed with the serial control through the true page marker and the final stop.

This tests whether a proposed ID can be checked safely on one synthetic window. The guesses were supplied. We have no estimate of how often an actual proposer would be right or whether it would reduce latency. Keep the existing Linux decoder as the reference.

## The control changed with startup conditions

The [first run](../findings.md) began with the three-page test. It stopped before any paired work. Six of 210 IDs differed from the saved target, each in a coordinate. All nine text blocks read the same. We kept that result and separately tested [the startup amendment](../../../coordination/WP-0100/startup.md). The fresh worker first ran the [stock 57-token warm-up](evidence/warm-output.json), then the [cutoff and selector fixtures](evidence/warm-verified.json). The warm-up bytes matched WP-0098. Two new serial controls independently rebuilt the three-page prompt and matched the saved response and one another. Both workers ran on the same Linux device, with the same checkpoint and synthetic raster digests.

The unwarmed and warmed first controls differed in the digests of all 211 vocabulary rows before guards and all 211 afterward. The first such difference was at **choice zero**, immediately after the prompt and before any cached router replay, two-position step or difference in emitted IDs. The first different winning ID came at zero-based choice 59. The page guard counters were identical. This narrows the earliest observed difference to the prompt path or first vocabulary projection, including their inputs and observation. A digest cannot tell us which values changed or by how much. Later scores also condition on earlier changed choices.

This observation does not assign a cause. Two separate model loads confound startup procedure with other process variation. The monotonic clock at the opening of WP-0098 also exceeded that of the later WP-0100 runs, consistent with a reboot between studies. Within WP-0100 the two openings are about 387 seconds apart on both wall and monotonic clocks. The restored sequence reproduced the prior requests and fixtures. WP-0098 also took memory samples. A future causal test would counterbalance fresh workers with and without the stock request, hold fixture calls fixed, and compare the vision features, final prompt row and first logits before any decoding.

## A length check would have missed the error

In the [negative case](evidence/trial-3.json), the model has emitted 69 IDs. Input 40673 brings the cache from 895 to 896 positions. The draft tries a page change while the serial model chooses 201. The two branches at length 897 have incompatible histories.

| Consumed input | Positions | Router width | Response page and offset | Allowed image blocks |
| --- | ---: | ---: | --- | --- |
| 40673 | 896 | 28 | 1, 342 | 0–8 |
| Tentative PAGE | 897 | 29 | 2, 274 | 8–17 |
| Actual 201 after rejection | 897 | 29 | 1, 343 | 0–8 |
| Real PAGE | 898 | 29 | 2, 274 | 8–17 |

At 897 positions, each of the twelve layers had different digests between the wrong and corrected branches for its attention key/value history, router keys, rotary state and summary table. The tentative branch was discarded. The corrected branch matched the [first control](evidence/trial-0.json) in every recorded retained field. The wrong branch was a witness to a real perturbation. We did not validate its numerical result against a separate wrong-prefix forward.

## What was checked

Each scheduled request used the same three synthetic pages, 25–27, as [the saved window](../../WP-0092/evidence/output-25.json). Each began with a new 827-position prompt and its own twelve router graphs. Each treatment used exactly one two-position operation. The native loop retained every vocabulary projection, guard, choice, callback and stop decision. The [operation](../transaction.py) shared embedding, row normalization and residual arithmetic. Attention and expert calls stayed separate for the two rows. Only native consumption of a matching draft installed row two.

| Slot | Emitted IDs before input | Trial | Observed result | Cached inputs per layer |
| --- | ---: | --- | --- | ---: |
| [0](evidence/trial-0.json), [1](evidence/trial-1.json) | — | Serial controls | Saved output and repeat agreement | 210 each |
| [2](evidence/trial-2.json) | 69 | 201 at a width change | Accepted | 210 |
| [3](evidence/trial-3.json) | 69 | Wrong PAGE | Discarded, resumed with 201 | 211 |
| [4](evidence/trial-4.json) | 70 | Marker second | Accepted, page two | 210 |
| [5](evidence/trial-5.json) | 71 | Marker first | Accepted, page two | 210 |
| [6](evidence/trial-6.json) | 141 | Third marker | Accepted, stop becomes legal | 210 |
| [7](evidence/trial-7.json) | 209 | 64839 | Accepted, second decision stops | 210 |
| [8](evidence/trial-8.json) | 210 | Extra 201 | First decision stops, no extra ID | 211 |

All nine records agree on 210 emitted and streamed IDs, the terminal choice, one end event and final text. The live comparison used all 211 raw and guarded score digests per request and ten retained checkpoints per request over twelve layers. That gives 1,899 choices and 1,080 sampled layer states. In each request the raw and guarded digests differ through choice 141 and agree from 142 onward. This is consistent with the native page guard lifting stop suppression on page three. Active repeat bans and exhausted token budgets were exercised only in the [CPU controls](../control.md).

## Why a correct verifier can still cost more

For the nine requests after startup there are 9 × 210 = 1,890 committed cached inputs. Five supplied guesses were useful. The rejected marker and first-row stop each evaluated one extra tentative input. This gives 1,892 physical inputs per layer and 22,704 cached attention visits over twelve layers. Warm-up, prefill and graph setup are excluded from those counts. The observer counted 1,887 entries into the original model body including nine prompts. Add seven custom paired operations for 1,894 body computations versus 1,899 for nine serial requests. The number of vocabulary decisions remained 1,899. The diagnostic adds synchronizations and hashing. These counts cannot establish a speedup.

The next useful test is a causal proposer on a whole window. Compare a one-ID lookup and the two-follower rule using only prior IDs, enforce the same stop and recovery checks, count abstentions and repeated misses, and include a dense window before any performance claim. Reject a method at any retained mismatch. [Earlier proposal counts and the cost bound](../../WP-0097/amendment.md) remain offline estimates. A separate matched timing study would have to include proposal, staging, discarded work and cleanup.

## Reproduce offline

Run `python3 -I -B docs/research/WP-0100/recount.py` for the first run and `python3 -I -B docs/research/WP-0100/primed/recount.py` for this one. The latter checks the [release](../../../coordination/WP-0100/primed/release.json), reconstructed positions and counts, [receipts](evidence/), SHA-256 comparisons, [decision](evidence/decision.json) and [return](evidence/return.json). It can compare the recorded digests. Original tensors were not retained. [Contract and proof](../../../coordination/WP-0100/plan.md) · [Startup review](../../../agent-reports/eld-owner-probe/WP-0100/005_2026-12-27_review_eld-owner-probe.md) · source `0db80460c388d076b501c221158731b675b07340` · launch `379ca2042348e5800441ba4ed8b478e96fdaa4d5`. No production or model weight changes.
