# WP-0087 / 002 · Source and runtime review of the observer comparison

- Report path: `docs/agent-reports/eld-owner-probe/WP-0087/002_2026-12-24_review_eld-owner-probe.md`
- Reservation: [INDEX WP-0087](../../../../INDEX.md#wp-0087--linux-decode-timing-and-observer-cost)
- Category: review
- Author: eld-owner-probe
- Route: Claude Code, session `7267fc02-30ec-4143-b60e-05093d6b4078`. Requested `claude-opus-5-6` at `xhigh`. The environment reports `claude-opus-5-6`. Actual effort is not exposed.
- Timestamp: 2026-12-24T15:45:03Z
- Repository and branch: jackgumpe/eledgercare, `review/wp-0087-runtime`
- Inspected revision: `6b809c83f58bbc13267c8c4bfbb30e53dd646f99`, clean before and after
- Packet base: `0214798c3fb50ead10b78a53bf38b1759d75c768`
- Related report: [001](../../eld-rd-carbon/WP-0087/001_2026-12-24_research_eld-rd-carbon.md)
- Status: accepted for source admission, with conditions
- Next owner: eld-coordinator

## Disposition

**The frozen candidate is eligible for the finite 69-call Linux series.** I found no arithmetic error, unsafe transition or release blocker, and no source correction is required. Eligibility depends on fresh preflight, an exact separate release, the product lock and live admission. This report grants no lease.

## Findings

1. **Clock boundaries are correct.** Line 1177 runs after argmax and before the stop test, so 211 choices enclose 210 forward steps. The site order matches the pinned attention, mixture and generation bodies. The pinned configuration has 12 layers, one leading dense layer and six experts per token, giving 12×16 + 11×19 + 2 = 403 marks. The private selector changes only its code name and keeps its line numbers.

2. **Switching from F to D should restore disabled lines.** The F clock disables lines 1167 and 1176, which D needs. The offline check does not exercise this order. WP-0070 supplies a precedent on CPython 3.12.10. Its ordinary slots disabled decode line 520, then capture slot 9 required that line on the same code object and completed. If restoration failed here, warm slot 4 would stop the series before any measured pair.

3. **The light mode is honestly reduced.** L removes five observation roles and restores the target table on exit. Tripwires, repetition and page guards, layout, progress and Triton monitoring remain. Exactly six witness fields are dropped from the comparison. The [cached scorer](../../../research/WP-0074/reuse.py) still checks layer order, key length and shapes on every call.

4. **Identity and return controls hold.** Every w09 call must match the frozen stock bytes or their declared projection. Cache counts, selector binding, reset and restoration are checked per call. Raw output is stored before parity. The supervisor bounds time, disk, memory and foreign compute, and retains failures.

5. **The decision arithmetic is sound.** Position, order and transition balance hold. U covers each observed block mean by the triangle inequality. A directional F/F result vetoes attribution on that endpoint.

6. **The budgets are plausible.** Prior w09 calls started about 11.7 s apart, so I estimate roughly 820 s before added clock cost, against 1,800 s. Nine detailed traces should add about 12 MB, against the 64 MiB cap.

## Limits on inference, not blockers

- **Carryover is only partly balanced.** In BA rounds each reference F directly follows its own comparator. In AB rounds it usually follows the previous pair's comparator. Lasting cost from D, including its large trace write, would therefore fall mainly on F and could understate D's overhead. Report results by order.
- **N may be unresolvable.** Its removed clock fires about 213 tagged callbacks per call. An unresolved result would not show zero cost.
- **The win count is weak alone.** Under independent symmetric signs, 9 of 256 patterns pass in each direction. The other screens tighten this, but no error rate is established across comparisons.
- **Region names are host spans.** Argmax and expert-count reads can absorb earlier device work. Rankings also depend on how finely regions are divided.
- **A D ordering failure loses its marks.** `stamps()` raises before the trace is written, although raw output and timing survive. Saving the marks first would help a future revision.

## Verification

| Operation performed here | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Expected branch and revision, clean |
| `python3 -I -B docs/research/WP-0087/check.py` | Passed all 69 controls plus partition, balance and lease tests |
| Historical decode medians from that check | 49.311, 47.140 and 45.493 ms/ID, matching /001 |
| Prior w09 margin and hurdle in the WP-0086 summary | 1,154.285 and 1,344.492 ms, matching /001 |
| Native Read and Grep | Checker, clocks, witness, monitor, cache, selector, pinned sources and prior receipts |

The routing files, plan, /001 and the main candidate modules were supplied in the dispatch. I read the supporting files above directly.

Not run were the rendering and CPU Torch options, a base-to-candidate diff, and any model or device work. The offline check used a stand-in for the Torch decorator. I did not separately compare the whole-document seconds in /001. No tool call was denied. One mistyped path and one invalid search pattern were corrected.

## Handoff

eld-coordinator publishes this report unchanged, then binds its publication and the inspected revision in the release. Any change to the reviewed source needs a new review. Remote receipt is pending. This report is my only change.