# How the reviews changed the order of experiments

Read with the [architecture study](../../research/WP-0104/README.md) frozen at `601cee58589a289f58aa77ca33975b2bf5e52264`. The independent memos are preserved as submitted. This note ranks proposed measurements. No design has passed a model execution in this packet.

## Runtime evidence changes the priority of history conversion

[Opus](../../agent-reports/eld-owner-probe/WP-0104/005_2026-12-28_review_eld-owner-probe.md) accepts the comparison and asks for two corrections before any live plan. I accept both. In the original study history conversion was an early challenger on the strength of a logical byte crossover. The following evidence moves it to a later long-context check. That does not change the crossover arithmetic.

1. **Weigh logical traffic against measured scale.** On a different eight-step Linux decoder window [WP-0083](../../research/WP-0083/findings.md#does-device-work-reach-the-next-count-read) recorded 24,548 launches, 49.013 ms of joined kernel time and 556.637 ms of elapsed time. Tracing coincided with 46.22% added time. Of the device durations, 1.279 ms went to casts over eight steps, about 0.160 ms per step near 1,024 positions. Even proportional scaling to 3,705 positions gives about 0.58 ms, much smaller than the 8.231 ms net required per dense attempt from C. This illustrative scaling ignores dispatch and saturation and is neither an upper bound nor a prediction. Converting a prefix and then a tail still needs conversion operations for both keys and values. Avoiding logical bytes need not remove any launches.
2. **Account for a new observer.** The [binding](../../research/WP-0086/components.py#L35-L49) checks stock decoder code identity and the attention function. The [witness](../../research/WP-0067/paired_observer.py#L50-L127) recognizes code objects, shapes, chronology and per-layer counts. Replacing these boundaries for shared history or paired input projections can invalidate the observation even with correct tensors. Require a separately reviewed variant-aware witness and stock replay before treating a new variant as eligible. Test deliberately skipped or reordered visits, stale scratch and a masked or poisoned tail. Retain all existing coverage and include observer cost. A disabled check cannot prove equivalence.

WP-0088 was absent from the reviewer's sparse checkout. It is present at the inspected revision. The chair checked the [full source](../../research/WP-0088/findings.md). Its separate 553.6 ms trace placed 326.173 ms before the next submission and just 3.412 ms inside 88 count reads, about 39 microseconds per read. Recording coincided with a 49.8% increase. The 0.8 ms paired-return example in the systems memo is a constructed reversal, far larger than these brackets. Treat paired returns as a diagnostic control. The device grid targets the surrounding Python loop and issuance as well. The 60-operation estimate in the review includes activations and multiplies on top of 36 fixed linear calls. Neither count gives a measured kernel reduction.

The optional paired routing idea in /005 remains an unreviewed research question. A second query near a 32-token boundary needs the first row's new key and updated page permissions. Preserve the original attention and routing order for the first expert comparison.

## Independent reconstruction

[Neon](../../agent-reports/eld-math-reviewer/WP-0104/006_2026-12-28_review_eld-math-reviewer.md) independently reproduced the offline comparison. The two reviewers converge on the paired fixed feed-forward byte test, with disjoint GPU slot dispatch the strongest rival. The design author prefers adjacent experts versus batching. The systems author and Fable would lead with dispatch. Preserve the disagreement by running matched controls on the same captured inputs. Their conflicting priorities rest on unmeasured exposure, locality and rounding.

I accept Neon's qualifications. The equality of logical bytes at the crossover of the two traffic models would price a weight read like a write to FP32 scratch. No such assumption is established. The lower-bound equation for selective guessing needs the new attempt count to be no greater than the original. The [recorded walks](checks.txt) satisfy that premise. The script applies to these pinned walks only. The extra verification below checks that premise explicitly for every pair of window and cutoff. Require the same check before using the formula elsewhere. Fable's comparison across different overlaps remains excluded as a measurement of grouping savings.

```bash
python3 -I -B - <<'PY'
from pathlib import Path
groups = Path("docs/coordination/WP-0104/checks.txt").read_text().split("minimum modeled gap ms from P/C\n")[1:]
assert len(groups)==2
for window, group in zip(("short","dense"),groups,strict=True):
    rows = [tuple(map(int,line.split()[:4])) for line in group.splitlines()[:7]]
    assert [r[0] for r in rows] == list(range(2,9))
    b0,h0 = rows[0][1:3]
    assert all(0 < b <= b0 and h*b0 >= h0*b and b-h == x for _,b,h,x in rows)
    print(window,"all seven count and hit fraction premises passed")
PY
```

## Decision

Start with the fixed pairing byte check and include three competing comparisons on matched inputs, preserving an unchanged control for each. Probe fixed feed-forward pairing for byte equality. Compare disjoint GPU slot dispatch to independent launches and the improved serial path. Compare adjacent and selectively batched singleton work on the same gate records, with two distinct inputs at full overlap. A lack of common expert assignments would remove only the opportunity requiring overlap. Compare broad versus selective admission on exact surviving schedules and include each isolated change and the combination. Keep shared history and paired input projections conditional on the new observer. Separate any future joint publication design from this work. A result on the two discovery windows cannot stand in for longer independent documents.
