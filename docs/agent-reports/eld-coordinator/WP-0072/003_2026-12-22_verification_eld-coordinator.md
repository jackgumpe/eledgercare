# WP-0072 / 003 · Incremental summaries on native Linux

| Field | Value |
| --- | --- |
| Path | `docs/agent-reports/eld-coordinator/WP-0072/003_2026-12-22_verification_eld-coordinator.md` |
| Reservation | [WP-0072](../../../../INDEX.md#wp-0072--native-linux-incremental-block-summaries) at `9f06c17b088e63e3d7fc3ad8084c84e2ad821761` |
| Author and publisher | eld-coordinator, local Ubuntu Codex CLI session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, OpenAI `gpt-6.3-astra`, exposed effort `max` |
| Category and UTC | Verification, 2026-12-22T01:26:47Z |
| Repository | jackgumpe/eledgercare, coordination/bootstrap, /home/eledgercare/dev/eledgercare |
| Base | `beaf2261cb8c92696faadfd1ee8c41195d92f9d9` |
| Frozen source and release | `cb688915a805e26007b0abb760ec836e793fe108` and `067e82f3c7b21fa669b839a8cfe5dd9ef3f4ef31` |
| Evidence and disposition | `2ce7693d9ce1d151d00f74c62d3dfdef87476231` and `cbba52f9724edad6e63669409f44848047db65d8` |
| Status and next owner | Accepted within measured scope. Return to Jack. |
| Previous | [WP-0071 / 003](../WP-0071/003_2026-12-22_verification_eld-coordinator.md) |

## Question and result

Jack authorized testing one calculation per completed block. Does it shorten a page relative to the WP-0071 cache that refreshes the entire table at each boundary? Compare both with stock for exactness. Apply the [predeclared decisions](../../../research/WP-0072/README.md#live-checks-and-decision) on the same dense synthetic page, including the diagnostic replay of the 156 updates.

Both methods matched exact checked stock values at every diagnostic visit. B processed 240 block slots versus 2,340 for A. Each method still invoked 156 reductions per page. B took longer in all four page pairs and won only three of eight update-only pairs. Median paired extra page time was 45.419 ms, below A's 514.853 ms range. Neither timing rule passed. Retain WP-0071 as the reference for future Linux research on summary reuse. This result cannot establish a general slowdown.

[Measured findings](../../../research/WP-0072/findings.md) · [Timings](../../../coordination/WP-0072/summary.json) · [Inventory and digests](../../../coordination/WP-0072/checks.json) · [Single-use release](../../../coordination/WP-0072/release.json) · [Return](../../../research/WP-0072/evidence/return.json).

## Independent review

The chair authored and ran the study. [Opus / 001](../../eld-owner-probe/WP-0072/001_2026-12-22_review_eld-owner-probe.md), published at `3c6453d3fa887d999eadbfeba155a3032191e812`, accepted the source and flagged CUDA reduction shape sensitivity. [Outcome review / 002](../../eld-math-reviewer/WP-0072/002_2026-12-22_review_eld-math-reviewer.md), published at `ec75a9e6fd1b71346ded25d1c612310d28cf405c`, independently reproduced both negative timing decisions and accepted closure without advancing the new method. The chair compared each CLI return with the unchanged reviewer commit. Claude Code reported claude-opus-5-5. Antigravity received the Gemini 4 Neon request and returned a session identifier. The actual metered Gemini model and both effort settings were unexposed.

## Operations, verification and resources

- Ran `python3 -I -B docs/research/WP-0072/check.py` including predecessor checks, then repeated in the pinned CPython 3.12.10 venv. With CUDA_VISIBLE_DEVICES empty, ran WP-0067 and WP-0072 checks with `--torch-cpu`. Both 4,356-visit comparisons, 15 cutoff cases, replay, exception restoration, duplicate rejection and 65 completed block growth tests passed. These CPU fixtures used pinned functions in a synthetic decoder.
- Before and after the live test, compared the installed lock and outputs of WP-0066/chair/record.py and docs/research/WP-0066/prepare.py on the checkpoint and notice using `cmp`. Installation, model, worker and raster records matched WP-0066. No downloads.
- Bound the sole RTX 5070 Ti lease after checking `nvidia-smi` and the preflight. Used `systemd-run --user --collect`, unit eld-wp0072-native-01.service, RuntimeMaxSec 4200, KillMode control-group, UMask 0077, with `systemd-inhibit --what=sleep --mode=block` around `/usr/bin/python3 -I -B docs/research/WP-0072/page_lease.py` in the primary worktree. All twelve slots and eighteen replay sequences succeeded. There were 109 supervisor observations over a 221.733 s suite, with 7,418 MiB peak owned at sampling and at least 17,638,629,376 bytes free on disk at sampling. The unit became inactive. Verified the recorded PIDs absent, the lock available and no compute jobs remaining.
- Ran `python3 -I -B docs/research/WP-0072/report.py` and reproduced the saved summary. Verified 125 file digests, 12 canonical outputs, two parity comparisons, ten cache histories, all page contrasts and eighteen update sequences separately. In-memory corruptions to parity, counts, tokens, restoration, update positions, paths, allocation and copy history, replay order, attempts, times, cutoff, lock, terminal or weights were rejected.
- To retain disk headroom the reviewers used sparse clones with shared local objects at ~/dev/eledgercare-worktrees/w072-claude and w072-gemini. No existing worktree or configuration was repurposed. The chair fetched the original reviewer commits into the product repository and verified normal owned pushes with `git ls-remote`. The isolated runtime, checks and original records remain in ~/eLedgerCare-Speed/WP-0072/. No activation dump, installed code change, production edit or persistent model change.

## Inventory and limits

The two shared ledgers are INDEX.md and CURRENT.md. New docs/research/WP-0072/ files are README.md, series.py, incremental.py, reuse.py, comparison.py, updates.py, page_worker.py, page_lease.py, report.py, check.py, findings.md and the 125 named evidence files in checks.json. New docs/coordination/WP-0072/ files are assignment.md, plan.md, release.json, summary.json, checks.json, source-review.json and outcome-review.json. The other additions are the two linked independent reports and this verification. Use `git diff --name-only beaf2261cb8c92696faadfd1ee8c41195d92f9d9 cbba52f9724edad6e63669409f44848047db65d8` for the prior inventory. This report and ledger closure follow the deliverable.

Only the diagnostic pages compared internal tensors directly. Timed calls retained position and output checks. Discarded tensors cannot be independently reconstructed offline. No quality, multi-document, multipage, broader hardware, training, deployment or product experiment was run. No follow-on execution released.
