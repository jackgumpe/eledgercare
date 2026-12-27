# WP-0100 / 002: Frozen source and runtime review

- Report path: `docs/agent-reports/eld-owner-probe/WP-0100/002_2026-12-27_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0100 row 002
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: harness reports `claude-opus-5-6`. Effort `xhigh` was requested, and the observed effort is not exposed.
- Environment: Claude Code CLI, session 9544a606-7460-4cc9-823a-a1ecff7450ce (from the dispatch)
- Timestamp: 2026-12-27T18:26:04Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0100-runtime`
- Base and inspected revision: `3226a3e71bc4fbd667cef591a59baef816e858a5`
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted for one bounded diagnostic. No source correction is required.** I authored none of the reviewed code. This is not evidence of live parity.

## Verification

| Exact command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0100/check.py` | Passed, nine schedules and 108 layer histories |
| `python3 -I -B docs/research/WP-0100/control.py` | Passed, seven trials, injected leak detected at t=69 |
| `python3 -I -B docs/research/WP-0097/verifier/check.py` | Completed with the expected boundary table |

HEAD matched and the worktree was clean before and after. The WP-0100 source and routing files were supplied readings. I opened the pinned model sources, the observer and the relevant WP-0066 to WP-0098 helpers myself.

## Findings

- **State ownership holds in source.** The pinned decoder replaces page counters, coordinates and router keys out of place. `fork_cache` and `seed_layer` separate every mutable container. Each layer's summary engine is copied after its first row.
- **The page mask is row-specific.** The second mask is computed after layer zero appends, from the forked marker count.
- **Commit and discard are sound.** A hit installs the second state only when the native loop consumes the draft. A miss resumes from the untouched first cache. First-row EOS drops the tentative state.
- **Counts reconcile.** Hits and controls give 210 positions per layer. A miss or first stop gives 211. The observer's layout and forward counts agree with this.
- **Guards and limits fail closed.** Native guards, choices and streaming stay in the original loop. Early stopping, receipts, deadlines and device checks are consistent.

## Limitations, not blockers

1. `first_difference` sorts keys as text, so row 141 is compared before row 69. Its path is not the earliest obstruction. Report /004 must derive that from the saved trial records.
2. A candidate that changes output length, or fails the commit check, raises an error before its trial record is written. Report that as an unclassified failure, neither a pass nor control instability.
3. Two-row normalization may sum in a different order on the GPU. A mismatch alone would not prove a state leak.
4. Discarded rows are checked for metadata at t=69 only. Their numerical values are not validated.

## Checks not run

- The `--cpu` tensor test was outside my authorized commands. It is the only offline execution of `dual` with a real `DynamicCache`.
- WP-0087 sources and the WP-0086 evidence are absent from my sparse tree. I could not confirm the full worker import chain, or that the live w09 reference equals the pinned WP-0092 output.
- No model, GPU, lease or native build was used.

## Conditions before binding

These need no source change.

1. Pass `check.py --cpu` in the isolated environment at this revision.
2. Confirm the live w09 reference matches WP-0092 `output-25.json` in IDs and text hash.
3. Recheck installation, checkpoint, rasters, disk, device and sole lock ownership.

Any change to the reviewed source voids this acceptance.

## Handoff

My only change is this report, returned inline for verbatim publication. The publication receipt is pending. The chair records the receipt, completes the conditions and decides the release.