# WP-0096 / 004 · Verification of finite scheduling and the Linux CPU handoff

- Report path `docs/agent-reports/eld-coordinator/WP-0096/004_2026-12-26_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0096--linux-joint-scheduling-capability) · verification · eld-coordinator · 2026-12-26T17:56:55Z
- OpenAI Codex, Ubuntu session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Backend and effort not independently metered.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `17441250797bbc544b948190d5d85cc07fc5e2b7` · [assignment](../../../coordination/WP-0096/assignment.md) and [contract](../../../coordination/WP-0096/contract.md) `a0f39d8a60a732bbde12d43f17bf45c07f95d516`
- Frozen source `f31396513a517c24209ebc9e85550ce99e170c80` · [results](../../../research/WP-0096/findings.md) `a71ea00c30eee82886c79adffb52f43fe5eae723`
- Previous [WP-0095 /003](../WP-0095/003_2026-12-26_verification_eld-coordinator.md) · related WP-0096 /001, /002 and /003
- Status accepted for the finite known-cost result and offline host replay · next owner Jack

## What the first test established

Jack approved starting the most difficult scheduling design. I wrote the CPU-only candidate and scorer, carried out the blind prediction, and verified the results. The [design and derivation](../../../research/WP-0096/README.md) and [three-page note](../../../research/WP-0096/note.pdf) identify two separate findings.

The joint policy chose a minimum-finish legal schedule on **15 of 15 feasible cases** and correctly rejected all four remaining cases by their deadlines. Downstream ranking was optimal on 12, slower on one and gave no schedule on six. Fixed name order scored nine, two and eight respectively. Heuristic abstentions supply no proof of infeasibility. The only strict advantage over a completed rank schedule was one constructed half-millisecond tick, 18 versus 19. The 19 graphs use bounded, known inputs and costs. Exhaustive search may fail the time budget on larger or different graphs.

On the real Linux path, the history scan can begin before the next model submission. Only the resulting indices are needed for the later score write. The CPU handoff recovered all 6,121 sets on recorded histories. **Every recorded set was empty.** Eight constructed histories supplied 3,398 more decisions, including 2,879 nonempty sets, with zero differences. The check isolates a legal dependency and verifies the helper protocol for these histories. The study did not execute model inference, overlap live GPU work, verify resulting live tokens or measure OCR speed.

## Independent roles and custody

| Milestone | Revision and disposition |
| --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0096/001_2026-12-26_research_eld-rd-carbon.md) · continuing native OpenAI Codex session `01a29d68-7959-7411-94af-ce2cf24a337a`, requested gpt-6.3-astra max, backend and effort unexposed | Designed and committed the independent four-file [challenge](../../../research/WP-0096/challenge/README.md) `846944162506ef364e83b73ccd56266320ce3ab0` and local report `b2abd3ba9b1c83c6779f851982118e586be23831`. I received only the commitments, session and status. |
| [Commitment](../../../coordination/WP-0096/seal.json) `374efa696d15a97c4596a6353fe6b7b4c0c16cfd` | The independent branch was separate from my checkout. I committed the submitted hashes before committing the staged solver. Blindness was procedural on a shared machine. |
| [Opus /002](../../eld-owner-probe/WP-0096/002_2026-12-26_review_eld-owner-probe.md) `c535521a1eb6c21e7dfb3abe07bda85ac4367dcc` | [Claude Code 2.1.357](../../../coordination/WP-0096/source-review.json), session `46489f65-0b83-48f8-89cb-ef23bf96f77c`, reported claude-opus-5-6, requested xhigh. Approved source and a single CPU prediction. |
| [Release](../../../coordination/WP-0096/release.md) `a2ef71b82882d0c37f66088678606d52b764e794` | Compared the staged cases with the commitment. The driver supplied anonymous graphs to each policy in one batch. Each call solved one graph without access to the reference in its checkout. No label file, oracle or designer report was present. |
| [Prediction lock](../../../coordination/WP-0096/prediction.json) `998e3f3e6102dca4c1676000764014f78540111a` | All first outputs preserved before importing the challenge branch. Exact hashes matched on opening. Published the unchanged designer branch and integrated the reference at `9ac8dc682122eb664ff016a1623e70d01a2626ca`. |
| [Neon /003](../../eld-math-reviewer/WP-0096/003_2026-12-26_review_eld-math-reviewer.md) `9aea2b6d46044b9bbb1dcd8b84554567ff6df3ab` | [Antigravity CLI](../../../coordination/WP-0096/math-review.json), session `39d8d791-53ad-4d2c-84d9-7591b1f61328`. Requested gemini-4-neon-xhigh at xhigh. The reviewer reported Gemini Neon extra high. Effective effort was not independently metered. Accepted the known-cost result after all three commands and a hand reconstruction of each case. |

The first Neon process ended with exit 143 and no response, stderr or available session ID. Usage and cause are unknown. I checked that it was gone and that the checkout was clean, then repeated only the independent review against the original results. The receipt retains both invocations. The scored prediction was never replaced.

## Reconciliation and checks

Opus required that separate family checks accompany the numerical gate. I used the sealed independent solver to force each competing order and placement. At device durations of 5 and 9 ticks the two order costs were (18,16) and (18,19). The reversal survives alternate optimal witnesses. Helper alternatives H and J changed from (12,9) to (12,13). The forced stream, two capacities, dependency, deliberate waiting and contradictory stream tests all matched. A last model call after token budget exhaustion can have no later scan. Any live protocol must cancel or discard an unused reply, preserve the stream and mask order, and check full output identity. Neon identified the limits of procedural custody and an unverified Git sequence in the reviewer checkout. I checked ancestry directly. The initial prediction commit lacks the challenge tree and the challenge commit is not its ancestor. Both are ancestors of the results. Only the 20b7 case beats a completed rank schedule. General scaling and online results remain open.

| Executed operation | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0096/check.py` on frozen source and again on the results revision | Passed public examples, invalid witnesses, all 128 grid comparisons (44 feasible), recorded histories and constructed controls. |
| `python3 -I -B docs/research/WP-0096/judge.py predict ~/eLedgerCare-Speed/WP-0096/chair/scored/cases.json docs/research/WP-0096/evidence/predictions.jsonl` | One run, three processes, zero failures, all below 60 CPU seconds. Preserved bytes at the prediction lock. |
| `python3 -I -B docs/research/WP-0096/judge.py score docs/research/WP-0096/challenge docs/research/WP-0096/evidence/predictions.jsonl` and `python3 -I -B docs/research/WP-0096/history.py` | Produced scores.json and history.json after opening. CPU cost includes startup and cannot benchmark live scheduling. |
| `python3 -I -B docs/research/WP-0096/reproduce.py` and `timeout 120 python3 -I -B docs/research/WP-0096/contrasts.py` | All references recomputed, all three outputs reproduced, independent validators agreed, shorter deadlines excluded and every family passed. The family audit was written after opening. It never feeds the solver. |
| Git ancestry, per-file SHA-256, byte comparison, `git diff --check`, `git ls-remote` | Verified first-return custody, stable policy and judge, unchanged author reports and published branches. |
| Python typst 0.14.9 with bundled fonts, PyMuPDF 1.26.7, `pdffonts`, Ghostscript null-page processing and visual inspection | Three-page PDF rebuilt exactly. Text within bounds, four embedded font subsets and all pages rendered. |

