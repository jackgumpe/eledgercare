# WP-0109 / 006 · Gate and up on native Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0109/006_2026-12-28_verification_eld-coordinator.md`
- Category verification · [Reservation /006](https://github.com/jackgumpe/eledgercare/blob/884cbfb762e964ea3fc8421e624cf98a1e590853/INDEX.md#wp-0109--transfer-the-triton-kernel-to-up-and-test-both-projections) · [Assignment](../../../coordination/WP-0109/assignment.md)
- Author and publisher `eld-coordinator` · UTC 2026-12-28T17:42:09Z
- Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. Continuing gpt-6.3-astra max coordinator binding. No separate backend or effective effort attestation for this turn.
- Native Linux, Bash, Git 2.43.0, Python 3.12.10, PyTorch 2.13.0+cu130, RTX 5070 Ti
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, checkout `/home/eledgercare/dev/eledgercare`
- Base `1cbc70f53609c76d4f98c988e8a194c13bdc648a`, source `b2889c85853d48bd6b777ba37437bb34afcd16cc`, single release `3d206fcab46a432a0b35c8ccdde5dc344a7cc2d6`
- Data `6b66fb47a34bebb23534ee45d4982ea1f10323f3`, reader `0473572472fbd362ca4b0b8616d7fc08de58e0c7`, study `419b3e2fcf5d6609bb66ad5fecd4bf99572d855d`, deliverable with verification `54b2d94616f12cf2574a8e36a8e6513aa927b810`
- Previous [WP-0108 /006](../WP-0108/006_2026-12-28_verification_eld-coordinator.md) at `5f77413dcb932c8878492cb78e1685fb31113403`
- Related [/001 eld-rd-carbon](../../eld-rd-carbon/WP-0109/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../eld-decoder-systems/WP-0109/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../eld-decoder-discovery/WP-0109/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../eld-owner-probe/WP-0109/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../eld-math-reviewer/WP-0109/005_2026-12-28_review_eld-math-reviewer.md)
- Status accepted for this isolated comparison · Next owner Jack

## Objective and resolution

Jack authorized the [five-way comparison](../../../coordination/WP-0109/plan.md). The new work applied the unchanged 1,280-input kernel to up alone and after the gate change in the same routed layer. The packed, direct and gate-only paths remained controls. Both changes kept native down, every row, all seven stage checks and the existing launch and resource guards. No candidate output entered generation.

All five schedules matched the seven BF16 stages in 17,495 replays of 2,086 rounds. The 275 selected historical failures matched both alone and in combination. Adding up to the custom gate cut median time per routed round 13.8–20.5% against gate alone and 24.1–28.4% against packed, winning all ten passes per changing population and clearing the stricter range criterion. Up alone and gate alone remain unresolved against each other. Only dense pairs showed a consistently larger saving from up after the gate substitution across the four changing populations. Direct retained its roughly 420 MiB isolated allocation advantage. Two synthetic windows and a single routed layer on a single device cannot establish a whole-decoder gain.

## Inventory and publication

The [inventory](../../../coordination/WP-0109/inventory.txt) records the exact paths from base through closeout. The [manifest](../../../coordination/WP-0109/SHA256SUMS) covers the packet except itself and the two shared ledger files. Only the chair published the ledger. No unrelated resources were used.

| Change | Scope | Purpose |
| --- | --- | --- |
| Added | docs/research/WP-0109 | Three contributions and tests, five-way harness, supervision, 51 raw receipts and evidence files, reader, findings, printable and interactive editions |
| Added | docs/coordination/WP-0109 | Plan, assignment, reviewed compilation, release, independent review receipts, negative tests, separate count check, reconstruction, edition builders and checksums |
| Added | docs/agent-reports under WP-0109 | Three author reports, two independent reviews and this verification |
| Updated | CURRENT.md and INDEX.md | Routing, reservations, disposition and publication hashes |
| External | Five new worktrees and amended sparse selections in five closed WP-0102 worktrees, six new or updated branches, private WP-0109 scratch and two Downloads copies | Published and verified, old selections saved. The review launcher initially failed before a provider call. Both reviews returned. One isolated GPU series completed and retired. |

## Verification map

- The [verification record](../../../coordination/WP-0109/verification.md) lists source and review revisions, commands, outputs, limitations, provider disclosures and the small reproduction archive. /004 accepted the frozen GPU implementation. /005 independently examined the evidence. Its two memory observations prompted a separate assertion that all ten isolated profiles returned to baseline. Peak reservation above baseline was 80 MiB for direct and 500 MiB for the four packed-bank schedules. The chair owns this integration decision and the visual checks.
- The [initial CPU check](../../../coordination/WP-0109/cpu-initial.txt) required the interpreter for the packed control. Setting TRITON_INTERPRET=1 on cpu.py alone allowed the [full suite](../../../coordination/WP-0109/cpu.txt) to pass on the exact candidate. The package record, notices, checkpoint files and synthetic raster inputs matched before and after. The [release](../../../coordination/WP-0109/release.json) and [return](../../../research/WP-0109/evidence/return.json) document the sole worker and verified retirement.
- Ran the precheck, reader, separate counts and mutation tests using Python 3.12 with isolated imports and bytecode disabled. [Results](../../../coordination/WP-0109/summary.json) · [Independent calculation](../../../coordination/WP-0109/crosscheck.txt) · [Altered evidence checks](../../../coordination/WP-0109/negative.txt). All 21 altered records were rejected.
- The [two-page PDF](../../../research/WP-0109/brief.pdf) and [explorer](../../../research/WP-0109/explorer.html) were rebuilt and compared with their Downloads copies. No production or full decoder test was run. All historical records remain unchanged.
- [Base through deliverable](https://github.com/jackgumpe/eledgercare/compare/1cbc70f53609c76d4f98c988e8a194c13bdc648a...54b2d94616f12cf2574a8e36a8e6513aa927b810). The report, inventory, final manifest and shared-ledger entries follow the deliverable. The chair records the verified report publication in a subsequent ledger commit.

## Handoff

The [findings](../../../research/WP-0109/findings.md) recommend testing down at input width 896 with per-slot product vectors. Hold gate plus up as the speed control. Compare down alone and all three substitutions while retaining both hybrids. No successor, production or deployment work released.
