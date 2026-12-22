# WP-0073 / 003 · Diagnosis of incremental summary cost

| Field | Value |
| --- | --- |
| Path | `docs/agent-reports/eld-coordinator/WP-0073/003_2026-12-22_verification_eld-coordinator.md` |
| Reservation | [WP-0073](../../../../INDEX.md#wp-0073--cost-of-incremental-summary-updates) at `c55b0bab62da6a0caec04ec526ef7f307e28f845` |
| Author and publisher | eld-coordinator, Ubuntu Codex CLI session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, OpenAI `gpt-6.3-astra`, recorded effort `max` |
| Category and UTC | Verification, 2026-12-22T01:48:46Z |
| Repository | jackgumpe/eledgercare, coordination/bootstrap, /home/eledgercare/dev/eledgercare |
| Base | `fcb77fd51292fa925987802598529d60443a3c90` |
| Source and release | `68c1148e3bf3179a5005b5c4c314b57dbfc82373`, `f1a8da8a7a5a6c358402afb05c4046225bfe2747` |
| Evidence and deliverable | `5c59471003380196947123304411a8eb631504e8`, `90bf28e67be640f773796e65e62b002cfc49cbc1` |
| Previous | [WP-0072 / 003](../WP-0072/003_2026-12-22_verification_eld-coordinator.md) |
| Status and next owner | Accepted as a diagnostic within these limits. Return to Jack. |

## Decision and basis

Jack asked why the reduction in summary calculations yielded no clear speedup. I interpreted that as authority for a bounded synthetic diagnosis and documentation, keeping the model and production untouched. [Findings](../../../research/WP-0073/findings.md) and [frozen method](../../../research/WP-0073/README.md) cover the equations, worked block example, control limitations, falsifiers, original page receipts and next useful test.

At fixed call count, removing 89.01% of unpadded input slots saved a median 2.27% in this fixture. Grouping the same new blocks into 12 calls saved a median 91.99% but required future keys. Moving padding and slicing out of the timed path and processing only the new blocks saved 6.091 ms on average. The append path added 6.525 ms on average over the pre-sliced control. B beat A in six of 24 rounds. Neither direction passed the consistency rule. Retain WP-0071. Neither a cause for the original page difference nor a general device bottleneck follows.

## Independent reviews

- [Opus 001](../../eld-owner-probe/WP-0073/001_2026-12-22_review_eld-owner-probe.md) at `62b46c02cfc1966ca0746a725dc8b53cc9b78bd8` accepted the source with two operational conditions. The [release](../../../coordination/WP-0073/release.json) records the unit, CPU and return commands and tightens the unit maximum from 420 to 250 seconds, with 8 seconds for stopping and more than 270 seconds left at admission. Verified the effective unit settings. No reviewed code changed.
- [Outcome 002](../../eld-math-reviewer/WP-0073/002_2026-12-22_review_eld-math-reviewer.md) at `cfa1f81ed5dcfaaf78ead3ba5c154452e4b75ab4`. The reviewer confirmed the signed decomposition and disposition. I keep the specific host dispatch explanation provisional since thread clocks can include polling. Only wall times are available per choice interval. The methods were balanced, while observer timestamps were unevenly distributed. See the sensitivity analysis in the findings.
- Both independent reviewers used their assigned sparse clones under ~/dev/eledgercare-worktrees/ and returned their own reports. The chair preserved identical bytes, authorship and separate review branches. [Source receipt](../../../coordination/WP-0073/source-review.json) and [outcome receipt](../../../coordination/WP-0073/outcome-review.json) record CLI identities, effort requests, sessions, return digests and publication. A requested setting alone does not verify actual effort.

## Executed checks and external effects

1. Confirmed clean shared worktree, handoff session, branch, remote and owned reservations. Ran `python3 -I -B docs/research/WP-0073/check.py` on the frozen revision. Reproduced the earlier median page and isolated deltas. Counts, schedule and negative fixtures passed. The pinned WP-0066 CPython 3.12.10 also passed with devices hidden, including `check.py --torch-cpu` for all tensor paths and dispatch counts. Before and after the suite, the installed file inventory and lock matched WP-0066 byte for byte.
2. Bound the exact release and actual device, checked no competing compute, obtained the product lock and started the user systemd service with the recorded arguments. All six paths passed the excluded byte check. Completed 24 balanced rounds without a retry, failed attempt or dropped pair. Supervision recorded 18 observations in 9.877 s, 322 MiB peak observed device ownership and 17,542,324,224 bytes minimum free disk at sampling. Torch reserved at most 60 MiB. Service inactive, supervisor and worker gone, no compute jobs, lock reacquired and returned. [Return receipt](../../../research/WP-0073/evidence/return.json).
3. Ran `python3 -I -B docs/research/WP-0073/report.py`. The 207 file digests, schedule, work counts and recorded arithmetic passed. Output matched summary.json byte for byte. Independently checked the signed telescoping identity in all 24 rows and the two supplemental commands in the findings. In-memory changes to 18 individual fields covering bindings, service and lock, completion, order, clocks, arm, volume and check coverage were rejected. My first scratch corruption changed both the reference and observed platform together, leaving them equal. Restricting the test to the new receipt gave the intended failure. No stored receipt changed.
4. Private records and CLI returns remain under ~/eLedgerCare-Speed/WP-0073/. The two new sparse checkouts w073-claude and w073-gemini use shared local Git objects. Normal owned pushes were checked with `git ls-remote`. No dependency, checkpoint, configuration or production edit. No new OCR, live page attribution, training, customer document, long-context or fleet test.

## Inventory and handoff

New files under docs/research/WP-0073/ are README.md, experiment.py, worker.py, lease.py, report.py, check.py, findings.md and the 207 evidence files named in [checks.json](../../../coordination/WP-0073/checks.json). Under docs/coordination/WP-0073/ they are assignment.md, plan.md, release.json, checks.json, summary.json, source-review.json and outcome-review.json. Other changes are the two independent reports, INDEX.md and CURRENT.md. Inspect `git diff --name-only fcb77fd51292fa925987802598529d60443a3c90 90bf28e67be640f773796e65e62b002cfc49cbc1`. This verification and final ledger entries follow that inventory. No further run or integration is released.
