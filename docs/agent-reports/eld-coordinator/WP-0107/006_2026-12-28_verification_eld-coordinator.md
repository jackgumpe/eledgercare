# WP-0107 / 006 · Numerical diagnosis and hybrid GPU scheduling

- Report path `docs/agent-reports/eld-coordinator/WP-0107/006_2026-12-28_verification_eld-coordinator.md`
- Category verification · [Reservation /006](https://github.com/jackgumpe/eledgercare/blob/9f267ff1a7008d49f8c89f40394423a0d47ba5ae/INDEX.md#wp-0107--triton-diagnostics-and-direct-weight-transfers) · [Assignment](../../../coordination/WP-0107/assignment.md)
- Author and publisher `eld-coordinator`, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. Existing OpenAI gpt-6.3-astra max chair binding. Backend and effective effort for this turn were not separately attested.
- UTC 2026-12-28T10:30:38Z · Native Linux, Bash, Git 2.43.0, CPython 3.12, PyTorch 2.13.0+cu130 on RTX 5070 Ti
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, worktree `/home/eledgercare/dev/eledgercare`
- Base `c04e5797ffba76e8633a3ebe2a02d1bcef973315`, reviewed implementation `4730d3fa9312444ff6875ccd1952cee53861c484`, live release `462b3f1a176d57caf2960f4a9b130ff90700dc40`
- Evidence `e98bf13f991570c77a1d349abd8ba14e767e8a06`, study `214f4b613b405db976d5465715a705ad9a50464f`, deliverable with verification `dfe22bc043249e920554e94b6c110556c68c4e11`
- Previous [WP-0106 /007](../WP-0106/007_2026-12-28_verification_eld-coordinator.md) at `617c1901484b2c7e398723e308aeeebe012e8b41`
- Related [/001 eld-rd-carbon](../../eld-rd-carbon/WP-0107/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../eld-decoder-systems/WP-0107/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../eld-decoder-discovery/WP-0107/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../eld-owner-probe/WP-0107/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../eld-math-reviewer/WP-0107/005_2026-12-28_review_eld-math-reviewer.md) · [/007 eld-math-reviewer](../../eld-math-reviewer/WP-0107/007_2026-12-28_review_eld-math-reviewer.md)
- Status accepted for the isolated study · Next owner Jack

## Objective and disposition

Jack selected the two proposed branches together. Investigate the numerical discrepancy and compare direct transfers against packed transfers and gather while preserving native arithmetic. Require exact intermediate and final words, original inputs, an independent source disposition, controlled clocks, allocator accounting and verified resource return. This is chair verification. The source reviewer and outcome reviewer independently examined the frozen revisions in the [disposition](../../../coordination/WP-0107/verification.md).

The frozen grid still fails. The chair's triplet diagnostic recovered two distinct effective sum orders. These predicted both measured words at each of the 384 targeted natural coordinates and 32 forced coordinates. With the native product fixed, changing down mattered on 1,516 of 2,070 natural rounds. With native down fixed, product changes mattered on 1,009. Both affected 753. No assertion about compiler instructions or general equivalence follows.

Both hybrid paths matched all seven stages on 2,086 rounds including 16 forced cases. Both beat gather in the four changing-input comparisons. Packed gave the shortest warmed times. Direct reduced the isolated peak Torch allocation by about 420 MiB versus gather. Pairing also beat two separate calls for both hybrids on both windows. Repeated cases alone did not separate the two hybrids. Whole-request performance remains unmeasured.

## Inventory and publication

The [exact path inventory](../../../coordination/WP-0107/inventory.txt) includes all files from the base through reporting and ledger publication. The [manifest](../../../coordination/WP-0107/SHA256SUMS) covers the packet except the manifest itself and shared ledger files.

| Change | Scope | Effect |
| --- | --- | --- |
| Added | docs/research/WP-0107 | Three independent implementations with tests, chair harness, supervisor, triplet observer, 51 evidence files, readers, findings, offline explorer and print edition |
| Added | docs/coordination/WP-0107 | Assignment, plan, raster pins, independent receipts, release, verification, control outputs, builders, negative tests, browser tests, inventory and manifest |
| Added | docs/agent-reports under WP-0107 | Three implementation reports, two independent reviews, one independent recheck and this verification |
| Updated | CURRENT.md and INDEX.md | Reservations, routing, closure and publication receipts |
| External | Five owned sparse desks, Git branches, private WP-0107 resources and two Downloads copies | Published unchanged authorship, preserved tests and records, ran one supervised GPU series and used two further transient services for offline review |

The coordinator report, inventory, manifest, current routing and final references follow the deliverable. The coordinator confirmed unchanged author objects, branch tips and the deliverable on origin. The ledger records this report after its publication.

## Verification and review map

| Executed check or operation | Outcome and location |
| --- | --- |
| Frozen CPU suite, compiler and interpreter on the reviewed source | [CPU checks](../../../coordination/WP-0107/cpu.txt) and [hashes](../../../coordination/WP-0107/cpu.sha256) |
| Package inventory, notices, checkpoint and raster checks before and after, one service, PID supervision, lock and retirement | [Exact operations](../../../coordination/WP-0107/release.json) and [return receipt](../../../research/WP-0107/evidence/return.json) matched |
| `python3 -I -B docs/research/WP-0107/recount107.py` | Reproduced [measurements](../../../coordination/WP-0107/summary.json) |
| `python3 -I -B docs/research/WP-0107/structure107.py` | Reproduced [internal group matches](../../../coordination/WP-0107/structure.json) and every panel word |
| `python3 -I -B docs/coordination/WP-0107/negative.py` | All [twelve mutations](../../../coordination/WP-0107/negative.txt) rejected |
| Browser and PDF rebuilds, layout inspection, text extraction, checksums and byte comparisons | [Explorer](../../../research/WP-0107/explorer.html) and [two-page report](../../../research/WP-0107/brief.pdf) match the exports |

The [base-to-deliverable comparison](https://github.com/jackgumpe/eledgercare/compare/c04e5797ffba76e8633a3ebe2a02d1bcef973315...dfe22bc043249e920554e94b6c110556c68c4e11), [findings](../../../research/WP-0107/findings.md) and [protocol](../../../coordination/WP-0107/plan.md) contain the source, calculations and caveats. The visual checks are coordinator checks after the study freeze. The first independent outcome review verified the tree results and stopped on a missing earlier Python file in the sparse checkout. The chair restored that directory, verified the original checks and reserved /007. Both dispositions remain recorded. The [23 earlier files](../../../coordination/WP-0107/offline-inputs.sha256) and this packet sufficed for all five offline checks in a clean export.

## Handoff

Jack receives a choice of exact controls for a future single-projection test. The measured native order motivates 32-stripe accumulation plus half-to-half merges. Start with the gate projection and the observed failing coordinate before any wider evaluation. Keep packed for speed and direct for the lower-memory comparison. A replacement kernel, whole-window test, serial integration and production changes remain outside this packet.
