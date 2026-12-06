# WP-0055 / 002: Systems account of the ordinary-stock ABBA observation

- Report path: `docs/agent-reports/eld-owner-probe/WP-0055/002_2026-12-06_research_eld-owner-probe.md`
- Category: research. Author / packet role: eld-owner-probe, author of the initial observer harness. I make no claim to be an independent reviewer; only the Gemini review is non-author.
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`) CLI; the effort setting was not exposed to me.
- Initial harness: `520eeaf9558d1f689eb6c30ae4a6cd514080be8f`. My hardening turn was interrupted before I made any edit. The chair authored the pre-run lifecycle and outer-clock amendments.
- Executed candidate: `d6e80a9bb6b10d7e3c28ae65c96117d491c3357d`. Saved evidence: `48f36fa763681f029bc1c3c2f08bb1ede9b558de`. Additional saved-shape accounting: `6cad3f1af9d8fd289043a93eb7f8380f4f9e3313` (`docs/research/WP-0055/evidence/source-attribution.json`).
- Pre-publication corrections, made by the author to this unpublished draft (the chair retains the earlier signed draft):
  1. Observer-overhead arithmetic.
  2. A-arm host inference and the ordering of the run.
  3. Separation of the concatenation and conversion categories.
- Status: ready for review. Next owner: the coordinator, with Gemini as reviewer.

## Observed

- **Run completion and parity:** the warm-up plus A1, B1, B2 and A2 all completed with no retries and no halt. Each of the four measured rows reproduced the WP-0015 reference exactly:
  - 363 IDs, `stop`, and identical raw output, page and link;
  - the `triton_import_failed_dense_fallback` kernel path;
  - 364 forwards;
  - guard calls n-gram = page = 364 and `stream_put` = 363, which is ids + 1 with EOS excluded.
- **Lifecycle records:**
  - Each B row armed a fresh observer, in the order sync_begin → arm (2.58 / 0.52 ms) → page → disarm → export (663 / 743 ms) → sync_end.
  - The windows opened at decode forward 201 and closed at 203 with `next_forward`.
  - Tag coverage was complete, with no errors or anomalies, and tag events were unused.
  - The teardown witness before A2 was clean: tools 3 and 4 free, profiler off, DASH inference off, same storage and router stage.
- **Outer clock minus inner page clock:** B1 0.673 s and B2 0.752 s; A ≈ 16 µs.

| Seconds | A1 | B1 | B2 | A2 |
|---|---|---|---|---|
| Synchronized outer | 42.657 | 47.828 | 54.149 | 50.234 |
| Post-first | 42.044 | 46.558 | 52.692 | 49.492 |

## Gates

| Gate | Result | Value |
|---|---|---|
| Completion and parity | Pass | 4/4 |
| Peak reserved memory (limit 8 GiB) | Pass | 7,480,541,184 B on every row |
| Time per call (limit 120 s) | Pass | Longest call 54.1 s |
| A/A spread (limit 5%) | **Fail** | 17.8% |
| AB order, B1 vs A1 (limit 5%) | **Fail** | 12.1% |
| BA order, B2 vs A2 (limit 5%) | **Fail** | 7.8% |
| B/B spread (reported only) | — | 13.2% |

The timings did not trend in one direction. Consecutive deltas, given as outer / post-first in seconds:

| Pair | Outer | Post-first |
|---|---|---|
| B1 − A1 | +5.171 | +4.514 |
| B2 − B1 | +6.320 | +6.134 |
| A2 − B2 | −3.914 | −3.200 |

**A2 vs A1** was +7.577 s outer and +7.448 s post-first, even though neither A call was observed. Every post-first time exceeds the archived reference of 36.05 s.

## Observer overhead (corrected)

**The draft's 1.25 s was not observer overhead.** It summed the 495 ms window, the 717 ms profiler stop and the 38 ms profiler start. That figure is withdrawn because:
- the 495 ms window contains native decode work;
- in B1, the profiler start interval overlaps that window.

Only the stop interval and the export interval lie outside native work, and export also lies outside the inner clock.

**Observer cost cannot be identified causally.** The A2 − A1 drift is larger than every B − A difference, so no B − A difference in this run measures the observer.

## Decode steps 201 and 202 (Kineto, B rows only)

**Inside the observed windows:**
- Host spans: 222–269 ms per step.
- Kernel-only union: 8.27–18.10 ms per step.
- Union of all device intervals: 8.39–18.22 ms per step.
- Traced device fraction: 3–8%. Median launch-to-start time: about 18 µs.

**What the A calls cannot show (corrected):**
- The A calls recorded no per-position host timings.
- Their per-token means, 116 / 136 ms, cover every position and also the head.
- These means cannot show that observation inflated the host time at the sampled positions.
- They also cannot show a dominant host bottleneck in the ordinary unobserved stock run.

**Rotary:**
- 24 calls produced 264 kernels per step, with a device union of about 0.39 ms per step.
- The host ranges I inspected in layer 0 were 0.59–0.69 ms each, measured under observation. I did not aggregate host time per tag.

**Concatenation and conversion (corrected, saved-shape audit).** Each figure is a per-step device union over the two sampled forwards.

| Category | Shape signature | Kernels | Device union per step |
|---|---|---|---|
| Index-key history concat | `aten::cat` of [1,479|480,128] with [1,1,128] on axis 1 | 24 (12 per forward) | 0.021–0.027 ms |
| Rotary half-vector concat | `aten::cat` of [1,10,1,64] × 2 on axis −1; earlier pooled under the same enclosing label as the index concat, but separate work | 48 | ≈0.041 ms |
| Full main K/V history widening | `aten::copy_` BF16 → float of [1,10,480|481,128], one copy each for K and V per layer | 48 | ≈0.082 ms |
| Other attention conversion/copy | — | 36 per step | ≈0.039 ms |
| `cache_update` tag | — | 24 per step | 0.10 ms; 0.15 ms in B2 at step 202 |

None of these is material at S ≈ 480. Any scaling with longer context is a hypothesis.

**Padded block work, reported separately:**
- `block_scores` grew from 432 to 480 events, i.e. 4 extra per layer at S = 481, which pads to a 16th block.
- Its device union rose by 0.026 ms in B1 and 0.050 ms in B2.
- These figures are descriptive only. They are not an estimate of savings.

**Open items:**
- B2 at step 202 showed 7.08 ms of device time outside the tags, and its MLP time doubled. I cannot explain either.
- The run overlapped 25 desktop GPU contexts.
- 520 host annotations versus 490 GPU annotations is not explained.

## Causal limit, uncertainty and failures

- **Causal limit:** this run identifies no causal effect at all. That covers observer overhead, host starvation, critical-path time, and any savings from removing the widening, the concatenations or the padding. Identifying any of these would require a controlled counterfactual change, which was not released.
- **Sample size:** one call per arm and order, and two sampled steps per window. The group unions overlap.
- **Failures:** no rows failed. What failed were the three spread gates.
- **Not attempted:** no reruns, no additional OCR, no aggregation of host time per tag, and no Nsight.

## Next decision (coordinator)

The A/A and order gates failed, so the run does not support the INDEX overhead criterion. The coordinator has to decide whether the run is admitted only as descriptive window evidence, meaning:
- token parity;
- shape counts;
- device unions.

In my view this run does not justify releasing any optimization or making an attribution claim based on B minus A.
