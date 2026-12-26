# The joint scheduler passed the finite test

**15 optimal schedules and four correct rejections across all 19 sealed cases.** One completed schedule beat downstream ranking strictly. The joint search also found schedules on two feasible graphs where ranking got stuck. Separately, we identified a CPU task that can start earlier in Linux OCR and verified its output on saved and constructed token histories. We have no live overlap or OCR speed measurement.

[Three-page research note](note.pdf) · [Typeset source](note.typ) · [Mechanism, assumptions and proof](README.md) · [First predictions](evidence/predictions.jsonl) · [Scores](evidence/scores.json) · [Host replay](evidence/history.json)

## What changed the decision?

The [designer](../../agent-reports/eld-rd-carbon/WP-0096/001_2026-12-26_research_eld-rd-carbon.md) committed the cases and [independent exhaustive search](challenge/README.md) separately from the policy. One tick is 0.5 ms of hypothetical work. Lower finish is better. Every finite graph has at most seven tasks, one issuer, two helpers and one ordered GPU stream. All costs are given to the solver. A solution can wait, but it cannot reorder the device stream after issue, exceed either memory pool, miss the deadline or change dependencies.

- **Order.** In the first family, dispatching the GPU first costs $3+\max(2+g,15)$ ticks and the helper first costs $3+\max(7+g,13)$ for device duration $g$. The branches overlap and join once. Force each order in turn. At 5 ticks the helper wins 16 to 18. At 8 they tie. At 9 the GPU wins 18 to 19, and at 12 it wins 18 to 22. The joint choice matches both strict directions. Ranking loses only at 9 among completed schedules. It prioritizes the 16-tick helper path over the 14-tick device path and misses the cost of the shared issuer.
- **Placement.** Only J's arrival lag changes from 2 to 6 ticks. Holding task a on H finishes both cases at 12. Choosing J finishes at 9 then 13. The solver moves from J to H. The ranking rule also gets both right.
- **Order on one stream.** In 13ad the CPU tail fixes issue times at 2 and 4. The first GPU operation has to wait until tick 9. The second waits until 12 and the join ends at 18. Relaxing the CPU tail still requires 18. Reducing the deadline to 17 is infeasible. In 75e5 an issue order contradicts a required dependency. The joint search rejects that graph and solves its free-order counterpart in seven ticks.
- **Waiting and memory.** In 0861, starting k immediately holds 4 MiB through the join, leaving too little space for another 4 MiB result in a 6 MiB pool. The solver waits until tick 8 and finishes at 12. Both heuristics abstain. In 59bb and cd03, changing host capacity from 5 to 8 MiB changes the chosen helper and allows the optimum to fall from 15 to 14. The host and device boundary pairs independently cross from infeasible to feasible with one more MiB.

## Every first decision

[Checks of the contrasts](contrasts.py) force the alternate orders and placements, verify single-factor changes and reject a one-tick shorter deadline for every feasible optimum. Each returned schedule passes two validators. The joint policy returned zero regret on all 15 feasible graphs and certified the four infeasible cases. A heuristic abstention means no plan, with no claim of impossibility. The rank policy produced 12 optimal, one slower and six abstentions. Name order produced nine optimal, two slower and eight abstentions. All 19 inputs count in every column.

