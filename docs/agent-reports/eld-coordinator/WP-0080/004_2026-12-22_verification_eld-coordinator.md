# WP-0080 / 004 · Verification of the single-token expert schedule

- **Report** `docs/agent-reports/eld-coordinator/WP-0080/004_2026-12-22_verification_eld-coordinator.md` · verification · [reservation](../../../../INDEX.md#wp-0080--six-selected-experts-on-native-linux) at `f205382d97b156beabfe5284d4415c32116dafbd`
- **Author and publisher** eld-coordinator · Ubuntu Codex `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` · recorded OpenAI gpt-6.3-astra max · 2026-12-22T20:44:36Z
- **Repository** jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- **Base** `5fb0bd2390f81fe938babf6725a8d6d9b8c9a016` · [previous report](../WP-0079/009_2026-12-22_verification_eld-coordinator.md)
- **Reviewed live source** `f5359e49639df3d4327c49295c61e5a3cc4d78bd` · [release](../../../coordination/WP-0080/release.json) `71024c8eea0314179ed12273cfe6663bdb0d7e01`
- **Offline import correction** `b7af6a5a0efc08a23def7ad275704c99a8521b32` · [evidence](../../../coordination/WP-0080/checks.json) `741b988c539c4441d9249275f7b1e24904ef4901`
- **Deliverable** [findings](../../../research/WP-0080/findings.md) `c5322a12e9255219b158cc74c0aff21a5301c685`
- **Status** accepted for this experiment · next owner Jack

## Decision and roles

Jack asked to continue the [WP-0079 recommendation](../../../research/WP-0079/findings.md) and leave explanations open if the result was inconclusive. The [assignment](../../../coordination/WP-0080/assignment.md) limited the work to one native Linux comparison. I wrote the private research code and supervised the run. This report records chair verification. Independent reports retain their authors and original bytes.

| Contribution | Publication | Session and route |
| --- | --- | --- |
| [Astra design](../../eld-rd-carbon/WP-0080/001_2026-12-22_research_eld-rd-carbon.md) | `f674df53c32731bf6e0bc872ba0c14053e465576` | [Continuing design contributor](../../../coordination/WP-0080/design-session.json), native GPT-6.3 Astra max requested under the historical role ID. No independent metering. |
| [Opus source review](../../eld-owner-probe/WP-0080/002_2026-12-22_review_eld-owner-probe.md) | `d0f0c4853e935794fdc804f13db2db17359b0e41` | [Claude Code](../../../coordination/WP-0080/source-review.json) reported claude-opus-5-5. High effort requested. Admitted this exact source conditional on resource checks. |
| [Neon evidence review](../../eld-math-reviewer/WP-0080/003_2026-12-22_review_eld-math-reviewer.md) | `2b48d54404dd24dad2297c271a85915515b51a41` | [Antigravity](../../../coordination/WP-0080/outcome-review.json), Gemini 4 Neon xhigh requested. Session and usage exposed without independent model verification. Accepted the offline fix and evidence. |

The receipts identify the actual sessions, parents, roles, usage where exposed and publication IDs. I checked report bytes and hashes against the submissions, single-file diffs, author names, parent revisions, ancestry and remote objects on the three assigned branches. Prior WP-0079 participation remains attributed.

## Checks, findings and failures

1. Two early offline checks stopped before any model run. Candidate `903223b75c9dcb0ce52923896426515a289cdf40` lacked a symbol imported by the earlier weighting helper. Revision `dea373b8494707577839e934a9af059a57e16dd6` loaded an earlier report module. The admitted source imports the previous helper and paired rule explicitly and checks the report binding. `python3 -I -B docs/research/WP-0080/check.py` then passed on CPython 3.12.3 and 3.12.10. It covered source, schedules, invalid IDs, gates, deadlines, phase additivity and decision boundaries.
2. I ran the exact device-hidden commands under `operations.cpu_capture` in the release. The pinned installation, lock, checkpoint, notices, worker and raster comparisons matched before and after. The postflight used `set -- post80`. `WP-0067/check.py --torch-cpu` passed the observer and fault fixtures. `WP-0080/check.py --torch-cpu` passed 720 tensor orders, 33 paired expert schedules with deterministic arithmetic, tied selections, native multi-row input, deliberate divergence and cleanup, 200 routes, 15 weighting rows, cutoff checks and 2,664 router visits. No OCR execution in those checks.
3. I checked the lock, device identity and absence of foreign compute, then published the separate exact release. I used `operations.unit` and `operations.observe_pids` and checked `systemctl --user show` and `systemd-inhibit --list`. The admitted RTX 5070 Ti had 14,925 MiB free. The service had a 2,500-second limit, 8-second stop timeout and control-group termination. The [237.656 s series](../../../research/WP-0080/evidence/terminal.json) used Ubuntu, CPython 3.12.10, Torch 2.13.0+cu130, BF16 and the pinned checkpoint `0480966938291445591f69f08a13b041c073a96a`. It completed 21 of 21 slots without a retry. The sleep inhibitor ended. `operations.return_check` found no remaining processes, service or compute job and successfully reacquired and released the lock. The [return](../../../research/WP-0080/evidence/return.json) records 117 observations and a peak observed worker allocation of 7,430 MiB.
4. The standalone offline report initially failed before analysis because importing the prior input helper first put WP-0078's series ahead of WP-0080's. Loading the current series first in a fresh interpreter allowed the original analysis to complete. Only [report.py](../../../research/WP-0080/report.py) changed after release, moving that import and adding a comment. The standalone result then matched the original analysis byte for byte. No changes to the live worker, formulas, inputs or observations. No rerun of OCR.
5. I repeated both offline tests and `python3 -I -B docs/research/WP-0080/report.py | cmp - docs/coordination/WP-0080/summary.json`. They passed. The reconstruction verified 134 files, 20 exact materials-order outputs, 2,442 paired schedules including 14,652 expert calls per arm and 2,664 paired attention visits. The additional Python calculations embedded in the findings use the retained native clocks. They have no role in the fixed acceptance rule.

Two details in the reviews merit clarification. The explicit host-read guard ran in both excluded diagnostics, G for native counts and H for the six IDs. Neither timed arm had it. Both [trace 1](../../../research/WP-0080/evidence/trace-1.json) and [trace 2](../../../research/WP-0080/evidence/trace-2.json) contain the receipts. The helper implicated in the offline import order is WP-0078's `inputs.py`. I reproduced the former search order and printed `sys.modules["inputs"].__file__` and `importlib.util.find_spec("series").origin` in a fresh isolated interpreter. Both resolved to WP-0078. With the corrected order the former still resolves to WP-0078 and `series` resolves to WP-0080. This corrects the WP-0074 attribution in /003 and leaves the evidence and numerical disposition intact.

## Inventory and handoff

| Scope | Changes |
| --- | --- |
| Repository root | `CURRENT.md` and `INDEX.md` for reservation and later closure. |
| `docs/coordination/WP-0080/` | `assignment.md`, `plan.md`, `rasters.json`, `design-session.json`, `source-review.json`, `release.json`, `checks.json`, `summary.json`, `outcome-review.json`. |
| `docs/research/WP-0080/` | `README.md`, `check.py`, `dispatch.py`, `probe.py`, `series.py`, `page_worker.py`, `page_lease.py`, `report.py`, `findings.md` and [all recorded paths](../../../coordination/WP-0080/checks.json) beneath `evidence/`. |
| `docs/agent-reports/` | The three linked reports and this later verification. Report publication follows in INDEX. |
| Private | `~/eLedgerCare-Speed/WP-0080/` retains isolated caches, worker logs, source comparisons and provider records. The three dedicated checkouts w080-astra, w080-claude and w080-gemini persist in `/home/eledgercare/dev/eledgercare-worktrees/`. No persistent service or device ownership. |

Seven of eight requests favored the six-ID schedule with median paired savings of 120.210 ms or 1.204%. All four block means were positive, the median cleared the variation and order threshold, and decode corroborated the direction. Pair 6 lost time during decode. Excluding the last block would miss the recalculated margin, a descriptive check outside the eight-pair decision. Variation, carryover, physical transfer time and mechanism-specific savings remain unresolved.

Retain the change for research on this input and setup. Recommend a separate replication on the three-page synthetic inspection window. No implementation in the application, new dependencies, deployment, training, Windows execution, other data, further GPU use or changes to existing reports or checkpoint files. This packet ends with the evidence and decision for Jack.
