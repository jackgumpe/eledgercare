# WP-0106 / 007 · Choosing the next custom Triton experiment

- Report path `docs/agent-reports/eld-coordinator/WP-0106/007_2026-12-28_verification_eld-coordinator.md`
- Category verification · [Reservation /007](https://github.com/jackgumpe/eledgercare/blob/413f736c267f4614aaf9597f29f3bf8cd7c94e74/INDEX.md#wp-0106--competing-triton-kernel-designs) · [Assignment](../../../coordination/WP-0106/assignment.md)
- Author and publisher `eld-coordinator`, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. Existing OpenAI gpt-6.3-astra max coordinator binding. Actual backend and effort for this turn were not separately attested.
- UTC 2026-12-28T09:36:47Z · Local Linux shell, Git 2.43.0, CPython 3.12.3, Node 24.18.0 and Chrome 159.0.8154.112
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, checkout `/home/eledgercare/dev/eledgercare`
- Base `42fab53b5948114a5dab4c5e1129ee532471e655` · Independent review candidate `f921551d5ee5f71c00b9856482312e300f4aa25a`
- Presentation and additional controls `1ddaff19d41c2673ffe84bda76e92b4a8273c8c2` · Deliverable `5d2e91dff9536cea91f4fcc238032dc531a3e108`
- Previous [WP-0105 /006](../WP-0105/006_2026-12-28_verification_eld-coordinator.md) at `a72024b3b49eae2c2aae133124898bcc2a6b154f`
- Related [/001 eld-rd-carbon](../../eld-rd-carbon/WP-0106/001_2026-12-28_research_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../eld-decoder-systems/WP-0106/002_2026-12-28_research_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../eld-decoder-discovery/WP-0106/003_2026-12-28_research_eld-decoder-discovery.md) · [/004 eld-fixture-fable](../../eld-fixture-fable/WP-0106/004_2026-12-28_research_eld-fixture-fable.md) · [/005 eld-owner-probe](../../eld-owner-probe/WP-0106/005_2026-12-28_review_eld-owner-probe.md) · [/006 eld-math-reviewer](../../eld-math-reviewer/WP-0106/006_2026-12-28_review_eld-math-reviewer.md) · [/008 eld-fixture-fable](../../eld-fixture-fable/WP-0106/008_2026-12-28_research_eld-fixture-fable.md)
- Status accepted as an offline investigation · Next owner Jack

## Objective and outcome

Jack requested a tree of competing custom Triton kernel designs before moving to the proposed serial integration. The criteria were distinct alternatives, intersections, reproducible numerical examples, testable predictions, a clear first experiment and independent criticism. The [interactive tree](../../../research/WP-0106/map.html) offers thirteen choices and a simulator. The [brief](../../../research/WP-0106/brief.pdf) gives the main comparison and the [study](../../../research/WP-0106/README.md) carries the mathematics and counterexamples.

This is chair verification. /005 and /006 independently accepted the frozen offline analysis. I added and checked their counterexamples after review. The visuals and added CPU exercises have chair verification only. No new device result follows from this work.

## Decisions and evidence

Only 119 of the 2,070 natural rounds matched across all seven stages under the old grid. On 331 of 471 rounds with identical stored products the down path still differed. On the stricter screen requiring four earlier stages to agree, 290 differed at down, and 274 of those errors disappeared at the final stage. Retain every stage comparison. Neither addition order nor a substituted operand is uniquely identified.

The systems author supplied six orders and five witnesses. I added five alternatives and seven cancellation tests. The eleven models yield different signatures under the stated CPU assumptions. The initial twelve probes miss unmodeled variations across tiles and high columns. The reviewers' challenges led to full-column sweeps, separate conversion ties, rotations by output and held-out high columns. The [decision record](../../../coordination/WP-0106/decision.md) gives the checks and decision rules.

Both reviewers selected direct grouped weight copying with native arithmetic as the strongest alternative to fully custom reductions. Its potential 420 MiB reduction in duplicate storage costs 24 fixed copy launches. Verify actual allocation and charge extra copies. Compare slot ownership, tile sharing, retention and joint gate/up separately. Temporal reuse and simultaneous sharing cannot both claim the same avoided transfer.

The one Fable follow-up resolved a disagreement about dependence between coordinate failures. I retained the accurate-sum counterexample and conditional bounds. No unconditional fallback probability, retry ranking, numerical contract or custom timing is accepted. The previous gather result remains a segment comparator.

## Change inventory and external effects

The [path inventory](../../../coordination/WP-0106/inventory.txt) covers the complete packet including closeout metadata. [Hashes](../../../coordination/WP-0106/SHA256SUMS) cover packet files apart from the manifest itself and the shared routing files.

| Change | Location | Purpose |
| --- | --- | --- |
| Added | docs/research/WP-0106 | Three investigator memos, integrated study, CPU model reader, HTML tree, Typst source and PDF |
| Added | docs/coordination/WP-0106 | Assignment, four provider receipts, offline outputs, reviewer challenges, presentation checks, decision record and reproduction notes |
| Added | docs/agent-reports under WP-0106 | Seven immutable submissions by other authors and this chair report |
| Updated | INDEX.md and CURRENT.md | Reservations, ownership, disposition and publication ledger |
| External | Six owned w106 worktrees and branches, coordinator branch, private scratch and Downloads | Published and integrated unchanged author branches, retained sparse desks and local checks, exported PDF and HTML |

Chair report, inventory, manifest, current routing and publication references complete the metadata after the deliverable. [Verification](../../../coordination/WP-0106/verification.md) lists exact revisions, tools, model disclosure, usage, scratch and exported file hashes. All author publications and the deliverable were verified on origin. The ledger records the chair report after its publication.

## Verification and review map

| Actual command or operation | Observation |
| --- | --- |
| `python3 -I -B docs/research/WP-0105/crosscheck.py` and `python3 -I -B docs/research/WP-0105/recount.py` | Matched archived text and JSON byte for byte |
| `python3 -I -B docs/research/WP-0106/check.py` | [Counts, signatures, witnesses and retry limits](../../../coordination/WP-0106/checks.txt) reproduced |
| `python3 -I -B docs/coordination/WP-0106/controls.py` | [Address samples, conversion, tile and high-column counterexamples](../../../coordination/WP-0106/controls.txt) reproduced |
| `node docs/coordination/WP-0106/browser.mjs "$HOME/eLedgerCare-Speed/WP-0106/chair"` | [All branch and simulator checks](../../../coordination/WP-0106/browser.txt) passed |
| `python3 -I -B docs/coordination/WP-0106/brief.py`, pdfinfo, pdftotext, page raster inspection, SHA-256 and cmp | Two-page PDF reproduced exactly. Both local copies matched |
| Git object and receipt comparisons | All four CLI submissions match their preserved bytes. The [base-to-deliverable diff](https://github.com/jackgumpe/eledgercare/compare/42fab53b5948114a5dab4c5e1129ee532471e655...5d2e91dff9536cea91f4fcc238032dc531a3e108) includes all source findings |

## Handoff

Jack receives the comparison. The smallest next device experiment would compare the native singleton and frozen grid at both input widths on the strengthened controls. Keep the direct-copy rival available under any outcome. A separate exact protocol, independent review and sole GPU release would precede execution. Neither timing nor production or serial integration was attempted. The GPU order, device cause, latency and generalization beyond the two saved windows remain open.
