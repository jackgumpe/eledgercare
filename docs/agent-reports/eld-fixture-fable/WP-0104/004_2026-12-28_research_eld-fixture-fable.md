# WP-0104 / 004: The gap and an overlap histogram cannot choose between grouping and an overlap-indifferent design

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0104/004_2026-12-28_research_eld-fixture-fable.md`
- Sequence reservation: INDEX.md WP-0104 row 004, as embedded by dispatch
- Category: research
- Author / agent ID: eld-fixture-fable
- Actual model / effort: requested `claude-fable-5-2` high via Claude Code. The environment reports Claude Fable 5.2. Effort is not exposed.
- Session: cd43d7f0-8d49-459d-82a3-53a81bac64b5, as supplied by dispatch
- Timestamp: 2026-12-28T06:42:37Z
- Repository / branch: jackgumpe/eledgercare · research/wp-0104-attribution
- Base and inspected revision: `97e0d427aeb063af4d93aad10c3c70d5e2a8323f`, clean before and after
- Status: ready-for-review
- Next owner: /005 eld-owner-probe and /006 eld-math-reviewer, then the chair

## Result

**No.** The old gap and the complete overlap histogram do not identify the choice. The histogram can refute grouping. It can never select it.

## Why the two observations are blind

In `moe_infer` (source lines 751–824) each width-one call pays a fixed part `a` and six expert launches at `c` each. The fixed part covers the gate, sort, one host read of the counts at line 790, a 64-step loop and the scatter. A, P and C all issue only such calls. Every measured duration therefore depends on `a` and `c` only through `m = a + 6c`. The histogram depends only on routes. Both observations are constant along the line `a + 6c = m`.

For a pair in one routed layer with `k` common experts, the separate schedule costs `2a + 12c`.

- **Γ, grouping** saves `c·k − g` and runs width-two kernels for common experts.
- **Ω, one dispatch for both rows** saves `a − h` at any `k` and keeps twelve width-one launches.

Here `g` and `h` are new overheads. With mean overlap `k̄`, Γ is preferred exactly when `c·k̄ − g > a − h`.

## Two systems, same aggregates, opposite choices

Dense window, `G = 10,913.836` ms, `B = 1,326`, so `11B = 14,586` pair-layers. Assume a future histogram with `k̄ = 2`, giving `K = 29,172` common experts. Both systems have `m = 1.2` ms and `g = h = 0`. These values are hypothetical.

| System | `a` ms | `c` ms | Γ saves `c·K` | Ω saves `11B·a` | Choice |
| --- | ---: | ---: | ---: | ---: | --- |
| Launch-heavy | 0.12 | 0.18 | 5,250.96 ms | 1,750.32 ms | Γ |
| Dispatch-heavy | 0.96 | 0.04 | 1,166.88 ms | 14,002.56 ms | Ω |

The break-even overlap is `a/c`, which is 0.67 in the first system and 24 in the second. No histogram reaches 24. For any histogram with `k̄ > 0` both rankings remain attainable.

**Boundary.** `c ≤ T_A/(66D)`, which is 0.672 ms dense and 0.702 ms short. Grouping alone can tie old serial only if `k̄ ≥ 1.114` dense or `2.329` short. Uniform independent routes give `36/64 = 0.5625`. An overlap near chance refutes grouping without any timing.

## Comparator, exposure and exactness

- **Fair serial comparator.** Γ touches pairs only, so old A is fair. If Ω's saving also applies to single rows, serial improves too and the gap closes by only `11X·a = 3,795a` ms. In the dispatch-heavy system that is 3,643 ms, leaving prediction 7,271 ms behind improved serial. Judge Ω against improved A.
- **Exposure versus component cost.** `K` counts opportunities. `G` mixes discarded rows, forks and waits. Neither prices `a` or `c`.
- **Exactness.** P and C are byte-exact because experts run at width one. Γ changes kernel width for common experts and must pass a byte gate. Row identity survives sort ties because line 816 inverts the same permutation.

## Counterexample to my own priority

I rank Ω first because it needs no overlap and no width-two kernel. The launch-heavy system defeats that. So does a wait that relocates. The host read at line 790 may only absorb queued attention work, as 33,150 removed position reads recovered an unresolved 2.1 s. Then effective `a` is near zero and grouping wins.

## Cheapest separating measurement

Not released here. On one routed layer, with synchronized whole-block timing and interleaved order, run three schedules on pairs at `k = 0` and `k = 6` (a duplicated row).

- `â = T_sep − T_Ω`
- `ĉ = [T_Γ(0) − T_Γ(6)] / 6`
- Negative controls are separate against separate for the noise floor `ε`, and `T_Γ(0)` against `T_Ω`, which should agree.
- Compare every output's bytes with the separate schedule.

If `ĉ ≤ ε`, grouping is dead and the histogram trace is unnecessary. A one-layer ranking still needs a whole-request confirmation against improved serial.

## Recommendation and falsifier

Do not select from `G` plus the histogram. Measure `â` and `ĉ` first, with Ω as provisional priority. I predict `â − ĥ > ĉ·k̄ − ĝ` at the observed `k̄`. A reversal beyond `ε` with equal bytes falsifies it and puts grouping first. A whole-request Ω saving within `ε` refutes Ω.

## Operations performed

| Operation | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` (twice) | Base as above, clean |
| `python3 -I -B docs/research/WP-0103/budget.py` | Output equals the embedded `budget.json` on reading |
| `python3 -I -B docs/research/WP-0103/recount.py` | 32 completed, pass, counts match the findings table. Not diffed against `summary.json` because redirection was not permitted |
| Read source lines 724–827 of `research/astra/sources/hf-_sparse_base_impl.py.txt` | Supports the `a` and `c` decomposition |

All other documents are readings supplied by dispatch. No writes, GPU, model or external sources. No denials. Publication receipt pending with eld-coordinator.