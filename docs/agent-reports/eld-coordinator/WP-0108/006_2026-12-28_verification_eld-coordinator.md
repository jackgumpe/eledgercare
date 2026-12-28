# WP-0108 / 006 · Single expert gate on native Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0108/006_2026-12-28_verification_eld-coordinator.md`
- Category verification · [Reservation /006](https://github.com/jackgumpe/eledgercare/blob/d51c70ee175d655f7e16c2907d323e2e17914294/INDEX.md#wp-0108--one-native-order-triton-gate-projection) · [Assignment](../../../coordination/WP-0108/assignment.md)
- Author and publisher `eld-coordinator` · UTC 2026-12-28T16:45:32Z
- Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. Continuing gpt-6.3-astra max coordinator binding. No separate backend or effective effort attestation for this turn.
- Native Linux, Bash, Git 2.43.0, Python 3.12.10, PyTorch 2.13.0+cu130, RTX 5070 Ti
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, checkout `/home/eledgercare/dev/eledgercare`
- Base `1d5a0b9a58347c2b53f503a7ea9aa21271d30a09`, source `6123c2f05256d2c3843350cd1a54f34e77b2772e`, single release `f7153d6b697c5df8fd75150bf382d56e6292b551`
- Data `2762c8040b73005520bdc342a9ef57e29334963b`, reader `3c832ae41066edcdc9c4b9ddcc685241b89ee2de`, study `938b6ee18a3f0c80665eec5a167c8640c50bbd3f`, deliverable with verification `0fe95f57e75c8097855fc07e4166342e8a753f9c`
- Previous [WP-0107 /006](../WP-0107/006_2026-12-28_verification_eld-coordinator.md) at `54d3e1ea924a3cb18a81adb8bbe5a52bbc18a6a1`
- Related [/001 eld-rd-carbon](../../eld-rd-carbon/WP-0108/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../eld-decoder-systems/WP-0108/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../eld-decoder-discovery/WP-0108/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../eld-owner-probe/WP-0108/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../eld-math-reviewer/WP-0108/005_2026-12-28_review_eld-math-reviewer.md)
- Status accepted for this isolated comparison · Next owner Jack

## Objective and resolution

Jack approved a single 1,280-input gate projection implementing the effective 32-stripe accumulation order inferred in WP-0107, with comparison against both exact hybrid schedules after numerical checks. The [protocol](../../../coordination/WP-0108/plan.md) specifies the arithmetic, eligibility, guards and timing criterion. Only the expert gate computation changed. Nothing from the candidate fed back into generation.

The new gate corrected all 139 targeted gate words and passed every checked stage in 2,086 rounds. All three schedules passed both widths, including joint and split replay, invalid rejection and recovery. The new gate won the changing-input comparisons against packed and direct on both synthetic windows. Elapsed time per routed round fell 11.3–12.6% against packed. Cache controls alone left the gate versus packed ranking unresolved. The measured gate peak was only 3 KiB below packed. Direct retained the lower isolated allocation. These results cannot establish whole-model performance or universal numerical equivalence.

## Inventory and publication

The [inventory](../../../coordination/WP-0108/inventory.txt) records the exact paths from base through closeout. The [manifest](../../../coordination/WP-0108/SHA256SUMS) covers the packet except itself and the two shared ledger files. Only the chair published the ledger. No unrelated resources were used.

| Change | Scope | Purpose |
| --- | --- | --- |
| Added | docs/research/WP-0108 | Three contributions and tests, single-gate harness, supervision, 51 raw receipts and evidence files, reader, findings, printable and interactive editions |
| Added | docs/coordination/WP-0108 | Plan, assignment, reviewed compilation, release, independent review receipts, negative tests, separate count check, reconstruction, edition builders and checksums |
| Added | docs/agent-reports under WP-0108 | Three author reports, two independent reviews and this verification |
| Updated | CURRENT.md and INDEX.md | Routing, reservations, disposition and publication hashes |
| External | Five contributing worktrees, six branches, private WP-0108 scratch and two Downloads copies | Sparse checkouts, transient units for two reviews and one isolated GPU series, immutable evidence and local copies |

## Verification map

- The [verification record](../../../coordination/WP-0108/verification.md) lists source and review revisions, commands, outputs, limitations, provider disclosures and the small reproduction archive. /004 accepted the frozen GPU implementation. /005 independently examined the evidence. After /005 flagged the gap in the offline binary check, I compared all three recorded SHA-256 digests. Both live widths matched the chair’s offline cubin. The chair owns this integration decision and the visual checks.
- The [source tests](../../../coordination/WP-0108/cpu.txt) passed on the exact candidate. The package record, notices, checkpoint files and synthetic raster inputs matched before and after. The [release](../../../coordination/WP-0108/release.json) and [return](../../../research/WP-0108/evidence/return.json) document the sole worker and verified retirement.
- Ran the precheck, reader, separate counts and mutation tests using Python 3.12 with isolated imports and bytecode disabled. [Results](../../../coordination/WP-0108/summary.json) · [Independent calculation](../../../coordination/WP-0108/crosscheck.txt) · [Sixteen in-memory changes](../../../coordination/WP-0108/negative.txt). All changed records were rejected.
- The [two-page PDF](../../../research/WP-0108/brief.pdf) and [explorer](../../../research/WP-0108/explorer.html) were rebuilt and compared with their Downloads copies. No production or full decoder test was run. All historical records remain unchanged.
- [Base through deliverable](https://github.com/jackgumpe/eledgercare/compare/1d5a0b9a58347c2b53f503a7ea9aa21271d30a09...0fe95f57e75c8097855fc07e4166342e8a753f9c). The report, inventory, final manifest and shared-ledger entries follow the deliverable. The chair records the verified report publication in a subsequent ledger commit.

## Handoff

The [findings](../../../research/WP-0108/findings.md) recommend applying the same shape to the up projection in isolation and in combination with the exact gate. Hold down fixed, keep both hybrid controls, and require the same exact intermediate checks. No successor, production or deployment work released.
