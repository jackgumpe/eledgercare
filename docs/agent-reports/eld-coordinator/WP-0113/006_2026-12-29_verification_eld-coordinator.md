# WP-0113 / 006 · Long synthetic register on native Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0113/006_2026-12-29_verification_eld-coordinator.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3/INDEX.md#wp-0113--sustained-stock-and-eleven-comparison-on-192-synthetic-pages) · [Assignment](../../../coordination/WP-0113/assignment.md) · [Diagnostic amendment](../../../coordination/WP-0113/raw-plan.md)
- Category verification · Author and publisher `eld-coordinator` · Ubuntu local OpenAI Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. The handoff records GPT-6.3 Astra max. No separate backend or effort meter in the shell.
- 2026-12-29T07:59:30Z · Bash, Python 3.12.3, Git 2.43.0 · `jackgumpe/eledgercare` · `coordination/bootstrap` at `/home/eledgercare/dev/eledgercare`
- Base `7540cd0f2dc98e8df8891fa3ff0dedee192e100c` · [deliverable](https://github.com/jackgumpe/eledgercare/compare/7540cd0f2dc98e8df8891fa3ff0dedee192e100c...03f524ad748969317c1fe7aa8ab123ca7217da68) `03f524ad748969317c1fe7aa8ab123ca7217da68`
- Previous WP-0112/007 at `9901f4544bd7f8b2aa2914bb30cb061e1a2cc9b2`. [Related reports, source and publication map](../../../coordination/WP-0113/verification.md#review-and-disposition) for WP-0113 /001–005 and /007.
- Status accepted as a record of a failed primary test and a completed separate diagnostic · next owner Jack

## Summary and scope

Jack requested the longer synthetic register tests before another architecture lane. The four-times-longer [register](../../../research/WP-0113/register.pdf) includes genuine repeats, 444 occurrences and 64 independent three-page contexts. The main question was whether Eleven retains its advantage with unchanged outputs. The [findings](../../../research/WP-0113/findings.md) distinguish the failed primary endpoint from a separately released raw comparison. The chair coordinated and authored the harness and analysis. Independent acceptance came from /004 and /007 for the sources and /005 for the evidence.

## Decisions and evidence

Stock failed strict parsing on page 67 after 22 windows, with malformed coordinates before order 433. The original attempt stands. A separate diagnostic retained the exact raw output for all four passes and deferred strict parsing until afterward. Both engines produced 24,565 identical IDs per pass, including the same incorrect headers. The raw mean fell from 1,226.641 s to 864.139 s, down 29.55%. Both paired savings exceeded the larger repeat spread. We have no paired time for delivery of a complete parsed register.

The strict page reader rejected pages 67, 124 and 184, leaving 189 pages and 378 of 444 orders. Text following field markers alone matched all 444 occurrences. A reconstruction of the actual checkpoint rule showed the space token was blocked at the next box on all three failed pages. The fourth same-page repeat excluded a coordinate instead and passed. Unmasked token preferences and recovery remain unmeasured.

## Change inventory and verification

The [path inventory](../../../coordination/WP-0113/inventory.txt) names every base-to-closeout change. [Packet hashes](../../../coordination/WP-0113/SHA256SUMS) cover immutable research, coordination and author reports except the checksum file itself. The report, path list, checksum list and ledger closeout are subsequent metadata. The final chair publication ID is recorded in INDEX after this commit.

| Scope | Action and verification |
| --- | --- |
| docs/research/WP-0113 | Added fixture, scorers, harnesses, two distinct evidence directories, failure excerpt, readers, report, printable brief and local explorer. |
| docs/coordination/WP-0113 | Added assignment, protocols, frozen references, review and execution receipts, timing and quality reconstruction, publications and tests. |
| docs/agent-reports and shared routing | Integrated original authors’ reports and unchanged reviewer returns, reserved and closed the packet in INDEX.md and CURRENT.md. |
| External | Owned eLedgerCare desks and branches, two private scratch areas, temporary services, serial GPU leases and provider reviews. Three Downloads copies. Four inactive, clean, published WP-0068 desks switched to reversible sparse checkout. |

See [the verification record](../../../coordination/WP-0113/verification.md) for exact SHAs, commands, external paths and resource effects. The two releases each contain the CPU and supervised command blocks. Both CPU suites passed. Each live admission compared 2,208,588,800 BF16 words and recovered from 66 invalid controls. The first worker exited 1 on malformed output. The separate raw series validated all 278 slots. Both releases ended with confirmed retirement. The offline arithmetic check reproduced 76 time decisions. All 16 corruption controls were rejected. The archived readers and rendered results reproduced in isolation.

## Limits and next decision

The raw comparison is specific to one synthetic register and two pairs on the same GPU. The 41.560 s Eleven spread remains unexplained. No parser repair, alternative guard, new scheduling kernel, longer single context, training or product change was evaluated. The smallest proposed follow-up is to inspect the pre-mask token rankings at the four fixed prefixes. Jack retains the decision on that investigation and subsequent architecture priorities. No lease or next packet remains open.
