# WP-0075 / 001 The only exact redundancy in selection is small

- **Path** `docs/agent-reports/eld-fixture-fable/WP-0075/001_2026-12-22_research_eld-fixture-fable.md`
- **Category** research · **Author** eld-fixture-fable · **UTC** 2026-12-22T04:36:53Z
- **Route** Claude Code, claude-fable-5-2. Effort high requested, not exposed. Session b7eab777-95b3-46b5-8edd-21974ee454d3 as dispatched. Usage not exposed.
- **Branch and base** jackgumpe/eledgercare research/wp-0075-interactions at `6430b450c055c53b38a5c8183519c29321bcfb2b`, clean.
- **Status** ready-for-review · **Next owner** eld-coordinator

## Result

Test the duplicate ordering first among redundancies, but give the next GPU slot to the lighter-hook comparison. I accept the strongest alternative for that slot.

| Candidate | Exact? | Needs state? |
| --- | --- | --- |
| A. `entmax15` takes a maximum and sorts a row that `topk` already returned descending | Yes, from the algorithm | No |
| B. Eligibility mask rebuilt every step although it changes only at page switches and block boundaries | Only with correct invalidation | Yes |
| C. Weighting only the kept K blocks | No | No |

**Counterexample for C.** Take scaled scores 0, −0.2, −0.4 with K = 2.
- Weighting all three gives 0.451, 0.327, 0.222 and centred log weights of ±0.161.
- Weighting only two gives 0.571, 0.429 and ±0.142.

The three-page window cannot expose this because each page offers at most ten candidates for 16 places. Only the 17-candidate cutoff fixture can.

**Mechanism that could reverse A.** The cost looks like launch count rather than data.
- Each profile covers 192 layer visits, and weighting costs 362–401 µs per visit across all six profiles.
- The pinned body holds about 26 small tensor operations, so each costs roughly 14 µs. `topk` as one operation costs 24–29 µs.
- Removing the sort and maximum should save about 40 µs per visit. That is near 11% of weighting, 8 ms per profile and 0.1 s per three-page request.
- The profile shifts were 27.6–83.9 ms, so the existing instrument cannot resolve A.
- Eligibility plus bias and validity hold 43% of selection in the first short profile, so weighting is not the whole selector.

## Proposed order

1. Offline CPU equality of the sort-free threshold against the pinned body, covering ties, masked tails, the all-masked fallback and the cutoff fixture. No GPU.
2. The WP-0074 lighter-hook boundary comparison of selection and query/key preparation.
3. If the selection lead survives, run A as a bit-exact arm, then B with switches at steps 71 and 209 as its first mismatch points. Reject C.

**Falsifier.** If removing the sort and maximum changes weighting time by more than 25% with identical routes, the launch-count model is wrong and row width matters.

**Reversal.** A sort that proves several times dearer than its neighbours promotes A into the first slot. A selection lead that vanishes under lighter hooks moves query/key ahead of all three.

**Stop.** At this recommendation.

## Checks and gaps

- **Supplied** Routing files, assignment, brief, pinned code excerpts and WP-0074 findings.
- **Performed myself** `git rev-parse HEAD`, `git status --short --branch`, `date -u`, one search and one partial read of `docs/coordination/WP-0074/summary.json`, and hand arithmetic including the counterexample. I confirmed that eligibility, top-k, weighting and bias sum to selection in the first short profile.
- **Not done** No code was executed, so the equality check is proposed only. I did not inspect `_block_scores_infer` or `_decode_attend`, verify that CUDA `topk` returns sorted rows, or confirm block counts per input. B's claim that the mask is constant between boundaries rests on the first of these. The operation count is my reading of the excerpt.
- **Denials** None.