# WP-0094 / 004 · Verification of the isolated attention projection result

- Report path `docs/agent-reports/eld-coordinator/WP-0094/004_2026-12-26_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0094--linux-isolated-attention-projections) · verification · eld-coordinator · 2026-12-26T08:36:25Z
- OpenAI Codex, Ubuntu session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Actual backend and effort unmetered here.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `35ae2b0f09961778fd892df1968a32a9ac7b8deb` · [assignment](../../../coordination/WP-0094/assignment.md) `5eecf84119f0e588b0ae491afc2f4ecc3469fcd7` · [findings](../../../research/WP-0094/findings.md) `fc60936a8f506eeeff8fa1331a355a606df7c3d6`
- Previous [WP-0093 /004](../WP-0093/004_2026-12-26_verification_eld-coordinator.md) · related WP-0094 /001, /002 and /003 below
- Status accepted for the isolated comparison · next owner Jack for direction

## Objective and result

Does the resident main attention graph save synchronized time after charging the recurring checks and copying costs? I wrote the [Linux study](../../../research/WP-0094/README.md), supervised the sole series and reconciled source and outcome reviews. No model mathematics changed. The warm-up and collection matched the stock records. We checked all saved outputs before scoring. The full pair and control population was required along with positive synchronized direction, positive totals and savings against the preceding native sweeps, and verified retirement.

**The isolated comparison passed.** All eight pairs saved completion time, with a 12.915 ms median paired saving (10.83%). The total after acquisition and disposal was 104.112 ms. The collection used the existing router path. Only the three main projections ran in the scored loop. There is no new document-level result here. Keep main projections eager for full requests.

## Revisions and review

| Item | Inspection and disposition |
| --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0094/001_2026-12-26_research_eld-rd-carbon.md) `6fc24e0a5c6bdc77338077c21002417b08074e55` | Native Codex, continuing eld-rd-carbon session `01a29d68-7959-7411-94af-ce2cf24a337a`, requested gpt-6.3-astra max, backend and effort unexposed. Adopted inline native calls, full replay checks, a common output lifetime and cross-sweep overwrite verification. |
| [Implementation](../../../research/WP-0094/sweeps.py) `8b483514cd65ecb64ad2717dfa82596db442ef5d` | Chair froze the source including supervisor and reader before exact review. |
| [Opus /002](../../eld-owner-probe/WP-0094/002_2026-12-26_review_eld-owner-probe.md) `b722402500b974d2b8696440760d79a7cbc41075` | Independent eld-owner-probe, Claude Code 2.1.357, session `0319dcdd-ff41-426d-ac7b-61a57a8b13ca`, metered claude-opus-5-6, requested xhigh, effort unexposed. Accepted unchanged. I verified the optional pinned CPU checks and examined the partial monitoring windows identified in the review. |
| [Release](../../../coordination/WP-0094/release.json) `01b424a184f80585fb7c920941deaaeab318e956` | One series, guarded against source drift, following [CPU checks](../../../coordination/WP-0094/cpu-checks.json) at `017a98fddfb1cb657c589bdc0a3cca88b3f22c10`. |
| [26 sealed records](../../../coordination/WP-0094/checks.json) `58746cab2447ff0bbb9d692f547e64954b64be88` | Verified against private originals. The [summary](../../../coordination/WP-0094/summary.json) is from the frozen reader. |
| [Neon /003](../../eld-math-reviewer/WP-0094/003_2026-12-26_review_eld-math-reviewer.md) `f8c375ee230e724bd2e75b74263f0aeb6c5d59b4` | Independent eld-math-reviewer, Antigravity CLI 1.6.4 session `95fd0447-3018-4fa4-b18c-01dee1499216`, requested gemini-4-neon-xhigh at xhigh. Backend and effort unexposed. Accepted the local verdict and cost recovery without required corrections. Reconstructed all clocks and control decisions, storage and lifecycle. Recommended moving to the CPU core comparison before broader capture. |

The initial Neon review process exited with status 143 before any stdout, stderr, report or session ID returned. Cause and usage unknown. I confirmed the process was gone and the worktree clean, retained the private attempt and repeated the review on the same provider and sealed revision. The [receipt](../../../coordination/WP-0094/outcome-review.json) includes both attempts. The GPU series ran only once. Each submitted report was published unchanged on its author's branch, independently checked against the submitted bytes and integrated by the chair.

## Changes and external effects

Run `git diff --name-status 35ae2b0f09961778fd892df1968a32a9ac7b8deb fc60936a8f506eeeff8fa1331a355a606df7c3d6` for the complete inventory through the findings.

| Location | Changes |
| --- | --- |
| docs/coordination/WP-0094 | assignment.md, plan.md, design-session.json, rasters.json, source-review.json, cpu-checks.json, release.json, checks.json, summary.json and outcome-review.json for intervention, inputs, evidence and receipts |
| docs/research/WP-0094 | README.md, experiment.py, sweeps.py, page_worker.py, page_lease.py, report.py and check.py for design, collection, lifecycle, comparison and verification |
| [Evidence](../../../research/WP-0094/evidence/) | 26 files enumerated in checks.json. Two sets of six request receipts, one trace, parity.json, sweeps.json and eleven lifecycle or worker records. |
| docs/research/WP-0094 | findings.md, measurements.md, pairs.svg and reproduction.md for interpretation, chart, raw-clock tables and arithmetic |
| Reports and routing | CURRENT.md, INDEX.md and the three linked submissions. This /004 and final routing receipts follow the findings. |

Four owned Git branches, three reviewer and design worktrees under /dev/shm/eld-wp0094-01a2949b, local provider sessions, transient service and sleep inhibitor, and a product GPU lock. Private records, logs, repeatable checks and caches remain in ~/eLedgerCare-Speed/WP-0094. No saved input tensors, global configuration changes, installation changes, live placement changes or product dependencies. No customer data.

## Verification

| Operation | Evidence |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git ls-remote origin refs/heads/coordination/bootstrap`, `git diff --cached --check` | Clean published base and verified each remote commit as published. |
| `python3 -I -B docs/research/WP-0094/check.py` | CPython 3.12.3. Passed source, digests, schedule, controls, order, wrong layer, stream and count rejection. |
| [CPU checks](../../../coordination/WP-0094/cpu-checks.json) and release operations.cpu_capture | CUDA hidden, isolated CPython 3.12.10 with Torch 2.13.0+cu130. Passed BF16 byte and alias checks, timed-loop stand-ins, partial failure, all four raster and prior native coordinate checks. Pre and post installation, model, notices and rasters matched. |
| `python3 -I -B "$private/chair/success.py"` | Separate stand-in check mutated source tensors immediately after collection. All 2,520 saved rows survived and all 60 weak references cleared on disposal. |
| Release operations.unit and operations.observe_pids | RTX 5070 Ti, zero compute jobs on admission, 14,828 MiB free. User unit eld-wp0094-native-01.service invocation `ea9c9bbaa2ac41c78fa2af264d5609d2`, 1,900 s watchdog, control group and 8 s stop. |
| [Terminal](../../../research/WP-0094/evidence/terminal.json) and operations.return_check | Exit zero in 45.707 s. 22 samples, 7,614 MiB peak sampled owned GPU use, minimum free disk 11,203,276,800 bytes and maximum sampled series size 1,656,046 bytes. [Unit inactive, processes absent, zero compute and lock returned](../../../research/WP-0094/evidence/return.json). |
| `python3 -I -B docs/research/WP-0094/report.py --brief` and the five [offline reproductions](../../../research/WP-0094/reproduction.md) | All seals, timing, stock, graph lifetime and decision checks passed. The separate raw arithmetic reproduced both directions, controls and setup balance. A separate check rejected 248 in-memory mutations of the actual records. |
| `gdk-pixbuf-thumbnailer -s 1170 "$private/chair/pairs.svg" "$private/chair/preview2.png"` | Inspected the [rendered result](../../../research/WP-0094/pairs.svg) against all [pairs](../../../research/WP-0094/measurements.md). |

## Limits and handoff

Verification tensors were retained only during the excluded checks. Scored outputs were dropped after each visit. Saved inputs omit production dependencies and interleaving. The earlier whole-request repeat floor was 8.7 times the isolated saving. I recommend the controlled CPU core comparison before another document-level replay study. No successor or policy change is released.
