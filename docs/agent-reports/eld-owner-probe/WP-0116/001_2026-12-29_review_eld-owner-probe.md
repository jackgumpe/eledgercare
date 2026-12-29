# WP-0116 / 001: Source and runtime review of the page 186 replay

- Report path: `docs/agent-reports/eld-owner-probe/WP-0116/001_2026-12-29_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0116, report 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-6 as exposed to this session. Effort xhigh requested, actual effort not exposed
- Execution environment: Claude Code, session 6bb040b1-5213-4db9-bf1a-8b2745553c2b (dispatch metadata)
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T21:10:55Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0116-runtime
- Base and inspected revision: 3ec2769def3eb6271853b835ece54e23591bd0c0
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted for one matched run of window 62**, after the CPU preflight passes and a sole lease is released. I found no source blocker. This is an independent review. I wrote none of the reviewed code. This role also held the WP-0115 source review.

## Findings

**Mask.** At index 1995 the repetition rule excludes only space 223, matched at 1909. Three page markers have appeared and 70 IDs follow the last, so the page rule changes nothing and end-of-sequence stays eligible. The probe requires exactly these transitions.

**Exception.** The wrapper restores the original guard before the call at 864. The monitor accepts a space whitelist only there and stops the run if one appears at 1995.

**Discriminator.** Comma 14 wins with only 223 masked and has the lower index. Restoring space therefore changes the choice exactly when its score is strictly higher. A tie keeps comma. The result is local to this prefix and says nothing about page recovery.

**Observation.** The first copy precedes the in-place mask and the others follow each guard's return. Tool 3 does not collide with the native witness on tool 4. The copies add synchronization but do not alter scores.

**Retention and identity.** Output and score records are saved before page, stop, call-count, byte and score checks. Acceptance then requires the archived output bytes, the six earlier vectors and one exception.

**Resources.** The worker and lease keep the WP-0115 structure with one slot, a 1,200-second series and an 1,800-second lease. Memory, disk, log and foreign-process gates remain active.

## Verification

| Operation performed here | Result |
| --- | --- |
| `git rev-parse HEAD` and `git status --short --branch` | Expected revision, clean |
| `python3 -I -B docs/research/WP-0116/check116.py` | 6 tests passed in 5.870 s |
| `sha256sum --check --quiet docs/coordination/WP-0116/offline-inputs.sha256` | Passed with no output |
| Direct source reading | Checkpoint guards and decode loop, native witness and observer, WP-0113 to WP-0115 predecessors |

The dispatch supplied the WP-0116 sources, plan, assignment, `rules115.py` and `tap115.py`. I reviewed them as supplied. The late scores in the tests are synthetic and predict nothing about the checkpoint.

## Required before release

1. Pass `cpu116.py` in the pinned environment with CUDA hidden. I did not run it because it was outside my permitted commands. It covers successful retention and real tensor copies, which `check116.py` does not.
2. Commit the accepted review receipt and exact release. Neither file exists at this revision.
3. Apply the planned 1,300-second systemd watchdog at launch. The lease source does not enforce it.

## Optional limitations

- A monitor failure, timeout or restoration error before the save step can lose the in-memory scores. The plan discloses partial evidence before native return. Treat any such loss as inconclusive, without retry.
- The hash manifest omits the WP-0116 sources and `WP-0067/paired_observer.py`. The release check covers both by rejecting any change under `docs/research` after the reviewed revision.

## Gaps and handoff

No command was denied. I ran no model, device or environment check and changed no files. No source correction is required. The coordinator should publish this report unchanged, complete the three release steps and send the returned evidence to eld-math-reviewer for /002.