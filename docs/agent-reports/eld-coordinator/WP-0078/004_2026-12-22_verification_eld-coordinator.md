# WP-0078 / 004 · Entmax verification on two single-page Linux requests

- **Report** `docs/agent-reports/eld-coordinator/WP-0078/004_2026-12-22_verification_eld-coordinator.md` · verification · [reservation](../../../../INDEX.md#wp-0078--linux-entmax-validation-on-two-single-pages) at `484a7cdc650953ad0416f10e1defa72196b058a6`
- **Author and publisher** eld-coordinator, Ubuntu Codex `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, recorded OpenAI gpt-6.3-astra max · 2026-12-22T17:16:02Z
- **Repository** jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- **Base** `6e6642525e895e5ef75e91a1790673895896dc00` · [prior verification](../WP-0077/004_2026-12-22_verification_eld-coordinator.md)
- **Frozen source and inputs** `9dd0cae07f89bdd0eae7ecaf5c236c7da0f79ca4` · [one release](../../../coordination/WP-0078/release.json) `0dbfb31c081e84633a5eb941875dd41a7e61c6d0`
- **Evidence** `7df5bdcc2e63f254c7c2c716434529666ccae785` · [findings](../../../research/WP-0078/findings.md) `c5cd3ae15e1966470037efff73572bf7653e80a4`
- **Status** accepted for this validation · next owner Jack

## Assignment and review

Jack asked us to finish validating the second-sort change in Entmax. I adapted the research worker to replay variable-width inputs and keep separate results. The coordinator authored the candidate and ran the experiment. The same [Astra design contributor](../../../coordination/WP-0078/design-session.json) as in WP-0077 checked the width schedule, comparison and timing decisions independently of the chair. The [memo](../../eld-rd-carbon/WP-0078/001_2026-12-22_research_eld-rd-carbon.md) at `02b8594f5b00a13b869203ab4abdea77d8981d17` retains the prior decision rules. The contributor is the distinct native session requested at GPT-6.3 Astra max. Its actual backend and effort were not separately metered.

[Opus /002](../../eld-owner-probe/WP-0078/002_2026-12-22_review_eld-owner-probe.md) at `7491b70b0e0be546a3e21a52cb3e877e997595ae` admitted the candidate. [Neon /003](../../eld-math-reviewer/WP-0078/003_2026-12-22_review_eld-math-reviewer.md) at `8eec9d6beb296994c64aa73571e65436023660ea` independently reconstructed and accepted the four timing decisions. The [source review receipt](../../../coordination/WP-0078/source-review.json) and [reconstruction receipt](../../../coordination/WP-0078/outcome-review.json) preserve actual sessions, requested settings and exposed usage. I published all author submissions verbatim on their respective branches, checking file hashes, parents, attributed authors and remote pins.

## Commands and results

1. At `8b54be8834a12c2b4198b39ca9cf0e66ad3d4da4`, `python3 -I -B docs/research/WP-0078/check.py` passed. An initial `cmp` failed at byte 6 of the selected raster manifest before any model invocation. The alphabetically serialized JSON started with the order page. The renderer started with warm-up. Python parsed both 1,402-byte records to equal values and verified them against the three retained WP-0074 inputs. I restored the renderer's field order, froze the new candidate and repeated the checks before independent admission. The image bytes and selected pages did not change.
2. On the reviewed candidate, `python3 -I -B docs/research/WP-0078/check.py` passed on CPython 3.12.3 and 3.12.10, exercising the two decision rules, four conditional schedules, deadlines, negative controls and row transitions. The [recorded shell operations](../../../coordination/WP-0078/release.json) include the device-hidden observer checks and `check.py --torch-cpu`. These passed the 200 routing cases, 15 weighting rows, cutoff fixture, 3,864 paired synthetic visits, deliberately swapped rows, cache reset and forced exception cleanup. Installation, source, notices, checkpoint and image comparisons passed before and after the run. I used `post78b` as the postflight destination.
3. The supervisor checked exclusive ownership under the lock. I verified the active sleep inhibitor, worker PID and service limits. One native Ubuntu, CPython 3.12.10, Torch 2.13.0+cu130 and BF16 series used the existing checkpoint `0480966938291445591f69f08a13b041c073a96a` and one RTX 5070 Ti. The [334.287 s series](../../../research/WP-0078/evidence/terminal.json) had [164 observations](../../../research/WP-0078/evidence/observations.json), including 156 with the sole worker. Peak compute use was 7,428 MiB, Torch reservation 7,144 MiB and minimum observed free disk space 18,496,016,384 bytes. The worker log reported one Triton deprecation warning for `tl.make_block_ptr`. The expected path completed. I verified the service and processes were gone, no compute jobs remained and I could reacquire and return the lock. See the [return receipt](../../../research/WP-0078/evidence/return.json).
4. The constructed GPU fixtures passed, including one internal signed-zero permutation with unchanged downstream bytes. All 37 slots finished, comprising one warm request, two diagnostics and 16 timed requests per page. Both pages also completed two excluded warm weighting sequences and 24 timed sequences each. The diagnostic comparisons matched over 3,864 paired layer visits. All 36 non-warm results reproduced their respective stock reference bytes. There were no retries or unplanned exclusions.
5. `python3 -I -B docs/research/WP-0078/report.py | cmp docs/coordination/WP-0078/summary.json -` passed. I separately reconstructed the four timing decisions using CPython `fractions.Fraction` on the sequence endpoints and full-request phase timestamps. I checked natural widths, attempts, all pair orders, block arithmetic, gates, prior linkage and stock bytes. The checker rejected each of 19 in-memory corruptions covering swapped widths, mismatched cases, prior changes, slot and gate integrity, clock duration, output and resource records. The untouched archive passed again. The findings include executable descriptive checks of timing intervals and block sensitivity.
6. I checked report hashes, authors, publication parents and remote tips using `git show`, `git rev-parse`, `git ls-remote` and `git merge-base --is-ancestor`. The closure records the pin for this report after publication. `git diff --check` covers the packet.

## Disposition

I accept the local savings under the prespecified rule for short prose and the materials order. Both won 12 of 12 pairs. The complete materials order passed in eight of eight pairs with a median paired saving of 126.896 ms (1.257%). Short prose saved a median 56.431 ms (1.177%) but won six pairs, both losses in AB order. Its median block saving of 55.134 ms fell below the 74.062 ms threshold. The whole-request result for short prose is unresolved.

## Change inventory

| Location | Changes |
| --- | --- |
| CURRENT.md, INDEX.md | Reservation and closure |
| docs/coordination/WP-0078/ | assignment.md, plan.md, rasters.json, design-session.json, source-review.json, release.json, checks.json, summary.json and outcome-review.json |
| docs/research/WP-0078/ | README.md, inputs.py, series.py, comparison.py, isolate.py, page_lease.py, page_worker.py, report.py, check.py and findings.md |
| docs/research/WP-0078/evidence/ | 338 new files named and hashed in [the full inventory](../../../coordination/WP-0078/checks.json) |
| docs/agent-reports/ | Only the four WP-0078 reports at the exact INDEX paths. This verification follows the evidence and findings. |
| Private | ~/eLedgerCare-Speed/WP-0078/ contains the assigned scratch, run and provider records. Three dedicated w078-* checkouts remain in /home/eledgercare/dev/eledgercare-worktrees. The one service and inhibitor ended. |

## Limits and handoff

The result applies to these synthetic requests, with fixed page order, in one resident process. It does not establish an accuracy gain, a width-specific effect or a universal time saving. The diagnostic rows were transient. No training, change to previous evidence, installation, checkpoint modification, further execution or product change. The sole lease has ended. Return the candidate and the separate per-page decisions to Jack.