| Graph | Reference | Joint | Rank | Name |
| --- | ---: | ---: | ---: | ---: |
| 0861a80baa87 | 12 | 12 | Abstain | Abstain |
| 0a76f867db1e | Infeasible | Infeasible | Abstain | Abstain |
| 108fcbcd52e8 | 8 | 8 | 8 | 8 |
| 13adf6c92695 | 18 | 18 | 18 | 18 |
| 15faa8a1f871 | 23 | 23 | 23 | 23 |
| 20b7a2ff2283 | 18 | 18 | 19 | 19 |
| 41fd053afab2 | 18 | 18 | 18 | 18 |
| 5289ade436e0 | 8 | 8 | 8 | 8 |
| 59bb373ecc0d | 15 | 15 | Abstain | Abstain |
| 5b2d1d9319f7 | 7 | 7 | 7 | Abstain |
| 6723bf94e36b | Infeasible | Infeasible | Abstain | Abstain |
| 75e5b9b0c426 | Infeasible | Infeasible | Abstain | Abstain |
| 93c2c0d91b0e | 12 | 12 | 12 | 12 |
| 9ca2e1f10c70 | 18 | 18 | 18 | 22 |
| a7d691970e11 | Infeasible | Infeasible | Abstain | Abstain |
| c5cb0682f396 | 9 | 9 | 9 | 9 |
| c774fd6bc723 | 18 | 18 | 18 | 18 |
| cd03d7bec4fd | 14 | 14 | 14 | Abstain |
| d80ec4f0ee59 | 16 | 16 | 16 | 16 |

The [recorded first executions](../../coordination/WP-0096/prediction.json) used 22,837, 22,092 and 20,690 CPU microseconds respectively for joint, rank and name, each including Python startup and all 19 graphs. No timeout or failed process occurred. These are single observations, unsuitable for comparing algorithm cost or forecasting OCR latency. The joint policy enumerates orders and placements. Large graphs, future durations and dynamic queues lie outside the result.

## What can move in real OCR?

The CPU can search committed history for repeated 35-token sequences before the next model operation is submitted. The score write must still follow score production and precede the page guard. [The host branch](history.py) moved the search to a separate CPU process, advancing one token at a time and checking request and position on return. The control is the isolated, unchanged Python history function. No model or GPU ran.

Across 6,121 decisions on 16 saved requests covering 48 synthetic pages the two methods agreed on every suppression set. **All 6,121 sets were empty.** The document alone would have accepted a broken helper that always returned nothing. Eight constructed histories added 3,398 decisions, 2,879 with a nonempty set, again with zero discrepancies. The test covers the index set, without inferring score writes, token identity under a changed model, full concurrency or speedup.

Pages 4–6 account for 2,326,005 of 2,575,090 candidate spans (90.33%). Pages 25–27 have just 15,576. The former is about 149 times the latter in comparisons. A separate live diagnostic should test whether the CPU work outlasts the device tail after helper overhead. Keep the normal call observer valid or replace it under review, preserve the original stream, cancel and discard pending work at all exits including token-budget exhaustion, and require exact masks, stops, tokens and final bytes. A later performance claim needs untraced paired comparisons on held-out documents, including the complete join.

## Evidence and reproduction

[Contract](../../coordination/WP-0096/contract.md) · [Designer commitments](../../coordination/WP-0096/seal.json) · [Source review](../../agent-reports/eld-owner-probe/WP-0096/002_2026-12-26_review_eld-owner-probe.md) · [CPU release](../../coordination/WP-0096/release.md).

The candidate was frozen at `f31396513a517c24209ebc9e85550ce99e170c80`. The driver staged only the committed cases, verified their digest, removed opaque identifiers and ran one anonymous batch per process. Each policy call received one graph. The first returns were recorded at `998e3f3e6102dca4c1676000764014f78540111a` before opening the answer file, oracle and designer report. The four challenge files matched their prior commitments. Separation was procedural within a shared system. The family audit is a post-opening verification of the original criteria, and the policies are unchanged.

Run these read-only commands under CPython 3.12 from the repository root.

```bash
python3 -I -B docs/research/WP-0096/check.py
python3 -I -B docs/research/WP-0096/reproduce.py
python3 -I -B docs/research/WP-0096/contrasts.py
```

The first command exercises public examples, 128 small grid comparisons and both CPU histories. The second verifies the commitments, re-solves every reference, checks the original predictions, replays the three policies and compares the saved history digest. The last checks the required reversal families beyond the numerical score alone.
