# WP-0095 / 003 · Verification of the Linux scheduling paper

- Report path `docs/agent-reports/eld-coordinator/WP-0095/003_2026-12-26_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0095--heterogeneous-scheduling-paper) · verification · eld-coordinator · 2026-12-26T16:04:45Z
- OpenAI Codex · Ubuntu session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` · registered gpt-6.3-astra max. Backend and effort not independently metered.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `c96ea02a1a4327ba30772a737e8b30f52e1d8a87` · [assignment](../../../coordination/WP-0095/assignment.md) `e6d6c0074cc9f6553f90b267a2bd0284fafe994a` · [amendment reservation](../../../coordination/WP-0095/assignment.md#amendment-after-independent-inspection) `8720968f141f40481d938cde540471888683e759`
- Initial manuscript `669e05728c1870029efd3af5c961925a336a886b` · amended manuscript `e82651f1f9075aff9f0fe673cfe3a9acff90ed03` · [Typeset release](../../../research/WP-0095/scheduling.pdf) `a2075afd9826069639f408b67a3433ca1309b458` · [disposition and checks](../../../coordination/WP-0095/verification.md) `6ffd8924c3d720a90b393d4fc806ec7eb8321f12`
- Previous [WP-0094 /004](../WP-0094/004_2026-12-26_verification_eld-coordinator.md) · related WP-0095 /001, /002, /004 and /005 below
- Status accepted as a proposal · next owner Jack

## Result and decision

Jack requested the ten designs in a readable PDF before experimenting, with heterogeneous scheduling first. I authored the document and verified its publication. The 18-page paper gives each design a model, worked example, limits and a comparison. The proposed challenge includes dispatch-order and placement reversals, a memory failure, dependency tests and a single-stream counterexample. Performance on unseen workloads remains an open question.

[Verification](../../../coordination/WP-0095/verification.md) records the independent findings, correction, revised claims, exact checks, hashes and metadata diagnostic. The earlier edition treated nonoverlap as sufficient. Opus identified a later issue overtaking an earlier issue. Enforcing device order increases the illustrative two-operation finish from 11 to 14 ms. That correction leaves the single-device-task example unchanged. Both rechecks cover the same amended revision. I applied the page numbering, argument typesetting and explicit repetition of the fixed issue times requested in /004. The publication checks include a comparison with the reviewed pages.

| Independent review | Route and session | Verified publication |
| --- | --- | --- |
| [Opus /001](../../eld-owner-probe/WP-0095/001_2026-12-26_review_eld-owner-probe.md) | 2.1.357 (Claude Code) · `afcd5a1d-ed6d-44ef-a4e5-6edd440e4720` | `f9ee4b79a7e6c0404d55008ae439924d1c101bef` |
| [Neon /002](../../eld-math-reviewer/WP-0095/002_2026-12-26_review_eld-math-reviewer.md) | 1.6.4 · `ec836da0-8940-48ad-8928-15fc0809d10a` | `a6d940523fee653a5fa54828a6c189211c269f5d` |
| [Opus /004](../../eld-owner-probe/WP-0095/004_2026-12-26_review_eld-owner-probe.md) | 2.1.357 (Claude Code) · `29d4006f-7d75-469f-b911-cdc2f76067d3` | `c220fcddaebd44072c3900ed5d9fa73b2960517d` |
| [Neon /005](../../eld-math-reviewer/WP-0095/005_2026-12-26_review_eld-math-reviewer.md) | 1.6.4 · `a8910589-bfae-4d98-8b14-588f1448276d` | `1c694d570dc80f2f58dae9a9d991f956a0d1b1c8` |

The coordinator requested claude-opus-5-6 and gemini-4-neon-xhigh, each at xhigh. The receipts distinguish model usage from requests and unobserved settings. The first Neon process exited 143 before returning a report. The independent retry used the same provider and first revision. I verified the unchanged submitted bytes, author and sole report path of each publication, pushed the two assigned review branches and integrated them with separate merge commits. The chair owns the resolution. No reviewer authored the manuscript.

## Change inventory and reproducibility

| Location | Contents |
| --- | --- |
| `docs/research/WP-0095/` | [Standalone source](../../../research/WP-0095/scheduling.typ), its PDF, [offline checks](../../../research/WP-0095/check.py) and [rebuild guide](../../../research/WP-0095/README.md). |
| `docs/coordination/WP-0095/` | assignment.md, source-review.json, math-review.json, runtime-recheck.json, math-recheck.json and verification.md. |
| `docs/agent-reports/` | Four linked reviews in the owners’ WP-0095 directories and this /003 verification report. |
| `CURRENT.md` and `INDEX.md` | Assignment, amendment reservations and subsequent closeout with the verified publication of this report. |

Run `git diff --name-status c96ea02a1a4327ba30772a737e8b30f52e1d8a87 6ffd8924c3d720a90b393d4fc806ec7eb8321f12` for the inventory through disposition. The coordinator report and closing ledger edits follow that comparison.

Rebuilt and checked the frozen document using the operations in the disposition. Independently reran `python3 -I -B docs/research/WP-00NN/report.py --brief` for 92, 93 and 94 on existing records. Read Linux topology from sysfs and lscpu. Checked the linked public methods and compared the cited repository records with the pinned files. `git ls-remote` verified the owned tips. The previous studies are unchanged.

The publishing tools, local review checkouts and private working records were scoped to `/dev/shm/eld-wp0095-01a2949b` and `~/eLedgerCare-Speed/WP-0095`. I placed byte-identical personal copies of scheduling.pdf and scheduling.typ under `~/Downloads/eLedgerCare-WP-0095/` and verified their isolated rebuild. No application, placement, resource isolation, model, inference, customer data, external submission or deployment changes were made.

## Next step

The smallest further investigation would identify one legal host operation whose movement across a device submission could change final completion. A future assignment would have to bind the actual task graph, independent challenge, protected cases and any execution. This document releases none of those actions.
