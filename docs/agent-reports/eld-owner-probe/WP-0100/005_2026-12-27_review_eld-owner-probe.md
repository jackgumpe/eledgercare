# WP-0100 / 005: Startup amendment recheck

- Report path: `docs/agent-reports/eld-owner-probe/WP-0100/005_2026-12-27_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0100 row 005
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: harness reports `claude-opus-5-6`. Effort `xhigh` was requested, and the observed effort is not exposed.
- Environment: Claude Code CLI, session 1f9f377e-c13c-4bc5-b9ce-a10c9e6ccae2 (from the dispatch)
- Timestamp: 2026-12-27T18:32:19Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0100-runtime`
- Base and inspected revision: `0db80460c388d076b501c221158731b675b07340`
- Related report: WP-0100 / 002
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted for one bounded release at this revision, subject to the conditions below. No source correction is required.** I authored none of this code. Acceptance does not predict that the control will recover.

## Verification

| Exact command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0100/recount.py` | Six coordinate IDs differ, first at choice 59, no paired step |
| `python3 -I -B docs/research/WP-0100/check.py` | Passed |
| `python3 -I -B docs/research/WP-0100/control.py` | Passed, injected leak detected |
| `python3 -I -B docs/research/WP-0097/verifier/check.py` | Expected boundary table |

HEAD matched and the worktree was clean. WP-0100 source and routing were supplied readings. I opened the WP-0098 worker, its helpers and the saved receipts myself.

## Findings

- **The obstruction is correctly reported.** The first request began 64 ms after loading finished, which confirms that no warm-up ran. "Inconclusive" is the right label.
- **The warm-up matches the earlier stock path.** It uses the same input, call settings and record fields. Five earlier packets recorded the same digest, so requiring it is reasonable.
- **Startup fails closed.** The output is saved before comparison. The cutoff and selector fixtures check their own results. A failure prevents slot 0.
- **The release is separate and single-use.** It needs this report, the new source and a new series directory.
- **The probe assumptions still hold.** The warm-up restores the native functions, and each trial builds fresh graphs and observers.
- **The live target is pinned.** The w09 reference and WP-0092 `output-25.json` carry the same required digest.

## Limitations, not blockers

1. The host clock shows a reboot between WP-0098 and the failed run. Recovery could not be credited to the warm-up alone.
2. Once the warm-up starts, the supervisor polls its 420 s limit, not the 600 s startup limit. A hang could pass 600 s, but such a run cannot be accepted.
3. WP-0098 also sampled memory and synchronized the device around its warm-up. The restored sequence is equivalent in requests and fixtures, not in every call.
4. The offline `replay` does not read the warm-up receipts.

## Checks not run

I ran no `--cpu` test, revision diff, model or GPU work. The WP-0098 plan and WP-0086 evidence are absent from my tree.

## Conditions before binding

1. Pass `check.py --cpu` at this revision.
2. Confirm by diff that `transaction.py`, `probe.py`, `judgment.py` and `design.py` are unchanged since `3226a3e71bc4fbd667cef591a59baef816e858a5`.
3. Create the private `primed` directory with mode 0700. Use a new service name and new chair receipt paths.
4. Recheck installation, checkpoint, rasters, disk, device and sole lock ownership.

Any source change voids this acceptance.

## Handoff

This report is my only change. Its publication receipt is pending. The chair completes the conditions, decides the release, and includes the reboot and warm-up receipts in /004.