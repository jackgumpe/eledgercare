# WP-0105 / 006 · GPU expert scheduling capability on native Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0105/006_2026-12-28_verification_eld-coordinator.md`
- Category verification · [reservation](https://github.com/jackgumpe/eledgercare/blob/6f88915c7f76997014fe562efaa991ce95303530/INDEX.md#wp-0105--gpu-scheduling-capability-test) · [assignment](../../../coordination/WP-0105/assignment.md)
- Author and publisher `eld-coordinator`, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. Existing OpenAI gpt-6.3-astra max chair binding. Actual backend and effort for this turn not separately attested.
- UTC 2026-12-28T07:44:11Z · Linux x86-64, Bash, Git 2.43, Python 3.12, existing WP-0066 PyTorch 2.13.0+cu130, CUDA 13.0 build and RTX 5070 Ti
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, checkout `/home/eledgercare/dev/eledgercare`
- Parent `c6d8ef247b412d50704d35e0c134404a88adccd1`, reviewed source `c9e0a9f56840d1c48da2a7089395061e192d796b`, live release `674b8f1f1b587fd39f4e78b793106db29f665cd3`
- Reviewed study `1967171486f4d82b7c8c3296b6cd5dcee1114a7c`, deliverable with review disposition `cc00623feda05164991ef932e6d115758a4cc515`
- Previous [WP-0104 /007](../WP-0104/007_2026-12-28_verification_eld-coordinator.md)
- Related [/001 eld-rd-carbon](../../eld-rd-carbon/WP-0105/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../eld-decoder-systems/WP-0105/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../eld-decoder-discovery/WP-0105/003_2026-12-28_research_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../eld-owner-probe/WP-0105/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../eld-math-reviewer/WP-0105/005_2026-12-28_review_eld-math-reviewer.md)
- Status accepted as an isolated capability study · Next owner Jack

## Objective and disposition

Jack prioritized an actual GPU capability test before returning to conventional alternatives. The task was to move dynamic expert scheduling off the CPU, check exactness, and separately measure eligible variants. This is chair verification of the integrated experiment. /004 and /005 supplied independent reviews.

**Gather met the bounded capability target.** On the first routed layer it matched all 110,119,936 BF16 words checked on 3,469 physical rows, plus all forced checks. Six natural timed cases showed a 2.53–2.97× native-to-gather ratio for the isolated routed computation. Every natural timed pair was disjoint. None showed a resolved gain over two improved singleton calls. Both designs passed the tagged scheduling checks. Grid changed a final value on 451 real rounds and was withheld from timing. An intermediate mismatch on a singleton shows that the error can occur without pairing. Its precise cause remains open.

## Change inventory and review map

[Full base-to-deliverable diff](https://github.com/jackgumpe/eledgercare/compare/c6d8ef247b412d50704d35e0c134404a88adccd1...cc00623feda05164991ef932e6d115758a4cc515) · [Complete path inventory](../../../coordination/WP-0105/inventory.txt) · [Packet hashes](../../../coordination/WP-0105/SHA256SUMS).

| Change | Location and purpose |
| --- | --- |
| GPU research | [Gather](../../../research/WP-0105/resident.py), [grid](../../../research/WP-0105/slot.py), [fixtures](../../../research/WP-0105/fixtures.py), their tests, [observer and comparison](../../../research/WP-0105/challenge105.py), worker, supervisor, protocol and CPU verification |
| Evidence and analysis | Original [records](../../../research/WP-0105/evidence), two readers, [findings](../../../research/WP-0105/findings.md), editable brief and [PDF](../../../research/WP-0105/brief.pdf) |
| Coordination | [Design and decisions](../../../coordination/WP-0105/plan.md), assignment, input, receipts, CPU checks, release operations, timing summaries, export builder, negative checks and [verification](../../../coordination/WP-0105/verification.md) |
| Publication | Five unchanged author or reviewer reports above. Chair report, inventory, manifest and routing updates in INDEX.md and CURRENT.md follow the deliverable. Final publication SHA recorded separately in INDEX.md. |
| External effects | Five owned sparse worktrees and branches, verified Git publications, bounded CLI reviews, retained private scratch under `~/eLedgerCare-Speed/WP-0105`, one retired GPU service, and the matching PDF under Downloads. |

## Verification

The [verification record](../../../coordination/WP-0105/verification.md) gives exact revisions, review routes, return checks and offline commands. [Release operations](../../../coordination/WP-0105/release.json) contain the executed preflight, CPU commands, service invocation, PID check and final verification. Startup, two A controls and one predictive P for each window, audit and timing all completed on one lease. Rasters, environment and model checks matched before and after execution. The previous interpreter import failure was corrected and separately retested by /002 before review. The returned device was idle and the lock was verified available.

The six fixture tests, five gather tests, three grid tests, CPU integration and saved controls passed at the integrated source. Both offline readers matched their saved results. Ten deliberately damaged in-memory records were rejected. Original records and independent returns compared byte for byte. The two-page PDF rebuilt to identical bytes, rendered legibly and passed text and link inspection.

## Limits and handoff

This covered two synthetic three-page windows on one installation, with copied gate inputs and warm repeated timing. Projection and submission changes are confounded. No whole-window candidate, long-document durability study, training, package installation, production change or deployment occurred. Preserve the custom kernel failure for investigation. Next compare a reversible singleton gather integration at one routed layer against serial generation, including setup and memory. A full set of duplicate banks may exceed the resource cap. No successor or new GPU lease is released.
