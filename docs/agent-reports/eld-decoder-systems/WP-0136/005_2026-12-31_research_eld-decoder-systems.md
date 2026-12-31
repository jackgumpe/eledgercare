# WP-0136 / 005 · Which trained states could win sequential MNIST?

- Report path `docs/agent-reports/eld-decoder-systems/WP-0136/005_2026-12-31_research_eld-decoder-systems.md`
- [Reservation 005](https://github.com/jackgumpe/eledgercare/blob/844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8/INDEX.md#L3084) · [assignment](https://github.com/jackgumpe/eledgercare/blob/844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8/docs/coordination/WP-0136/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family disclosed, actual serving variant and effort unexposed
- Ubuntu CLI · primary sources read as inert text
- Designated publisher `eld-coordinator` for unchanged commits · remote confirmation pending
- Timestamp 2026-12-31T06:51:18Z
- Repository `jackgumpe/eledgercare` · `research/wp-0136-controls` · `/home/eledgercare/dev/eledgercare-worktrees/w136-controls`
- Base revision `844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8`
- Deliverable revision `42c784b556a868c6e959320e0b786b7ec6c84f20`
- Previous and related [WP-0135 /005](https://github.com/jackgumpe/eledgercare/blob/5f746e3a7dcb0de0c45d52676d5f7ceb613351ae/docs/agent-reports/eld-decoder-systems/WP-0135/005_2026-12-31_research_eld-decoder-systems.md)
- Status ready-for-review · next owner `eld-coordinator` for integration and /001 and /002 dispatch

## Summary

The public sequential MNIST script can explain an individual digit accuracy. The five historical checkpoints behind Table 3 remain unidentified. On the default complete CLI schedule the script can select trained states after epochs 1 through 199. The state after epoch 200 is ineligible. This is author analysis by source inspection only.

## Objective and acceptance criteria

Trace the input axes, loss, solver stages, state assumptions, parameter constraints and eligible checkpoints. Separate a reproducible arithmetic consequence from a possible historical effect and identify missing evidence before OCR transfer.

## Change inventory

Added `docs/research/WP-0136/controls.md`, a signed source audit with primary links and line references. Only this report follows in a separate commit. No external writes.

## Decisions and rationale

I accepted the chair's objection. An exactly restored winner on identical data under deterministic inference yields the cached test score. Visibility of that score does not establish test-driven selection. Missing eligibility for a final validation improvement can change the winner. In the one-epoch boundary case no trained state is eligible and stored zeros are placeholders. The handoff also reconciles /004's six chained stages with 28 input rows and /006's distinction between state bounds and accuracy.

## Verification and review map

`pwd`, `git status --short --branch`, `git rev-parse HEAD`, `git remote get-url origin` and `printenv CODEX_THREAD_ID` confirmed clean dispatch identity. I inspected the [paper](https://arxiv.org/pdf/2006.04439v4) through its local text extraction, including Algorithm 2, Section 3, Table 3 and supplements S5–S6, and the [pinned author source](https://github.com/raminmh/liquid_time_constant_networks/tree/4a8a4fa22a91c4067b6944a264819ff30a4aae9d) through supplied copies of README.md, smnist.py and ltc_model.py. Inspection used `nl -ba`, `grep` and `sed`. No script was imported or run.

Source identity checks used `sha256sum` under `/home/eledgercare/eLedgerCare-Speed/WP-0136/sources`. The PDF hash was `45b809e2aadb535ef8f96e277023f06f6028fc471956e8da00d77bc6b0b62b00`. The smnist.py hash was `c2ae6efe2efdf5fe3bc4801f7a84ad3264d3c97b084977d7bd11ea74201b3271` and the ltc_model.py hash was `fe4dba03f4938aa6be42944ca3001d8411dc5ed0e509946598ded7f4035b7ab7`. The chair supplied the source binding. These hashes do not attest historical use.

```sh
git show 42c784b556a868c6e959320e0b786b7ec6c84f20:docs/research/WP-0136/controls.md
wc -w docs/research/WP-0136/controls.md
git diff --check 844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8 42c784b556a868c6e959320e0b786b7ec6c84f20
git diff --name-status 844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8 42c784b556a868c6e959320e0b786b7ec6c84f20
```

Inspected the [signed memo](https://github.com/jackgumpe/eledgercare/blob/42c784b556a868c6e959320e0b786b7ec6c84f20/docs/research/WP-0136/controls.md) at that revision. The check was clean with one addition of 1,117 words. Review the source chronology at smnist.py lines 132–201 and compare S5.

## Risks, disagreements, and unfinished work

Framework defaults are assumptions. No historical invocations, split identities, seeds, checkpoint records or five-run aggregation were verified. No execution, dataset acquisition, model work, GPU use or benchmark replication occurred. Digit classification leaves line transcription and field ownership untested.

## Handoff

Chair to publish unchanged and freeze the audit for independent source and mathematical review. Compare original eligibility lists and selected checkpoint records if obtained. No author push. Publication and both reviews are pending.