## Changes and effects

Run `git diff --name-status 17441250797bbc544b948190d5d85cc07fc5e2b7 a71ea00c30eee82886c79adffb52f43fe5eae723` for the full inventory through the findings.

- Routing changes to CURRENT.md and INDEX.md. Under docs/coordination/WP-0096 added assignment.md, contract.md, seal.json, source-review.json, release.md and prediction.json.
- Under docs/research/WP-0096 added README.md, policy.py, judge.py, history.py, check.py, reproduce.py, contrasts.py, findings.md, note.typ and note.pdf. The challenge subdirectory contains README.md, oracle.py, cases.json and answers.json. Evidence contains predictions.jsonl, scores.json and history.json.
- The linked /001 and /002 are included through the findings. Later metadata adds /003, math-review.json, this /004 verification, then the closing ledger entries.
- Private work areas under /dev/shm/eld-wp0096-01a2949b and ~/eLedgerCare-Speed/WP-0096. Used existing private publishing tools read-only. Personal PDF and source under ~/Downloads/eLedgerCare-WP-0096. No dependency install, model load, GPU lease, CPU affinity, application, service, deployment or customer-data effect.

## Next question

Does the CPU plan still finish late enough to delay device submission after communication and checking costs? Compare the dense and shorter three-page windows under a separately reviewed protocol. Keep the 48-page join and held-out cases for any subsequent document claim. The finite known-cost decision alone does not release live execution.
