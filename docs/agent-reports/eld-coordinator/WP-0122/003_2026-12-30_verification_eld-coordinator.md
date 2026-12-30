# WP-0122 / 003 · When does a different separator recover a page?

- **Report path** `docs/agent-reports/eld-coordinator/WP-0122/003_2026-12-30_verification_eld-coordinator.md`
- **Category** verification · [Reservation](../../../../INDEX.md#wp-0122--byte-evidence-and-useful-newlines) · [Assignment](../../../coordination/WP-0122/assignment.md)
- **Author and publisher** eld-coordinator, native Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. The existing routing records OpenAI GPT-6.3 Astra max. No separate meter exposed for this turn.
- **Environment** native Linux x86-64, Bash, system CPython 3.12, WP-0066 isolated environment and pinned model, WP-0099 Typst tools
- **Timestamp** 2026-12-30T02:24:01Z
- **Repository and branch** jackgumpe/eledgercare · `coordination/bootstrap` · `/home/eledgercare/dev/eledgercare`
- **Base** `d55bb7d31355bbaf30fc84ddf908631a04da29fd`
- **Deliverable** `1a10508a7865898c69b79b3d8dc9a3170a37b8d4`
- **Previous** [WP-0121 /003](../WP-0121/003_2026-12-30_verification_eld-coordinator.md)
- **Related** [Exact source, contributors and reviews](../../../coordination/WP-0122/verification.md#exact-evidence)
- **Status** accepted · **Next owner** Jack

## Summary

The historical case and the new cases gave different answers. On the old shifted page the byte check allowed B to continue its search. A newline then caused a restart. Both Fable's retry and immediate horizontal spacing recovered that page when combined with the byte check. On four new layouts the retry lost two pages that both spacing and A kept. No initial watched newline survived. This is chair verification after two independent reviews. See the [findings](../../../research/WP-0122/findings.md) and [three-page brief](../../../research/WP-0122/brief.pdf).

## Objective and acceptance criteria

Jack selected the WP-0121 recommendation. Verify whether excluding a proven impossible byte reaches a useful alternative. Separately look for a retained newline with a passing page on four frozen layouts. Require the same prefix and scores at the decision, strict parsing, ordered text and registration, and a matched loss under the horizontal rule to claim a newline advantage. Account for every attempt, discard, abstention and failure, and return the GPU. Jack separately authorized reversible sparse checkout of five completed reviews after rechecking eligibility.

## Change inventory

The [path list](../../../coordination/WP-0122/inventory.txt) enumerates every change. The [checksums](../../../coordination/WP-0122/SHA256SUMS) cover the packet. [Verification](../../../coordination/WP-0122/verification.md) binds actual commands, receipts, roles and revisions.

| Paths | Work and ownership |
| --- | --- |
| `docs/research/WP-0122/` | /004 contributed byte logic, tests and proof. /005 contributed the new layouts, tests and study design. The chair added the fixture materialization, instrumented runner, lease, unedited evidence, checks, outcomes and brief. |
| `docs/coordination/WP-0122/` | Chair assignment, protocol, manifests, execution and review records, grades, reproduction steps and separate sparse receipt. |
| `docs/agent-reports/*/WP-0122/`, INDEX.md and CURRENT.md | Attributed reports and chair routing. This report, inventory, checksums and the final index receipt follow the deliverable. |

The four new contributor and reviewer worktrees and five separately approved [older conversions](../../../coordination/WP-0122/storage.md) are all eLedgerCare checkouts. The older five remained clean, merged and published at identical revisions. Observed free space increased by about 1.85 GiB. No pruning. Private evidence, captures and review returns remain under `~/eLedgerCare-Speed/WP-0122`. The verified brief was copied to `~/Downloads/eLedgerCare-WP-0122-Byte-Evidence-and-Newlines.pdf`. Owned branches were published without force and verified against origin. No installation, training, change to weights, production code, deployment, global settings or change to other projects.

## Decisions and rationale

ID 227 after a confirmed comma fails the first UTF-8 transition. Skipping it under the narrow proof let the selector reach ID 201. On the prior input, F rebuilt once and obtained the same two-space token and final output as H. On both new far placements F rebuilt and selected two newlines. The next text was “Order” where a number was required. The restart detector did not cover that ordinary text. On both near placements the model already preferred a newline under the guards. All three rules left that choice alone. Those were missed interventions. They supply no evidence that a watched newline can succeed.

## Verification

| Check | Result and evidence |
| --- | --- |
| Frozen [source and CPU review](../../eld-owner-probe/WP-0122/001_2026-12-30_review_eld-owner-probe.md) | Seven byte tests, four layout tests, archived choices, the original two dependency manifests, constructed alarms and installed tokenizer checks passed. The vocabulary audit matched 127,997 ordinary entries. All fifteen rasters and the installation matched on return. |
| [One release](../../../coordination/WP-0122/release.json) | One warm-up, seventeen scored requests, three recorded cancellations, no skips. [Return check](../../../research/WP-0122/evidence/return.json) verified both processes absent, the service inactive, zero compute jobs and the lock returned. |
| [Independent score computation](../../../coordination/WP-0122/cross.txt) | All 33 observed decisions, rank choices and masks reproduced. Both historical A and B matched archived IDs and text. |
| [Reader and order replay](../../../coordination/WP-0122/results.txt) | Prior B and byte-only each scored 4/6. Both combinations and A scored 6/6. New F scored 16/24 and 8/12 pages. H and A each scored 20/24 and 10/12 pages. |
| [First newline](../../../coordination/WP-0122/claims.txt) | Two watched first newlines in four prospective windows, both cancelled. F spent 394 discarded steps and two extra prompt passes there, plus 197 steps and a pass on the historical case. |
| [Storage](../../../coordination/WP-0122/sparse.txt) | Five exact sparse conversions. The 36 absent registrations were left alone. |

The first minimal archive check failed before running the byte suite because its inherited test helper was missing. The [test manifest](../../../coordination/WP-0122/test-inputs.sha256) now includes that exact WP-0121 file. A fresh extraction passed both suites and reproduced the results. The reviewed source and evidence stayed unchanged.

## Review map

The [revision map](../../../coordination/WP-0122/verification.md#exact-evidence) identifies /004, /005 and independent /001 and /002. The source target was `a913990cd97f4d28f4aeb9073eb542ec3ebd1e8c`. The [reviewed outcome](../../eld-math-reviewer/WP-0122/002_2026-12-30_review_eld-math-reviewer.md) was frozen at `b635259c22dd1171a5f303bae095df00c20e5fa1`. The chair verified the reviewer conditions and published both responses verbatim. The [review reconciliation](../../../coordination/WP-0122/verification.md#independent-reviews) explains why only first attempts with actual interventions count.

## Risks, disagreements, and unfinished work

The samples reuse pages. Only one scored request per input and method was run. The four new windows include no isolated byte-only arm. There were just two new first-watch opportunities. No claim about general newline utility, population accuracy, speed, model promotion or production behavior follows. No broader corpus, new alarm, new trigger or further GPU execution was released.

## Handoff

Keep A as the reference. The next discriminating question is whether a watch triggered by a native newline can prevent the two near failures without sacrificing valid output. Separately compare a horizontal retry with F's second survivor on the far case. The research packet and its sole device lease are closed. No successor has started.
