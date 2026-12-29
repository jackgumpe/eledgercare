# WP-0118 / 001: Independent preflight, source and runtime review

- Report path: `docs/agent-reports/eld-owner-probe/WP-0118/001_2026-12-29_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Route: Claude Code, requested `claude-opus-5-6` at xhigh. The session reports `claude-opus-5-6`. Effort is requested only.
- Session: dispatch names `57e2b443-42dd-4c8a-a915-2eaa531c3ba1`. A local tool-output path shows `57303b01-e87a-435d-8287-f39b8c5ebced`. The coordinator should reconcile these.
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T23:54:07Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0118-runtime`
- Base and inspected revision: `e8fdae85475beb32e56961d52fc38bdc2335645d`
- Status: accepted
- Next owner: eld-coordinator, /003

## Disposition

**Accepted** for one nine-slot supervised diagnostic release at this exact revision. I found no release blocker and require no corrections. This grants no execution authority and does not accept either algorithm. I authored none of the reviewed source.

## Checks I ran

| Check | Result |
| --- | --- |
| Offline input manifest | Passed with no mismatch |
| `check118.py` | 6 tests passed |
| `challenge118.py` | 44 cases, 132 calls, 0 failures, policy hash `412c3144…e03fca9` |
| Git revision and status | Expected revision, clean before and after |

I directly read both native guards, the generation loop, strict reader, witness, return validator, challenge suite and recount. Policy, probe, grader, layout, worker and lease source came embedded in the dispatch. The CPU tensor, tokenizer and raster results in `cpu.txt` are chair evidence that I did not reproduce.

## Findings

- **Guards and order.** The reconstruction matches the native 1,024-ID window, including the 990-step limit, and the page rule's precedence. Each wrapper calls its original once. The hooks are restored on failure.
- **Oracle.** The selector receives only the arm, generated IDs, scores, fragments and used keys. Case names, references and archived tokens enter after generation.
- **Skipped fragments.** I found no viable fragment that the completion rule marks dead. Unknown text above a legal survivor makes B abstain.
- **Prior controls.** On a shared history, the first change requires a native fragment that already makes the page unreadable to the strict parser. Later pages can still regress, as page 186 did on A's earlier path. The grader reports that loss.
- **Budget and limits.** The 24,000-token allowance matches the call settings. Event, slot, suite and lease limits are consistent.

## Limitations, not blockers

1. **Right edges on dense pages are unscored.** A box with correct left, top and bottom but a right edge moved from 624 to 900 passes. Stock page 184 has no accepted boxes, so its comparison is empty exactly where recovery matters. /003 should list the retained page 184 boxes and make no right-edge claim.
2. **Small shifts can pass.** Errors within 8 points are accepted. Dense orders are 50 points apart, so a neighboring order's top fails.
3. **A failure during generation loses that slot's partial history.** Outputs and scores are saved only after the call returns. Event exhaustion, a certificate mismatch or a timeout leaves the start record and a failure or terminal status. Report such a slot as attempted and failed.
4. **An early failure stops the series.** A runaway A or B output on the first window would leave the synthetic cases untested.
5. **The synthetic pages may not trigger a conflict.** A clean result there would not show how either rule handles a repeated coordinate.

## Not run

I did not run the policy or layout unit tests, `cpu118.py`, or any tokenizer, raster, tensor, model or device check. No permitted command was denied. Nine fixed requests cannot establish general safety, accuracy or speed.

## Handoff

/003 should bind this publication and the inspected revision in the source receipt, then complete its own release and GPU ownership checks. Any change to reviewed source needs a new review.