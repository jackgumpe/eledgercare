# WP-0121 / 003 · Does a retry save the lost page?

- **Report path** `docs/agent-reports/eld-coordinator/WP-0121/003_2026-12-30_verification_eld-coordinator.md`
- **Category** verification · [Reservation](../../../../INDEX.md#wp-0121--conditional-rollback) · [Assignment](../../../coordination/WP-0121/assignment.md)
- **Author and publisher** eld-coordinator. Native Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. The existing binding records OpenAI GPT-6.3 Astra max. No independent meter for this turn's exact model or effort.
- **Environment** native Linux x86-64, Bash, system CPython 3.12, isolated WP-0066 environment, unmodified pinned checkpoint, WP-0099 Typst tools
- **Timestamp** 2026-12-30T01:55:10Z
- **Repository and branch** jackgumpe/eledgercare · `coordination/bootstrap` · `/home/eledgercare/dev/eledgercare`
- **Base** `1f076650b07f840dc04aa58f9900c6b306db06e1`
- **Deliverable** `6802bcb6629ced450ec51f26e27a5dcd521bd22c`
- **Previous** [WP-0120 /003](../WP-0120/003_2026-12-30_verification_eld-coordinator.md)
- **Related** [Source revisions and review map](../../../coordination/WP-0121/verification.md#exact-evidence)
- **Status** accepted for this bounded comparison · **Next owner** Jack

## Summary

Fable's proposed one-step recovery saved both wider page failures. On all four tested requests the horizontal alternative made the same final choices. Both left the earlier uncertainty failure unresolved. [Results and reasoning](../../../research/WP-0121/findings.md) detail why an admissible number and a properly placed box are different requirements. [Three-page brief](../../../research/WP-0121/brief.pdf).

## Objective and acceptance criteria

Jack selected Fable first and asked how the alternatives differ. Compare a conditional retry, an immediate horizontal choice and A against the historical B outcomes, with matched inputs and a strict reader. F must retain each prior success and recover the two target pages. Any lost page precludes parity with passing A. Use a source review before the single native series, a separate outcome review and observable resource retirement. Complete the planned repository inventory read-only.

## Change inventory

See the complete [path list](../../../coordination/WP-0121/inventory.txt), [digests](../../../coordination/WP-0121/SHA256SUMS) and [verification](../../../coordination/WP-0121/verification.md). Changes are confined to WP-0121 research, coordination, author reports, INDEX.md and CURRENT.md. The selector and state-machine authors contributed their own sources. No previous scoring code, published evidence, production source, model weights, dependencies, workstation configuration or other checkout was modified.

## Decisions and rationale

The existing generator can stream a provisional token before its successor is scored. Buffering output and rebuilding the prefix preserved the native request boundary. On the observed data both alarms led to ID 262. The replay matched the common prefix and retained vectors, with two extra prefills and 394 discarded forwards. The non-alarm dense case kept all 66 order occurrences. The older shifted input retained four of six because neither approach could reach a certified alternative. Keep A. Conditional recovery and spacing perform different operations even though these final outputs agree.

## Verification

| Check | Result |
| --- | --- |
| Installation, local model and fixtures | Byte comparisons before and after the run matched. Twelve fresh input rasters agreed. |
| CPU selection, transition and monitor checks | Eight selector tests, constructed state controls, archived scores, real tokenizer and simulated second alarm passed. |
| Sole supervised series | One warm-up, twelve scored requests and two recorded cancellations. No skips. Return and worker retirement independently checked. |
| Replay and [separate score audit](../../../coordination/WP-0121/cross.txt) | All 28 observations, masks, common prefixes, abort records and issued decisions checked. |
| Page and order scoring | F and H each passed 11/12 with 82/84 orders. A passed 12/12 with 84/84. Historical B had 9/12 and 78/84. |
| Repository review | [Findings](../../../coordination/WP-0121/git-review.md) record the verified snapshot, integrity checks, storage and proposed review order. No cleanup. |

Actual commands and all pins are in the verification document and the [spent lease](../../../coordination/WP-0121/release.json). Private runtime records, CPU captures and review returns remain under `~/eLedgerCare-Speed/WP-0121`. Four new sparse contributor and reviewer worktrees were used. The chair published the owned branches without force, retained reviewer attribution and copied the checked brief to Downloads. No new installations or external deployment.

## Review map

[Source and runtime](../../eld-owner-probe/WP-0121/001_2026-12-30_review_eld-owner-probe.md) and [mathematics and outcomes](../../eld-math-reviewer/WP-0121/002_2026-12-30_review_eld-math-reviewer.md) were assigned separately. The chair completed the source review conditions and recorded the independent dispositions in [verification](../../../coordination/WP-0121/verification.md#independent-reviews).

## Risks, disagreements, and unfinished work

Only one live call per method and input was scored. Several pages repeat across those inputs. B is archived. An advantage on a good newline exists in a constructed control only. No latency, cache identity, deployment, population accuracy or general superiority claim was tested. No additional byte proof, auxiliary reader, eager branching or wider corpus was run in this packet.

## Handoff

Keep A as the reference. Revisit the first uncertain byte on the earlier shifted layout separately. Review reversible checkout savings with Jack and the owners before action. No successor or additional GPU lease is open.
