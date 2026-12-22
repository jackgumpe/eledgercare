# WP-0071 / 003 · All-layer summary reuse on native Linux

| Field | Value |
| --- | --- |
| Path | `docs/agent-reports/eld-coordinator/WP-0071/003_2026-12-22_verification_eld-coordinator.md` |
| Reservation | [WP-0071](../../../../INDEX.md#wp-0071--native-linux-page-test-of-completed-summary-reuse) at `7ca248bdbd5e961fd85b62ab977c34dd609a5f6c` |
| Author and publisher | eld-coordinator, local Ubuntu Codex CLI session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, OpenAI `gpt-6.3-astra`, exposed effort `max` |
| Category and UTC | Verification, 2026-12-22T00:44:34Z |
| Repository | jackgumpe/eledgercare, coordination/bootstrap, /home/eledgercare/dev/eledgercare |
| Base | `b0a4b38e2dc6da92b303e154db64b636575fdd35` |
| Frozen source and release | `0bfa4a020a512161616eb85f0bcbe8713c7e8f9e` and `4003b6bff231735014f4bb96348129bf04c77688` |
| Evidence and disposition deliverable | `f06d6df01fbc452ebf9ee14c2ba082381d631b3d` and `14fda5010c0389993f13b43fe20bddd66793bcb4` |
| Status and next owner | Accepted within the measured scope. Return to Jack. |
| Previous | [WP-0070 / 003](../WP-0070/003_2026-12-21_verification_eld-coordinator.md) |

## Objective and decision

Jack authorized the twelve-layer test recommended after WP-0070. Check exact parity before balanced full-page measurements, then require consistent improvements larger than the stock variation under the [predeclared rule](../../../research/WP-0071/README.md#decision-rule-for-the-page). All 4,356 diagnostic visits matched the checked values. Across four timed pairs reuse saved a median 1.403 seconds per page and 7.49% as the median paired fraction, above the 1.045 s stock range in absolute time. All page and after-first intervals improved. The shortest gain was 0.181 s. In an exploratory check its final 90 intervals took longer, a reminder that individual time segments vary. Page-level Torch memory peaks were identical.

[Findings](../../../research/WP-0071/findings.md) · [Paired measurements](../../../coordination/WP-0071/summary.json) · [Inventory and digests](../../../coordination/WP-0071/checks.json) · [One-use release](../../../coordination/WP-0071/release.json) · [Return](../../../research/WP-0071/evidence/return.json).

## Independent evidence

The chair wrote the research source and ran the experiment. [Opus / 001](../../eld-owner-probe/WP-0071/001_2026-12-22_review_eld-owner-probe.md) at `309c79b7f36785c4b302590be02905326d2d0ca1` accepted the source for separate admission, with caveats on timed checks, failure diagnosis and generalization. [Outcome review / 002](../../eld-math-reviewer/WP-0071/002_2026-12-22_review_eld-math-reviewer.md) at `ccc0a9d48916bae9620e0d977cb729d6e6157168` independently reproduced the summary and accepted the single-page result, identifying the need to extend coverage to page transitions, additional inputs and real candidate diversity. The chair preserved the unchanged reports on their owned branches and verified the bytes against each CLI response. Claude Code metered claude-opus-5-5. Antigravity received a Gemini 4 Neon request and recorded a session. Its metered model was not exposed. Neither effort was independently metered.

## Checks, failures and external effects

- Ran `python3 -I -B docs/research/WP-0071/check.py` on the frozen source including predecessor regressions. Repeated in the pinned CPython 3.12.10 environment and also ran the WP-0067 and WP-0071 checks with `--torch-cpu` and devices hidden. A preliminary CPU fixture lacked Python builtins in its synthetic module. Supplied the standard builtins before freeze. The corrected check passed 4,356 synthetic visits, 15 cutoff cases and exception restoration. CPU calls used the real score, selection and attention bodies with a synthetic decode driver.
- The chair compared the lock and used the isolated WP-0066/venv/bin/python with `-I -B` to run WP-0066/chair/record.py and docs/research/WP-0066/prepare.py on the original checkpoint and notice before and after. The installation and preflight outputs matched the admitted records by `cmp`.
- Checked `nvidia-smi` and bound the observed sole RTX 5070 Ti. Used `systemd-run --user --collect`, unit eld-wp0071-native-01.service, RuntimeMaxSec 4200, KillMode control-group, UMask 0077 and `systemd-inhibit --what=sleep --mode=block` around `/usr/bin/python3 -I -B docs/research/WP-0071/page_lease.py` from this worktree. Observed the owned service and PIDs. The service completed 11/11 calls, with 103 supervisor observations, 7,418 MiB observed peak owned memory and at least 17,775,058,944 bytes free on disk at the sampled points. The suite took 208.753 s. All ten dense calls matched the stock page. The separate cutoff fixture passed every one of its 15 cases. The unit became inactive. The recorded processes exited, the lock was reacquired and returned, and no compute jobs were present on recheck.
- `python3 -I -B docs/research/WP-0071/report.py` reproduced the saved summary. Recalculated six sets of paired contrasts from original records and verified the 73 file digests. In-memory faults in gate counts, tensor receipt, token, restoration, build count, block crossing, path, timing, tie case, lock, terminal and weights were rejected.
- The chair retains isolated caches, observations and CLI returns in ~/eLedgerCare-Speed/WP-0071/. The two reviewer worktrees under ~/dev/eledgercare-worktrees/ remain on their assigned branches. Normal non-forced pushes and `git ls-remote` verified publication. Model files, libraries, application, shared services and earlier evidence remain unchanged.

## Change inventory and limits

The only modified files are CURRENT.md and INDEX.md. Additions under docs/research/WP-0071/ are README.md, series.py, reuse.py, comparison.py, page_worker.py, page_lease.py, report.py, check.py, findings.md and all 73 evidence files named in checks.json. The added docs/coordination/WP-0071/ files are assignment.md, plan.md, release.json, summary.json, checks.json, source-review.json and outcome-review.json. The remaining paths are the two linked independent reports and this verification. The chair report and final ledger update follow the deliverable. Use `git diff --name-only b0a4b38e2dc6da92b303e154db64b636575fdd35 14fda5010c0389993f13b43fe20bddd66793bcb4` for the preceding inventory.

The byte comparisons used live tensors on the two verification requests. Those tensors were discarded. Timed reads carry the normal witness and exact output checks. No additional hardware, input family, multipage trial, quality intervention, production integration or successor execution is released.
