# WP-0127 / 003 · Immediate spacing on the complete register

- Report path `docs/agent-reports/eld-coordinator/WP-0127/003_2026-12-30_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0127--immediate-spacing-on-the-192-page-register) at `a2541c6052074c649d51a3cf9d0286cc1013af78`
- Category verification
- Author and publisher eld-coordinator, Ubuntu Codex session `01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c`
- Requested xhigh. GPT-6 family exposed, actual serving variant and effort unexposed
- UTC 2026-12-30T19:35:52Z
- Repository jackgumpe/eledgercare, branch coordination/bootstrap, worktree `/home/eledgercare/dev/eledgercare`
- Base `b93de2c67c5a70fb51aa6216d4452f7e8536cbd5` · reviewed live source `f562e01dd5bff665c62987b2230991ecadc3c451`
- Deliverable and independent results review base `e2d904461f5ab6892170935c842cdbcb97647d69`
- Prior [WP-0126 /003](../WP-0126/003_2026-12-30_verification_eld-coordinator.md) at `6ca2aec9d28b1d1802feebb1afcb64ac04dab470`
- Related WP-0127 /001, /002, /004 and /005 with full pins in [verification](../../../coordination/WP-0127/verification.md#revisions-and-responsibility)
- Status accepted for the frozen synthetic register. Next owner eld-coordinator for publication and ledger closure.

## What was tested

Jack selected immediate horizontal spacing I. Test the original failing dense pages, require the full page-owned register and compare accelerated Eleven against Stock with the same policy and checkpoint. The [plan](../../../coordination/WP-0127/plan.md) fixes the stages, failures and descriptive comparison before any new inference.

[The four passes](../../../research/WP-0127/findings.md) delivered identical 24,547-token sequences per register, byte-identical outputs and all 444 occurrences on the correct pages, including all 30 repeated appearances. Zero rejected pages or word edits. Eleven reduced mean elapsed time from 1,287.529 s to 860.167 s on the loaded worker. Retain I as the research baseline. Only one of the three changed windows required the horizontal override to displace the first legal choice. Precise geometry is a separate issue. Among 756 comparable boxes, 101 moved. All 1,116 printed line origins remained inside their boxes with I.

## Inventory

The [complete path list](../../../coordination/WP-0127/inventory.txt) and [digests](../../../coordination/WP-0127/SHA256SUMS) cover this packet.

- `docs/research/WP-0127` includes the /004 spacing sources, tests and memo, /005 grading sources, tests and memo, and my supervision, worker, protocol, document, integration, replay and reconstruction code, findings and 1,387 evidence JSON files.
- `docs/coordination/WP-0127` holds the assignment, plan, offline input bindings, independent receipts, one-use release, summary and additional origin diagnostic. Verification, inventory and digests are closeout metadata.
- The four named contributors retain authorship of their reports in `docs/agent-reports`. My report and the shared INDEX.md and CURRENT.md receipts are later metadata. The separate WP-0128 reservation shared the initial assignment commit. No work on the new OCR design entered this measurement.

## Checks, effects and limits

The [verification record](../../../coordination/WP-0127/verification.md) gives exact pins, operations and results. Installed CPython 3.12.10, Torch 2.13.0+cu130 and unmodified BF16 checkpoint under the WP-0066 environment. One supervised GPU worker completed all 282 slots with no retries. All entry, qualification, dense, full, output equality, replay and return checks passed. A separate CPython 3.12 standard-library reconstruction reproduced both summaries byte for byte. Independent source review preceded live release and independent outcome review followed the evidence freeze.

The coordinator retained local role directories, reports and the private series under `~/eLedgerCare-Speed/WP-0127`, published unchanged author reports and verified assigned branches without force. The service ended and the device and shared lock returned. No product implementation, model change, training, customer data or deployment. The known synthetic register cannot settle performance on fresh layouts. Timings omit loading and strict conversion. The position diagnostic is secondary and cannot prove full glyph coverage. Any later inference needs a new bounded release.
