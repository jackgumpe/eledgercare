# WP-0074 / 003 · Priority 2B validation on native Linux

| Field | Value |
| --- | --- |
| Path | `docs/agent-reports/eld-coordinator/WP-0074/003_2026-12-22_verification_eld-coordinator.md` |
| Reservation | [WP-0074](../../../../INDEX.md#wp-0074--priority-2b-linux-summary-validation-and-decode-timing) at `dcb35bea7a97b773342a30dc4837f3147b66f134`, correction review reserved at `e2b2dd28592bad1738b259091ca5162d518b105a` |
| Author and publisher | eld-coordinator, local Ubuntu Codex CLI session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, recorded OpenAI `gpt-6.3-astra`, effort `max` |
| Category and UTC | Verification, 2026-12-22T03:46:34Z |
| Repository | jackgumpe/eledgercare, coordination/bootstrap, /home/eledgercare/dev/eledgercare |
| Base | `da8ef6513ac26c438bd1aee863cced6fa7893bfd` |
| Source and release | `2e8fb16c7afe6b18098795f01a5faf366394b68b` and `dc9853be827131f8e9b5650372fcc93ba8de265a` |
| Evidence and disposition | `a092333063b0fa17f1c20f5612946ffcdabd52b0` and `0cbdc526b003bd87c4e9d524e3236246c9f9e445` |
| Previous | [WP-0073 / 003](../WP-0073/003_2026-12-22_verification_eld-coordinator.md) |
| Status and next owner | Accepted within measured scope. Return to Jack. |

## Decision

Jack authorized varied-input validation of the WP-0071 cache and reassessment of remaining decode costs. I selected the short note from WP-0015, the distinct materials order on page 7 of WP-0023 and the first three inspection pages of WP-0015, including the blank page, in a single three-page request. Page 4 is outside this window. The [method](../../../research/WP-0074/README.md) defines the exactness obligations, six-pair screen per case, sampling and leader rule.

[Results](../../../research/WP-0074/findings.md) show full parity over 6,384 paired diagnostic layer visits and elapsed wins in all 18 pairs. Paired median time saved was 5.06%, 7.23% and 6.63%. The same time direction held after first choice and each median saving exceeded its own stock range. The block selection group led the four requested regions in all six cached profiles but cleared the timing-shift rule only on single pages. Recommend a lower-overhead selection comparison on the multipage input ahead of history work. No general rate or new accuracy claim.

## Independent reviews and amendments

* [Source 001](../../eld-owner-probe/WP-0074/001_2026-12-22_review_eld-owner-probe.md) at `8dd5cacdf145d3293e4d47a2aa38c574fc555c9d` found a stale request-11 timestamp in `671921b7b6ade175bfa3e155050bbfe925dd62a3`. This would have put all remaining requests under a single 360 s deadline. I derived the final index from the bound slot count, checked the recorded slot and time, and added positive and negative tests. [Review 004](../../eld-owner-probe/WP-0074/004_2026-12-22_review_eld-owner-probe.md) at `4960ec57cbdb5e2673c96033cd7e9cc0a9b67cbf` accepted the correction before launch. Neither the comparison nor its decision changed.
* [Outcome 002](../../eld-math-reviewer/WP-0074/002_2026-12-22_review_eld-math-reviewer.md) at `206979b79061130c94c136fc2a61abd82507fe8b`. The reviewer independently reproduced the evidence checks, elapsed and post-first decisions and limits of the three-page ranking. I agree with the recommendation to measure block selection with fewer timing hooks and explicitly retain the short input's first-choice regression.
* The first outcome review command timed out after 570 s with no returned report. The chair resumed the same reviewer session on the unchanged evidence. My resume note mistakenly cited the preceding packet's base `fcb77fd51292fa925987802598529d60443a3c90`. The reviewer correctly identified the WP-0074 base in the reservation and confirmed the exact evidence HEAD `a092333063b0fa17f1c20f5612946ffcdabd52b0` in the assigned worktree. No device work repeated. Each author used the assigned sparse clone and returned an independent report. The chair published unchanged bytes with authorship. The [initial](../../../coordination/WP-0074/source-review.json), [correction](../../../coordination/WP-0074/correction-review.json) and [outcome](../../../coordination/WP-0074/outcome-review.json) receipts identify CLI routes, requests, actual exposed information, sessions, inspections and publications. The CLI's requested model and effort do not by themselves verify runtime settings.

## Checks and external effects

1. Confirmed repository, remote, clean branch, ledger and role. Froze inputs at `9b3b0562af48d191046d3e3d4263310c81c5299c`. The first push reported failure. Nonforced retry and remote verification succeeded. Rendered warm-up and five input pages through the pinned CPython 3.12.10 environment with hidden GPUs. All selected 300 dpi rasters matched their earlier hashes.
2. Ran `python3 -I -B docs/research/WP-0074/check.py` on the initial and corrected candidates. Repeated the WP-0066 installation and model checks, WP-0067 observer checks, WP-0074 rasters, checks and `check.py --torch-cpu` on the corrected source before admission. All passed, including 720 synthetic CPU visits, 15 cutoff cases, clock anchors, restoration and deadline controls. Rechecked the installation, model and raster records byte for byte after return. [Release commands](../../../coordination/WP-0074/release.json).
3. Used one supervised owner-only RTX 5070 Ti series with nonblocking lock, temporary sleep inhibitor and private worker group. Verified the user unit's 2500 s runtime cap, 8 s stop timeout and control-group cleanup. Exactly one load, one warm-up, six diagnostic calls, 36 ordinary timed calls and six profile calls completed in 468.633 s without retries. Observed 229 ownership samples, 7,418 MiB peak owned device memory at sampling and 17,420,271,616 bytes minimum free disk at sampling. Verified unit inactive, worker, supervisor and unit PIDs absent, lock available and zero compute jobs. [Return](../../../research/WP-0074/evidence/return.json).
4. Ran `python3 -I -B docs/research/WP-0074/report.py` and matched summary.json byte for byte. A separate standard-library reconstruction checked 301 hashes, 49 slots, pairing, per-layer refresh positions, repeated output records, switching steps, both clocks and profile partitions. Seventeen in-memory receipt corruptions failed as expected. Two further injected stale masks on layer 7 at steps 71 and 209 were rejected. The first scratch invocation of this last check omitted the worker's import paths and stopped on a missing bench module. Loading the same entry point as check.py fixed the scratch setup. No saved data changed.
5. Private records remain under ~/eLedgerCare-Speed/WP-0074/. The sparse reviewer clones under ~/dev/eledgercare-worktrees/w074-claude and w074-gemini share local objects. Normal owned branch publications were verified with `git ls-remote`. No persistent service, dependency, model or production change.

## Inventory and limits

Under docs/research/WP-0074/ the additions are README.md, inputs.py, series.py, reuse.py, comparison.py, page_lease.py, page_worker.py, report.py, check.py, findings.md and the 301 evidence paths in [checks.json](../../../coordination/WP-0074/checks.json). New docs/coordination/WP-0074/ files are assignment.md, plan.md, rasters.json, release.json, summary.json, checks.json, source-review.json, correction-review.json and outcome-review.json. Other changes are INDEX.md, CURRENT.md and three independent reports. Inspect `git diff --name-only da8ef6513ac26c438bd1aee863cced6fa7893bfd 0cbdc526b003bd87c4e9d524e3236246c9f9e445`. This chair report and the final ledger updates follow that inventory.

Only diagnostics compared transient tensors directly. Host regions include monitoring, submission and waiting. One device and repeated synthetic inputs cannot establish general performance, model accuracy, speed on longer histories or a device bottleneck. No new optimization, product integration, customer document, training, deployment or further run released.
