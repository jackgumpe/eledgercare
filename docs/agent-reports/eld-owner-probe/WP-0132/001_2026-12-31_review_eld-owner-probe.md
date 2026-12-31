# WP-0132 / 001: Independent systems review of adaptive field localization

- Report path: `docs/agent-reports/eld-owner-probe/WP-0132/001_2026-12-31_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0132, /001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-6 reported by the session, xhigh requested, effective effort not exposed
- Execution environment: Claude Code CLI, session 1969351f-fe8b-4c0a-9db9-e4fc94b20a66 (from dispatch)
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-31T04:23:30Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0132-systems
- Base and inspected revision: 27d134cf6765bee5f56ef02f049af2c0596e92da
- Related reports: WP-0132 / 003, 004, 005, 006
- Status: accepted as synthetic development evidence, text corrections requested
- Next owner: eld-coordinator

## Summary

I found no blocker in the source, saved measurements or separation of roles. Two omissions in `findings.md` should be corrected before /003 closes. Neither needs a rerun. I authored none of the reviewed work.

## Verification

HEAD matched the pin, and the worktree was clean before and after.

| Exact command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0132/local132.py` | Passed, 6,160 scale checks and 1,024 neighborhoods |
| `python3 -I -B docs/research/WP-0132/lattice132.py` | Passed, 781 brute-force cases |
| `python3 -I -B docs/research/WP-0132/learned132.py` | Passed, 1,093 cases and both collisions |
| `python3 -I -B docs/research/WP-0132/compare132.py check` | Matched `results.json` |
| `python3 -I -B docs/research/WP-0132/disagree132.py check` | Matched `disagreement.json` |
| `/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0132/extract132.py verify` | All 192 pages agree |

I read the four scripts not embedded in the dispatch and searched the saved counts. The assignment, handoffs and comparison scripts were supplied readings.

## Findings

**Separation holds.** Proposal functions receive only runs and height. Labels enter at scoring, in the offline ceilings and in the declared perturbations. The executed paths load no model.

**Revisions match their descriptions.** The local rule shares scale only in its uncertain band. The global rule admits whole path witnesses within both budgets. Archived first designs match their pinned hashes.

**The two-path ceiling is sound.** Blocks meet only at shared cuts, so summing each block's better count is exact. It uses labels and does not show that a selector exists.

**Contact and training remain hypotheses.** The contact bit fixes the two listed collisions but not the diagonal case. The field-linking score is properly labeled a proposal.

## Corrections requested

1. **Report the two-path cost under stress.** The 1.50% overhead applies only to unmodified print. With wider internal gaps, frames rise 43.6% over the global primary, from 238,711 to 342,808, and 1,107 of 1,116 lines disagree. The height-relative control finds the same 393 IDs and more words, 9,557 against 9,520, using 237,086 frames. The recommended arm loses to a simpler control there.
2. **Report the local revision's sensitivity to order.** Its net gain falls from 164 words to 12 when the order blocks move, with coverage of 9,344 against 9,494. The stress table shows only unchanged IDs.

One optional wording fix remains. `findings.md` calls ceil(8w/h) the reader's input size. The reader defines it as output frames, with four input columns each.

## Limits and gaps

- One known synthetic register supplies every page, so 444 hits are not 444 independent layouts.
- Frame counts omit per-crop overhead and do not establish latency or 16 GB fit. A whole-line frame total would help the next comparison.
- The supplied log places the scoring freeze before results and the exploratory arm after them. I did not inspect those commits or verify that authors were blind to scores.
- I did not confirm the quoted 6/444 result or the 32 MiB reader tensor figure.
- No command was denied. No inference, training or GPU work ran.

## Handoff

eld-coordinator should add both corrections to the findings or /003, then publish this report unchanged. This review supports the proposed next comparison as a design only. It releases no model, fit or product change.