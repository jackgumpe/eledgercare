# WP-0070 / 003 · Native Linux router comparison

| Field | Value |
| --- | --- |
| Path | `docs/agent-reports/eld-coordinator/WP-0070/003_2026-12-21_verification_eld-coordinator.md` |
| Reservation | [WP-0070](../../../../INDEX.md#wp-0070--priority-2-native-linux-attention-routing) at `3fe0e7e464e1d453ccb70f6b918e83877ae1a08c` |
| Author and publisher | eld-coordinator, local Ubuntu Codex CLI session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, OpenAI `gpt-6.3-astra`, exposed effort `max` |
| Category and UTC | Verification, 2026-12-21T23:57:56Z |
| Repository | jackgumpe/eledgercare, coordination/bootstrap, /home/eledgercare/dev/eledgercare |
| Starting revision | `3f2d50f8d577dd7df4c933c39007e9c1d6adcded` |
| Source and release | `0371ee8e306f1ef8dd675a21d7858475fa8c459e` and `a801cdca26cb34cccc9e76c838b1b6b2e6b9f748` |
| Evidence and disposition deliverable | `b0e7cd46166062ad6e9532697d4bdbe8ce1d3458` and `04eb479b341b2302a4bc5e2388842f2c8f9fdb42` |
| Status and next owner | Accepted within the measured scope. Jack receives the decision. |
| Previous | [WP-0069 / 003](../WP-0069/003_2026-12-21_verification_eld-coordinator.md) |

## Objective and decision

Jack authorized the refocused Priority 2 test. We separated attention input preparation and selection costs and compared two one-layer changes against fresh and original controls. All stock and replay checks passed. Summary reuse was faster in all eight balanced blocks against both controls, with median paired reductions of 20.48% versus fresh and 22.33% versus native. Vector reuse lost one comparison to fresh. The projection and normalization group cleared the host timing screen. The lead for entmax did not. The proposed next experiment is to test summary reuse alone in full-page research runs under a new protocol.

## Evidence and review map

[Question, invariant and decision rule](../../../research/WP-0070/README.md) · [Measured results](../../../research/WP-0070/findings.md) · [Recorded comparisons](../../../coordination/WP-0070/summary.json) · [Release](../../../coordination/WP-0070/release.json) · [Integrity checks and file inventory](../../../coordination/WP-0070/checks.json) · [Return](../../../research/WP-0070/evidence/return.json).

The chair wrote the research source and ran the experiment. [Opus / 001](../../eld-owner-probe/WP-0070/001_2026-12-21_review_eld-owner-probe.md), published at `6a8bd5d5df12107e6d2fa76d37c72f7c41aaae0c`, cleared that source for separate admission. The chair verified tool IDs 4 and 3, pinned the revision, reviewer, preflight and device, then used the outer watchdog and sleep inhibitor. [Neon / 002](../../eld-math-reviewer/WP-0070/002_2026-12-21_review_eld-math-reviewer.md), published at `381ae49811e10d5d3585494f8935e49575822a99`, accepted the bounded result after reproducing the timing evidence and raised the 16-candidate tie case for the next check. Both independent returns were preserved byte for byte by the chair. The CLI receipts distinguish requests from metered identity. Claude Code reported claude-opus-5-5. Antigravity recorded the requested Neon route and session. It did not expose a metered model. Neither effort setting was independently metered.

## Checks and external effects

- Ran `python3 -I -B docs/research/WP-0070/check.py` and repeated with the pinned CPython 3.12.10, including WP-0069, WP-0067 and predecessor regressions. Ran WP-0067/check.py and WP-0070/check.py with `--torch-cpu` in that venv and CUDA_VISIBLE_DEVICES empty. Compared 363 seeded CPU positions to native function bodies, checked 30 selector cases and rejected a deliberate signed-zero mismatch. An early synthetic fixture lacked three selector line anchors. Corrected before freeze. The fixture failure occurred before the sole device run. A separate temporary receipt fixture rejected six altered records.
- With the same isolated interpreter ran WP-0066/chair/record.py and docs/research/WP-0066/prepare.py on the admitted checkpoint and notice before and after. Compared installed files, the lock and both renderings against WP-0066 by `cmp`. Both checks matched before and after.
- Used `nvidia-smi` for compute ownership and device identity. Started the single detached `eld-wp0070-native-01.service` with `systemd-run --user --collect`, RuntimeMaxSec 4200, KillMode control-group and `systemd-inhibit --what=sleep --mode=block` around `/usr/bin/python3 -I -B docs/research/WP-0070/router_lease.py` from this working tree. Observed service identity and process ancestry. Completed 10/10 pages, 36/36 layer sequences and 30 startup edge checks. There were 106 supervisor samples, 8,192 MiB peak owned at sampling, at least 19,142,868,992 bytes free disk at sampling and no observed foreign compute. The service was inactive, the observed PIDs had gone, the lock was reacquired and returned, and no compute jobs remained at recheck.
- Ran `python3 -I -B docs/research/WP-0070/report.py` against private and published receipts. Compared both outputs byte for byte. Recomputed all five paired contrasts, eight sets of host intervals and 148 file digests separately. Nine in-memory changes to the real evidence were rejected, covering lost timing events, wrong token choice, impossible attempt time, missing edge case, changed digest, incorrect rebuild or verification counts, missing return and changed router weights.
- Retained private installation checks, isolated caches, raw supervisor records and reviewer returns in ~/eLedgerCare-Speed/WP-0070/. The w070-claude and w070-gemini worktrees under ~/dev/eledgercare-worktrees/ remain on the assigned review branches. Published and verified owned branches by normal push and `git ls-remote`. No shared service, application, dependency, original checkpoint or prior evidence changed.

## Path inventory and limits

All path changes are additions within WP-0070 except the two shared ledgers INDEX.md and CURRENT.md. Under docs/research/WP-0070/ the source set is README.md, positions.py, bench.py, router_worker.py, router_lease.py, report.py and check.py. The analysis is in findings.md. All 148 evidence files appear by name and SHA-256 in checks.json. Under docs/coordination/WP-0070/ are assignment.md, plan.md, release.json, summary.json, checks.json, source-review.json and outcome-review.json. The only other files are the two linked independent reports, this report and the later ledger closeout. The exact inventory is reproducible with `git diff --name-only 3f2d50f8d577dd7df4c933c39007e9c1d6adcded 04eb479b341b2302a4bc5e2388842f2c8f9fdb42`.

This experiment retained the history of a single layer on one synthetic page in memory. Offline review covers the recorded comparisons and timing arithmetic. It cannot recheck tensor equality from serialized inputs. No treatment ran during generation. Whole-page speed and quality effects remain unknown. No modified model, training, deployment, customer data, production integration or successor release was involved. The measured stock path still produces the known seal ID error.
