# WP-0100 / 004 · Verifying one guessed OCR token

- Report path `docs/agent-reports/eld-coordinator/WP-0100/004_2026-12-27_verification_eld-coordinator.md`
- Reservation [INDEX /004](https://github.com/jackgumpe/eledgercare/blob/792e28090e9bd8304260b1b68a33eab81b87cc07/INDEX.md#wp-0100--two-position-decoder-recovery), [assignment](../../../coordination/WP-0100/assignment.md) and [amendment](../../../coordination/WP-0100/startup.md)
- Category verification
- Author and publisher `eld-coordinator`, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` per the coordinator binding. The earlier acceptance names OpenAI gpt-6.3-astra max. No new provider metering of this turn.
- Platform Linux x86-64, CPython 3.12.3 for control checks, isolated 3.12.10 with Torch 2.13.0+cu130 and one RTX 5070 Ti for inference
- UTC 2026-12-27T18:43:31Z
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, worktree `/home/eledgercare/dev/eledgercare`
- Base `f7704944f6ad0b74e15f5e7e3be5c5899d58278b`
- Scientific deliverable `935fc9720006195bfca5187288dc1856ed82798a` and [printable summary](../../../research/WP-0100/brief.pdf) `871f43e4b9af0ffdbb93444e38fc55128dc3644e`
- Previous chair report [WP-0099 /007](../WP-0099/007_2026-12-27_verification_eld-coordinator.md)
- Related reports [WP-0100 /001](../../eld-decoder-systems/WP-0100/001_2026-12-27_implementation_eld-decoder-systems.md) · [/002](../../eld-owner-probe/WP-0100/002_2026-12-27_review_eld-owner-probe.md) · [/005](../../eld-owner-probe/WP-0100/005_2026-12-27_review_eld-owner-probe.md) · [/003](../../eld-math-reviewer/WP-0100/003_2026-12-27_review_eld-math-reviewer.md)
- Status accepted for the finite diagnostic only
- Next owner Jack

## Summary

The wrong PAGE draft changed the tentative state in all twelve layers. Keeping the verified prefix isolated let the model reject the marker, consume 201 and resume on the original page. The next real PAGE caused exactly one transition. All seven supplied cases agreed with the repeated serial control after the original startup procedure. This is chair verification of my implementation with separate reviews. The first unwarmed run remains inconclusive.

## Objective and acceptance criteria

Test the cached two-position operation under the [WP-0097 correction](../../../research/WP-0097/amendment.md) using synthetic w09 only. Require the [same saved output](../../../research/WP-0092/evidence/output-25.json), independently rebuilt serial requests, retained byte digests over the planned checkpoints, all score and guard records, exact callbacks, expected physical position order, all seven outcomes and verified resource return. Supplied draft IDs isolate verification from prediction quality. The math and limits are in the [plan](../../../coordination/WP-0100/plan.md) and [result](../../../research/WP-0100/primed/findings.md).

## Findings and decisions

1. [First control](../../../research/WP-0100/findings.md) at `4f000547cc875efab5bc055900a96cb13b70d4e1`. I made w09 the first call after loading. Six coordinate choices differed from the saved reference. The first unequal ID was at zero-based 59. No treatment or second control ran. The service returned normally with an inconclusive scientific result. Replacing this reference with the new stream would have removed the test.
2. [Separate amendment](../../../coordination/WP-0100/startup.md) at `8744a7c7c725ffe55ce947a83746fba2f3dd201c`. I restored the historical stock call, cutoff and selector checks under a new release with the previous worker retired. No change to the paired step, seven cases or comparator. The observed score digests already differed between the first controls at the prompt decision. Different process instances, prior setup, and the apparent reboot since WP-0098 preclude a causal attribution to warm-up alone.
3. [After startup](../../../research/WP-0100/primed/findings.md). Two serial controls and seven treatments agreed on the recorded continuation. Five hits, a rejected marker and one first-row stop were scripted. The extra discarded rows cost 24 layer visits in total. There were 1,899 choices, 1,080 sampled layer states and 22,704 attention visits after prefill. We neither learned a hit rate nor measured a speed advantage. All independent controls remain in the denominator of their respective studies.

## Verification and review map

| Revision | Operation and actual outcome |
| --- | --- |
| `aa10f728507914e7f50cd6e83937d7f1093fbc0b` | /001 scripted CPU challenge. All seven cases, repeat and budget cases passed. A leaked coordinate survived token equality and failed state equality. Author publication `2fef05184790c0bcbc9af539d246ad5de500dde6`. |
| `3226a3e71bc4fbd667cef591a59baef816e858a5` | CPU tests and exact source review [receipt /002](../../../coordination/WP-0100/source-review.json) passed. |
| `558ae9da7750f0b6ce176a6e69ffafabf9046199` | First [launch commands](../../../coordination/WP-0100/release.json) ran. Stopped after 1 of 9 slots. [Returned](../../../research/WP-0100/evidence/return.json) before amendment. |
| `0db80460c388d076b501c221158731b675b07340` | CPU regression, full reference and unchanged transaction diff passed. [Receipt /005](../../../coordination/WP-0100/primed/source-review.json) accepted this startup revision. |
| `379ca2042348e5800441ba4ed8b478e96fdaa4d5` | Separate [launch commands](../../../coordination/WP-0100/primed/release.json). One warm-up and both device fixtures passed. All nine slots passed. [Returned](../../../research/WP-0100/primed/evidence/return.json). |
| `935fc9720006195bfca5187288dc1856ed82798a` | Both offline reconstructions passed. The first retained all six discrepancies. The second reproduced the common retained digest. Independent /003 `0f6d6a03a096175ffd475f9bbbb23cd00b134d81` accepted the scope, accounting, startup limitations, recovery and stops. |
| `871f43e4b9af0ffdbb93444e38fc55128dc3644e` | Rebuilt both PDF pages, inspected renders and links and compared the copy. Verified 13 plus 40 private receipts against their published bytes. |

The [verification notes](../../../coordination/WP-0100/verification.md) give the precise commands and the sampled startup timeout check. All twelve single-layer stale digest mutations were detected offline. Opus 5.6 was metered for both reviews. The requested xhigh effort was not separately metered. First Neon CLI invocation exited 143 with neither report nor output. [Interruption](../../../coordination/WP-0100/math-interrupted.json) preserved. The same requested Gemini 4 Neon xhigh route returned [the reconstruction](../../../coordination/WP-0100/math-review.json) on the frozen evidence revision in Antigravity CLI session `a402d86b-8ed8-409f-b7ac-b9d1e0e37466`. The CLI recorded success and usage, with no separate model or effort metering. Publication and verification notes at `866cbed49342c3ce8f45168332bf18a224d3c8ba`.

## Change inventory and effects

The [inventory](../../../coordination/WP-0100/inventory.txt) enumerates base-to-closeout paths, including this report and later routing metadata. Changes are confined to the shared routing, WP-0100 research, evidence, reports and coordination. The chair published the assigned authors' reports unchanged, pushed the owned branches without force and verified the remote tips. Branch tips and report receipts are in [INDEX](../../../../INDEX.md#wp-0100--two-position-decoder-recovery). This report's publication receipt follows it in the ledger.

External effects include three isolated eLedgerCare worktrees, reviewer calls, two transient supervised services, the project lock, scratch, logs and caches under `~/eLedgerCare-Speed/WP-0100` and a verified copy at `~/Downloads/eLedgerCare-WP-0100-Decoder-Recovery.pdf`. Both services ended, the supervisor and worker processes were absent, the lock was reacquired and released, and no compute jobs remained at either return. No changes to existing model files, environment, production, other projects or provider settings.

## Risks and handoff

One operation per request on one synthetic three-page window cannot validate a live drafter, long runs of speculative decisions, all possible states or reduced latency. The terminal test is a forced guess on a stopping step. It is extra work. The warmed reference remains the comparator. Keep the failed control visible in future handoffs.

I recommend testing predictions from the actual prefix throughout a window, including wrong guesses, abstentions, rollover, a dense case and repeated decisions. Preserve exact state checks and account for setup and all discarded work before timing. The two diagnostic releases are spent. No production integration, training, new speed campaign or subsequent execution follows from this report.
