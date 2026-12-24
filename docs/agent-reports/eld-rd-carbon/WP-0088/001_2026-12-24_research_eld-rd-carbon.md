# WP-0088 / 001 · Does the issuer’s allowed CPU set change speed or spread?

**Test four assignment contrasts on the same retained w09 request.** An affinity policy can change completion time even if the issuer never moves during decode. A single issuing thread can run on only one logical CPU at a time. Its two-CPU mask tests where it may run. It supplies no controlled second workload on a sibling.

In the [WP-0087 full-monitor calls](../../../research/WP-0087/measurements.md#chronology-of-the-repeated-control), 39/40 had multiple observed CPUs. I counted 104 changes between consecutive samples within calls. Of 210 readings, 201 fell in the first [reported L3 group](../../../coordination/WP-0088/plan.md), including 141 on CPUs 6 and 7. Sampling misses intervening moves and cannot establish residence times. The new masks deserve explicit balance.

## 64 scored calls

Verify all 12 are still allowed for unrestricted. Preselect CPU 1 for the singleton example. Keep it fixed. For a two-CPU mask include anchor i and the indicated mate, using the pair that contains i.

| Mask | Pairs |
| --- | --- |
| H · SMT siblings | (0,6) (1,7) (3,9) (4,10) |
| W · separate cores sharing L3 | (0,1) (6,7) (3,4) (9,10) |
| X · separate cores across L3 | (0,3) (1,4) (6,9) (7,10) |

Use U for unrestricted versus itself with virtual labels, P for unrestricted versus singleton, S for H versus W, T for W versus X. Each letter denotes an adjacent pair. Run the eight rounds below. Plus puts the first named arm first, minus reverses it.

| Round | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Order | UPST | PTUS | TSPU | SUTP | TSPU | SUTP | UPST | PTUS |
| Direction | + | − | − | + | + | − | − | + |
| S anchor | 0 | 3 | 10 | 7 | 4 | 1 | 6 | 9 |
| T anchor | 4 | 10 | 6 | 0 | 9 | 3 | 1 | 7 |

Round one pairs (0,6) with (0,1) and (3,4) with (1,4). Every contrast occupies every pair position once per direction. In S and T each anchor occurs once. In each arm the four distinct masks partition the eight logical endpoints once per half and once per order. Consequently an additive cost per **allowed endpoint** cancels in the arithmetic mean contrast. Keep the W controls separate. Reserve up to 16 other calls for warm-up, fixtures and instrumentation controls outside the timing decision.

## What would survive?

Use integer nanoseconds from render through synchronized durable publication. Charge affinity entry and verified return in a matched outer clock, including unrestricted calls. Report both and divide first-choice-to-stop time by 210 emitted IDs. Keep the [balanced repeat test](../../../research/WP-0087/README.md#can-a-difference-survive-the-controls) on each endpoint. For d = first named time minus second named time report median d and paired percentage against the first. In opposite-order blocks let q be mean d and r the order half-difference. Require ≥7 wins, ≥3 per order, four positive q and median(q) above both 2 max(MAD(q), median|r|) and the largest block mean absolute U gap. Mirror for slowdown. A directional U screen vetoes attribution. Recompute thresholds here. WP-0087’s 149.574 ms median absolute elapsed gap and 347.530 ms repeat hurdle illustrate the difference.

Report each arm’s median, median absolute deviation and range. For H, W and X also show the four absolute same-mask differences between halves and their median. Raw spread mixes core identity and drift. Two visits per mask cannot establish a tail guarantee. Report speed and spread separately.

**Counterexample.** Suppose each mask always runs on its lower logical ID. Half of W then runs on the second L3, X never does. A 200 ms background penalty there creates a 100 ms mean W−X difference with zero migrations. P likewise mixes CPU identity and restriction.

Verify topology, allowed set, issuer thread ID, temporary mask and restoration on every exit. Separate bind and restore moves from scheduling-counter deltas inside the stable mask. Record sampled CPU transitions, thread CPU, context switches and clocks. With two allowed CPUs, every verified internal move in X crosses L3 groups. In W it stays within one group. Check for newly created threads inheriting a restriction. Retain zero-move calls. Verified zero internal migrations falsify an in-call crossing explanation there. Migration counts alone cannot separate a slow CPU, late submission or a device wait. Match traced steps to ordinary controls before attributing overlap. A future adaptive policy needs an early signal predicting net gain on separate runs. No tuning from these pairs.

## Record

- Research · eld-rd-carbon · 2026-12-24T20:30:57Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0087/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`. Requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0087 /001 author, distinct from chair.
- jackgumpe/eledgercare · `research/wp-0088-design` · `/dev/shm/eld-wp0088-01a2949b/w088-astra`. Base `9ee2edf2e108401410f99886cd918f3f5a98b3c6`, clean inspected dispatch `01249ef363d59ce62937dfdffb8af549c91b7ab0` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` checked mask enumeration, rotation, counterexample and WP-0087 clock, trace and observation hashes and counts at `5ce45d6445e99b609cb13931f2a41f3c36ddb1a7`. No live, model, device or external work. The chair owns the separate runtime release. Any safety, stock, guard or restoration failure stops ranking.
- Sole [reserved](../../../../INDEX.md#wp-0088--linux-cpugpu-synchronization-and-core-topology) addition `docs/agent-reports/eld-rd-carbon/WP-0088/001_2026-12-24_research_eld-rd-carbon.md`. No staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
