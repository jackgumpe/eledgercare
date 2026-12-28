# WP-0102 / 007 · Choosing a synchronization experiment

- Category verification, [assignment](../../../coordination/WP-0102/assignment.md), [reserved /007](https://github.com/jackgumpe/eledgercare/blob/679caf55e1c722152939e028c9bdfd5409f8c8e0/INDEX.md#wp-0102--synchronization-choices-for-predictive-decoding)
- Report path `docs/agent-reports/eld-coordinator/WP-0102/007_2026-12-28_verification_eld-coordinator.md`
- Author and publisher `eld-coordinator`, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. The chair binding names OpenAI gpt-6.3-astra max. No separate backend or effort attestation for this turn.
- UTC 2026-12-28T05:25:04Z
- Environment Linux x86-64, Git 2.43, CPython 3.12.3 standard library, document tools already installed
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, checkout `/home/eledgercare/dev/eledgercare`
- Base `d1929b2dded6cd6acc4e303424b4123cfc6bf819`, frozen scientific deliverable `2750bca20bc5854e74b9ded1ee2c46ba5e18f842`, printable supplement `45e6e9b446c351bff4fc4ff43e8c2288facc3f2e`
- Prior chair report [WP-0101 /004](../WP-0101/004_2026-12-28_verification_eld-coordinator.md)
- Related [/001 eld-rd-carbon](../../eld-rd-carbon/WP-0102/001_2026-12-28_research_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../eld-decoder-systems/WP-0102/002_2026-12-28_research_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../eld-decoder-discovery/WP-0102/003_2026-12-28_research_eld-decoder-discovery.md) · [/004 eld-fixture-fable](../../eld-fixture-fable/WP-0102/004_2026-12-28_research_eld-fixture-fable.md) · [/005 eld-owner-probe](../../eld-owner-probe/WP-0102/005_2026-12-28_review_eld-owner-probe.md) · [/006 eld-math-reviewer](../../eld-math-reviewer/WP-0102/006_2026-12-28_review_eld-math-reviewer.md)
- Status accepted for the offline comparison. Next owner Jack.

## Summary and criteria

Jack asked the team to compare synchronization designs and allowed the original approach to remain first. The [comparison](../../../research/WP-0102/README.md) identifies seven mechanisms, their actual dependencies, safety conditions, failure cases, costs and deciding observations. The [brief](../../../research/WP-0102/brief.pdf) summarizes the choice. This is author verification and chair disposition. No runtime change is adopted.

The first experiment should establish whether every read of the original position observes the same value on the selected paths. Only if that premise holds would I test replacing the 25 repeated reads per attempt with one already checked integer. Keep original input checks and per-layer lengths, and measure against both unchanged prediction and serial. Retain the current code when immutability is uncertain or immediate detection of arbitrary writes is required.

## What the investigators changed

- /001 and /002 located different host dependencies. A cached position can silently hide a transient write, while a combined choice read can delay streaming and waste a vocabulary projection on every discard. /003 proposed moving pure lookup and supplied its bound. All three selected the original experiment conditionally. The linked memos and reports preserve their own recommendations and tests.
- Fable supplied /004 as a single memo, session `1b5bbc86-b819-4aa6-ad10-7ce2b607b56e`, Claude Code 2.1.358 metering claude-fable-5-2. High effort requested, applied effort unavailable. [Receipt](../../../coordination/WP-0102/attribution.json) records usage and the reported USD 1.38721 list estimate. The counterexample changes the measurement plan. Charge waits displaced into downstream work, including the final synchronization. Serial read injection remains a fallback because serial and predictive schedules can expose different delays at the same per-read service cost.
- Independent reviewers /005 (Claude Code, metered claude-opus-5-6, requested xhigh) and /006 (Antigravity CLI, requested gemini-4-neon-xhigh, backend not separately metered) accepted the offline comparison. Applied effort was not exposed. [Opus’s receipt](../../../coordination/WP-0102/runtime.json) and [Neon’s receipt](../../../coordination/WP-0102/models.json) identify the sessions. The chair added the requested text clarifications on prior stream completion and signed gaps, qualified Fable’s bound with Neon’s counterexample and preserved the reviewers’ requirements for measurement resolution in any future protocol.

## Verification and inventory

[Full inventory](../../../coordination/WP-0102/inventory.txt) · [Hashes](../../../coordination/WP-0102/SHA256SUMS) · [Commands, revisions and receipts](../../../coordination/WP-0102/verification.md) · [Scientific diff](https://github.com/jackgumpe/eledgercare/compare/d1929b2dded6cd6acc4e303424b4123cfc6bf819...2750bca20bc5854e74b9ded1ee2c46ba5e18f842).

| Paths or effect | Scope |
| --- | --- |
| `docs/research/WP-0102/` | Three native memos, synthesis, isolated calculations, lookup replay and illustrated PDF with source |
| `docs/coordination/WP-0102/` | Assignments, scope, receipts, worked evidence and PDF build. Verification notes, inventory and checksums follow the scientific work. |
| `docs/agent-reports/*/WP-0102/`, `INDEX.md`, `CURRENT.md` | Seven immutable author returns, reservations and dispositions. The final chair receipt follows publication. |
| Local effects | Six sparse worktrees in `~/dev/eledgercare-worktrees/w102-*`, checks and private review artifacts under `~/eLedgerCare-Speed/WP-0102` and a new `~/Downloads/eLedgerCare-WP-0102-Synchronization-Designs.pdf` retained |
| External effects | Existing assigned research providers, primary documentation consulted, normal pushes to seven assigned branches. No changes to accounts, dependencies, other projects, production files, model settings, GPU or datasets. |

The previous recount reproduced the archived summary. Constructed tests caught all 25 temporary changes with value snapshots, while host-only and aliased checks missed them. The original CPU proposal took a median of 1.250 ms and 72.955 ms summed per window in six replays each. The first isolated launch failed at import, then passed on the corrected frozen script. No new model or device execution was needed or performed.

## Limits and handoff

One prior warmed synthetic short and dense case cannot establish the live value of any proposal. Counts, synthetic clocks and integer routing labels cannot demonstrate numerical GPU equivalence. No actual position mutation was observed or ruled out in this study. New runtime designs, timing, large-document trials and deployment remain outside this release. The chair verified remote scientific revisions and /001–006 before this report. Its own publication is recorded separately in the ledger.
