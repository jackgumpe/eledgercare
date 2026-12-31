# WP-0134 / 001: Independent systems review of the final reader trial

- Report path: `docs/agent-reports/eld-owner-probe/WP-0134/001_2026-12-31_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0134 / 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-6 as exposed by the session, xhigh requested, effort not exposed
- Execution environment: Claude Code, session 199db387-9f55-4bcf-a1e5-0ca7053111ec
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-31T05:30:36Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0134-systems
- Inspected base and deliverable revision: 89db551d525ab07917df4521c08a40b987291ace
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accept the retirement of the WP-0130 reader with its WP-0133 plain separator.** I found no blockers and require no corrections. I authored none of the reviewed work.

## Executed checks

The worktree was clean at the pin before and after. All six assigned Python commands completed.

| Check | Result |
| --- | --- |
| `score133.py` | 2,048 two-line cases passed, 50 invalid inputs rejected |
| `score134.py test` | 308 passes, 307 fails, missing population rejected |
| `score134.py verify` | Matches `results.json`, decision retire, six failed conditions |
| `audit134.py` | 13 extras, all on four-digit negatives |
| `fit134.py check` | Regenerated preflight equals the stored receipt |
| `evaluate134.py verify` | 3,975,551 bytes matched, SHA-256 `a471d9ed97dac37f0e121ebb4478669719934b63bb8b47d1f94c0db44cef4921` |

## Source findings

- **Split.** The three fresh families never enter training. Test sentences do not overlap WP-0134 or WP-0133 varied training text. Training numbers start with 1 through 7 and test numbers with 8 or 9. Vocabulary words are shared, so only typefaces and full strings are held out.
- **Masks.** Each face has 384 IDs, 384 negatives and 168 invalid lengths across 192 pages, with identical text in every face.
- **Checkpoints.** File and state hashes tie the starting reader, separator, speed comparator and both final states to their receipts. The separator is loaded without optimization.
- **Fit limits.** Source fixes 1,280 updates per arm, batch eight, a 900-second check and an exclusive directory. Receipts show about 20.5 and 19.9 seconds.
- **Stopping rule.** The gate joins every condition for one named candidate. Fresh counts of 241, 131 and 0 all miss 308. The 13 extras fail it independently. Bold retention passes at 342 against 342.
- **Timing.** The workload is 30 pages with rotated order, one discarded warm-up and no cache across lines. Reported medians follow from the stored values.

## Limits of the evidence

- Replay proves that these weights produce these traces. It does not prove how the weights were trained or that only one attempt occurred. A removed attempt directory would leave no trace.
- Fit receipts omit the source revision, schedule hash and starting state. That link depends on the committed source.
- The assigned Git commands could not compare the freeze, seal and assessment commits. I saw their order only in the supplied session history.
- I did not repeat timing or training. Timing remains receipt evidence.
- The 128-crop cap was never reached and no reader abstained, so those paths were not exercised by this data.

## Optional clarification

The alternative-path table covers fresh families only. On familiar bold, whole-line reading fell from 276 with the WP-0133 varied reader to 91 with the mixed reader, losing 186 and gaining one. The public results contain this loss, but the findings do not mention it. One sentence would give it proper visibility. It does not affect the decision.

## Handoff

No files were changed and no command was denied. The coordinator may record this disposition and close the systems review. A diff of the scoring, page and evaluation sources from 80c961d977e54005a0563ebd727eb7afc8a9590a to the pin would close the ordering gap. This acceptance covers the synthetic CPU study only and releases no further trial on this architecture.