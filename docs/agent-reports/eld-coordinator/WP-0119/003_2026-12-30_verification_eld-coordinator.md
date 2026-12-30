# WP-0119 / 003 · Repeated coordinates on wider layouts

- **Report path** `docs/agent-reports/eld-coordinator/WP-0119/003_2026-12-30_verification_eld-coordinator.md`
- **Category** verification · [Reservation](../../../../INDEX.md#wp-0119--aligned-coordinates-and-byte-boundaries) · [Assignment](../../../coordination/WP-0119/assignment.md)
- **Author and publisher** eld-coordinator, sole local Codex Ubuntu thread `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. Existing binding requests OpenAI GPT-6.3 Astra max. No separate backend or effort meter was used here.
- **Environment** Native Linux x86-64, Bash, CPython 3.12.3, isolated CPython 3.12.10 and Torch 2.13.0+cu130, RTX 5070 Ti, pinned Unlimited OCR 2 revision `0480966938291445591f69f08a13b041c073a96a`
- **Timestamp** 2026-12-30T00:43:45Z
- **Repository and branch** jackgumpe/eledgercare · `coordination/bootstrap` · `/home/eledgercare/dev/eledgercare`
- **Base** `e83d1c703f82bd9e746286d9d3dd8cfb265a4c10`
- **Deliverable** `7bf140ea6cbba265398c913bb67c1aa8029fea86`
- **Previous report** [WP-0118 /003](../WP-0118/003_2026-12-30_verification_eld-coordinator.md)
- **Related** [WP-0119 reports and revision table](../../../coordination/WP-0119/verification.md#exact-evidence) · [One supervised release](../../../coordination/WP-0119/release.json)
- **Status** accepted for this diagnostic comparison only · **Next owner** Jack

## Outcome

Keep A, which restores one space, as the experimental baseline. A retained all six order occurrences and all three pages in each layout. On the aligned page the guard moved the preferred top by one grid step, 1.225 points, and the returned box still passed. Native and B each retained four orders and two pages per layout. B chose a legal newline and then opened another block before completing the first one. The separate byte study does not recover a page.

Propose an offline check on each layout. Test B at the original conflict at 196 first, then separately at 197 on the observed newline path. Can the decoder certify a digit while retaining valid A choices and abstaining on uncertainty? No second inference series or policy change is released. The read-only Git review is planned after WP-0121.

The [scientific report](../../../research/WP-0119/findings.md) gives the observations, counterexamples, limits and smallest next test. The [brief](../../../research/WP-0119/brief.pdf) summarizes the operational decision. The [protocol](../../../coordination/WP-0119/plan.md) defines the denominator before execution. Native controls and conditional trials share two matched inputs. They give no independent population estimate.

## What changed

The [full inventory](../../../coordination/WP-0119/inventory.txt) records every base-to-publication path. The chair integrated independent contributions, wrote the measurement wrapper, CPU and return checks, supervised the lease, retained the raw records, assessed output and wrote the decision. Original source, tests and memos for the offline byte analysis, geometric challenge and adversarial suite remain credited to /004–006. Independent reviews are in /001 and /002. The chair published each unchanged. [Verification](../../../coordination/WP-0119/verification.md) gives the exact commands, manuscript sources, release and review receipts, separate branch publications, checks, adverse findings and resource limits.

| Scope | Action and effect |
| --- | --- |
| `docs/research/WP-0119/` | Added isolated request instrumentation, archived synthetic inputs and outputs, controls, reader and trial analysis |
| `docs/coordination/WP-0119/` | Added assignment, predeclared protocol, CPU checks, manifests, independent review receipts and post-run analysis |
| `docs/agent-reports/*/WP-0119/` | Author-specific evidence, with this report and final digest list committed after the deliverable |
| `INDEX.md`, `CURRENT.md` | Reserved roles and recorded disposition. The chair’s own publication is entered separately after remote verification |
| `~/eLedgerCare-Speed/WP-0119` | Owned scratch, review CLI records and supervised service output retained locally. The GPU lease and worker ended |
| `~/dev/eledgercare-worktrees/` | Five dedicated sparse worktrees for contributors and reviewers. Repository housekeeping is scheduled for review after WP-0121. No cleanup or history rewrite took place |
| `~/Downloads/eLedgerCare-WP-0119-Aligned-Coordinates.pdf` | Readable copy of the checked brief |

## Limits

Two short synthetic windows with matched page pairs and one observation per scheduled condition. No runtime acceleration conclusion, general accuracy claim, fresh 192-page run, customer document, deployment, production integration, training, weights change or third rule. GPU timing includes score capture overhead. Every edge has a tolerance. Small shifts may pass. B’s byte analysis stayed offline. An accepted diagnostic result only establishes the observed history and disposition.
