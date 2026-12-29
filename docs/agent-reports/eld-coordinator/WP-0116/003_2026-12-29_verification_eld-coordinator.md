# WP-0116 / 003 · A repeated context displaced the winning space

- Report path `docs/agent-reports/eld-coordinator/WP-0116/003_2026-12-29_verification_eld-coordinator.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/75ef96841769b6203ac1d226adfb270acd922132/INDEX.md#wp-0116--the-missing-score-on-page-186) · [Assignment](../../../coordination/WP-0116/assignment.md) · [Panel](../../../coordination/WP-0116/panel.md)
- Verification · author and publisher `eld-coordinator` · OpenAI Codex on Ubuntu · session 01a2949b-a5d9-74d2-83ab-f96f5c2eabec. Coordinator binding records GPT-6.3 Astra max. Actual serving model and effort unavailable from the shell.
- 2026-12-29T21:28:13Z · Linux Bash, Python 3.12.3, Git 2.43.0 · `jackgumpe/eledgercare` · `coordination/bootstrap` at /home/eledgercare/dev/eledgercare
- Base `d07bea8b3cc7032ff5a02331a41d87d6788bea53` · [deliverable](https://github.com/jackgumpe/eledgercare/compare/d07bea8b3cc7032ff5a02331a41d87d6788bea53...08639d48203c3f485c5475e8fb2f69659abfbee5) `08639d48203c3f485c5475e8fb2f69659abfbee5`
- Previous WP-0115/004 at `5042e5426082759c23aebc15dc8ed8e76cc4558f` · [WP-0116/001, /002 and /004 through /006 with full pins](../../../coordination/WP-0116/verification.md#roles-and-review)
- Status accepted for the measurement and discussion only · next owner Jack

## Objective and result

Jack approved a targeted observation of page 186 and a discussion of multiple solutions if recovery remained unsuccessful. Require complete identity with the earlier window, the same single exception at 864 and a passive capture of all scores around both guards at 1995. A mismatch would leave the question open. I wrote the observation and return checks and integrated the independent reviews. This report is chair verification.

The [result](../../../research/WP-0116/findings.md) reproduces the entire window, including the rejection. Space 223 led comma 14 by 27.875 logit units. The native repetition guard eliminated only space before order 702 and the page rule left all scores unchanged. The 34 preceding IDs matched a footer context on page 185. This proves the effect at the greedy decision and leaves the subsequent output under any alternative unknown. Pages 184 and 185 still pass and page 186 still loses 22 order occurrences. The previous 242 of 264 across 12 selected pages has not been rescored as a new trial.

## Inventory and effects

| Scope | Change |
| --- | --- |
| docs/research/WP-0116 | Observer, worker, supervisor, CPU checks, 18 returned records, reader, three author memos, one chair alternative, findings and printable brief. |
| docs/coordination/WP-0116 | Assignments, protocol, dependency manifests, review receipts, controls, release, score and guard audits, fault tests, reproduction, inventory and digest list. |
| docs/agent-reports, INDEX.md and CURRENT.md | Five integrated reports and coordinator report, reservations, closure and separate publication pin. |
| External resources | Five dedicated role worktrees, provider calls, local branch and remote publication, one retired GPU series, private evidence and logs under ~/eLedgerCare-Speed/WP-0116 and verified ~/Downloads/eLedgerCare-WP-0116-Page-186.pdf. No installation, weights change or product effect. |

[All changed paths](../../../coordination/WP-0116/inventory.txt) include report metadata. [Checksums](../../../coordination/WP-0116/SHA256SUMS) cover the immutable files. I published each author branch without force and checked the remote tips and exact report bytes. The research and review worktrees remain sparse. Chair publication confirmation follows in the ledger.

## Review map and checks

| Check | Observation |
| --- | --- |
| [Source and controls](../../../coordination/WP-0116/verification.md#evidence-trail) | Opus reviewed `3ec2769def3eb6271853b835ece54e23591bd0c0` before release. Six tests passed, as did CPU tensor copies, raster equality and preflight. |
| [Bound commands](../../../coordination/WP-0116/release.json) at `b0e40f8d3f6ada471f54f36e48c59c5cb346d0b8` | Native warm control and one supervised measurement. Exclusive ownership and release verified. The worker and supervisor exited, the lock returned and no compute jobs remained. |
| [Capture](../../../research/WP-0116/evidence/) at `15b854c8dbfcdf7c9b37ee83141b457ea54137d8` | Whole output and six earlier vectors identical. All nine 129,280-entry binary32 vectors validated, all 2,889 pairs of guard calls counted. |
| [Offline commands and outcomes](../../../coordination/WP-0116/verification.md#offline-reproduction) | Matching reconstruction, 24 deliberate corruptions rejected, grammar and conditional masks checked, three memo examples passed. A scratch Git archive reproduced the evidence calculations and PDF. |
| [Discussion and independent outcome review](../../../coordination/WP-0116/verification.md#roles-and-review) | Reviewed findings at `ff6dc149d92d41b09eb07670eb2be5d77b31b68e`. The independent reviewer accepted that scope and highlighted a missing check for fragments starting with a digit but ending in illegal punctuation. I confirmed the grammar counterexample on constructed strings. A future test should examine the entire fragment. |

## Decision and limitations

The three contributors favored testing whether the fallback destroys a valid header. The alternative legal newline preserves the guard. Reinstating space preserves the immediate exclusion of the old footer top. The two paths may yield different coordinates and neither is a measured repair. A syntactically legal row can be false. Spatial and adaptive checks remain competing proposals.

The [two-page brief](../../../research/WP-0116/brief.pdf) describes the comparison and a possible next test. New decoding, a general guard, fresh register scoring, optimization and deployment were outside this release. No speed or broader accuracy result. The user retains the decision on a successor.
