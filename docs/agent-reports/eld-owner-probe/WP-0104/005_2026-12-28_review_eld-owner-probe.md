# WP-0104 / 005: Source and runtime review of the two-row architecture map

- Report path: `docs/agent-reports/eld-owner-probe/WP-0104/005_2026-12-28_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0104 row 005, as supplied by dispatch
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` reported by the environment. Effort xhigh was requested and is not exposed.
- Execution environment: Claude Code, session afeeb9d1-90ef-4eb1-9fcf-587eebc20acc as supplied
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-28T06:49:36Z
- Repository / branch: jackgumpe/eledgercare · review/wp-0104-runtime
- Base and inspected revision: `601cee58589a289f58aa77ca33975b2bf5e52264`, clean before and after
- Status: accepted as a research map, with two corrections required before any live plan
- Next owner: eld-coordinator

## Result

The dependency order is right. Both feed-forward inputs exist after attention (`transaction.py:82-84`), and row one needs row zero's append. I found no error in the grouping inverse, the byte crossover or the admission replay. Nothing blocks use as a map.

## Corrections required before a live plan

**1. Weigh the branches against existing traces.** The synthesis ranks fixed work and history by logical bytes and omits [WP-0083](../../../research/WP-0083/findings.md). That study used other documents and an earlier decoder, so its figures give scale only.

- Its traced eight-step window held 24,548 launches. Kernels covered 49.013 of 556.637 ms, which points toward submission and host work more than weight traffic.
- **History.** The design still needs four conversion launches per layer pair, two for the prefix and two for the tail. It saves bytes and no launches. Traced casts took 0.160 ms of device time per step near position 1,024. Linear scaling to the longest dense history gives about 0.6 ms, against 8.231 ms needed per attempt. Move it out of the first comparison.
- **Paired counts.** Each count read spanned about 36 µs of host time. The 0.8 ms saving illustrated in `device.md` is roughly 22 times larger.
- **Fixed work.** Pairing removes about 60 operations per attempt by source count. Tying dense C needs 137 µs from each. The older window averaged about 16 µs of elapsed time per launch.

**2. Budget a new observer.** `components.py:41-45` requires the stock decode code and attention function. The witness also counts attention calls by code object. The history and paired-projection designs would fail these checks even with correct bytes.

## Contested assumptions in the original Fable memo

The synthesis correctly limits three claims. Low overlap refutes grouping only under uniform additive costs. Zero-overlap grouping need not equal combined dispatch. A duplicated row can hide a slot swap. I add that byte equality for P and C was observed on tested paths and does not follow from width one alone.

## Optional addition

Selection, scores, masks and attention math took about 33% of sampled host time in WP-0083. Each pair pays them twice, and no branch targets them. Router keys come from pre-attention inputs, so paired selection looks legal. When row one opens a new 32-position block, row zero's key can become remote and must be included.

## Preferred first comparison

**Fixed feed-forward pairing against two singleton calls**, with bytes checked on captured rows before any timing. It is the cheapest test of whether width two survives here. A mismatch rejects this variant and warns against selective batching and paired projections.

**Strongest rival.** Six-slot and twelve-slot device dispatch, judged against improved serial. It removes more launches but must reproduce native BF16 products in a custom kernel.

**Falsifier.** Any changed intermediate byte rejects pairing. A net saving below 8.231 ms per dense attempt means it cannot tie serial alone from C. If slot dispatch saves more per pair after crediting serial, my order is wrong.

## Operations performed

| Operation | Result |
| --- | --- |
| `recount.py` | 32 completed, pass |
| `budget.py` | Matches supplied JSON by reading |
| `check.py` | Completed, matches supplied `checks.txt` by reading |
| Git status and revision | Clean, exact base |
| Source inspection | Expert, gate, attention and decode paths, both pair implementations, probe, worker, witness, WP-0083 and WP-0102 |

The proposals, synthesis and Fable report were supplied readings. No byte diffs were run because redirection was not permitted. `docs/research/WP-0088/findings.md`, linked from WP-0102, is absent at this revision. I did not inspect the base `local_ocr` observer or the installed PyTorch kernels. There were no denials, writes, GPU work, model execution or external sources.