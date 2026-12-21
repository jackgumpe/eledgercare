# WP-0067 / 003 | Six identical native Linux stock reads

- Report path `docs/agent-reports/eld-coordinator/WP-0067/003_2026-12-21_verification_eld-coordinator.md`
- Reserved in INDEX.md at `e71b7d5f769b7da9917ebc26f6f48ed40cf6a572`
- Category verification
- Author / agent ID and publisher eld-coordinator, OpenAI gpt-6.3-astra max, Ubuntu Codex CLI session 01a2949b-a5d9-74d2-83ab-f96f5c2eabec
- Timestamp 2026-12-21T21:49:35Z
- jackgumpe/eledgercare on coordination/bootstrap
- Base revision `747da670226ffe599dede61e985a02cd2d043db1`
- Deliverable revision `cc3c1bed4fd7b0869b0cfd509edfd1f2ac34df15`
- Previous chair report WP-0066 /003. Related WP-0067 /001, /004 and /002
- Status accepted for this monitored control only. Next owner Jack

## Summary

The six scored reads of the dense synthetic page all returned the same ordered IDs, UTF-8 output, source-linked interpretation and path witnesses. The **median was 17.708815149 s** and the range was 17.473337642–18.012022274 s. The relative span was 3.0419%, below the prespecified 5% screen. This is a repeatability result for one resident native Linux process on one page. It does not measure correctness, a population latency distribution or a performance gain.

There were two loads across both packets. [WP-0066](../WP-0066/003_2026-12-21_verification_eld-coordinator.md) stopped in the observer on the first excluded warm-up. None of those six slots started. The fresh WP-0067 warm-up passed and all six assigned reads completed. Across the two releases, one of two warm-ups succeeded and all six scored attempts succeeded. The paired observer and fresh lease are the only basis for the reference.

## Objective and acceptance criteria

Jack authorized an isolated native Linux stock baseline. Preserve the production worker, local model, PDF inputs, call parameters and historical evidence. Correct the observer failure, test its cause independently, qualify a separate finite control under sole observed ownership and return the lease. Apply the [frozen protocol](../../../research/WP-0065/README.md), [Linux operational controls](../../../coordination/WP-0066/plan.md) and [paired observation proof](../../../research/WP-0067/README.md). Do not select by speed.

## Readings

The elapsed interval starts at the synchronized read boundary. It includes hashing, rendering, the unmodified model call, observation, parsing and durable linked output through final synchronization. The initial 16.408 s to ready (including 8.562 s worker-reported load) and the warm-up are separate. Each dense reading includes a fresh source read and generation cache.

| Slot | Elapsed ns | Returned IDs | Stop | Triton prefill layers | Dense fallbacks | Output |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| 0 · excluded A.pdf | 5,648,150,530 | 57 | stop | 12 | 0 | warm-up |
| 1 | 17,532,041,919 | 363 | stop | 12 | 0 | reference |
| 2 | 17,811,787,855 | 363 | stop | 12 | 0 | identical |
| 3 | 17,473,337,642 | 363 | stop | 12 | 0 | identical |
| 4 | 17,627,030,684 | 363 | stop | 12 | 0 | identical |
| 5 | 18,012,022,274 | 363 | stop | 12 | 0 | identical |
| 6 | 17,790,599,614 | 363 | stop | 12 | 0 | identical |

The two middle ranked times belong to slots 4 and 6. Half their sum gives the median. The span is (18,012,022,274 − 17,473,337,642) / 17,708,815,149. The [reference record](../../../research/WP-0067/evidence/output-1.json) SHA-256 is `c2a38943d9b0086eca17cc0d55464a7fe785301d22ddf17d8da3306999b1d178`. Raw UTF-8 spans 1,180 bytes with digest `cd80b3927c29983321bdc2dacb7f1a5fc892ff32faa88324ebed3999b19e5a96`. The projection has six spans and one table. Agreement is compatible with repeated errors.

Each dense reading had 279 prompt tokens, 364 forwards and 364 calls to each enabled guard. The initial page count and cumulative marker count were both one. All nine prompt blocks had minimum and maximum image page zero. All 12 layers used head_cls during inference. Each reading checked 4,356 layer positions against the two key lengths, used two-axis coordinates and showed zero bailouts. The observer captured all 12 successful Triton prefill calls separately from per-token DASH attention. These witnesses do not imply equality of intermediate logits or state across devices.

## Decisions, verification and review map

- The first correction draft `0f8f1b5dbeb4b3fcbf42c757933b0dba6d93de9f` failed offline by importing the historical observer. Unique module names and a worker entry check fixed that before release. [Recheck](../../../coordination/WP-0067/recheck.json) includes both standalone output lines and the CPU result. I ran `python3 -I -B docs/research/WP-0067/check.py` and repeated it with the private 3.12.10 interpreter, `--torch-cpu` and CUDA_VISIBLE_DEVICES empty. The old implementation failed under all three wrappers. The corrected implementation accepted the direct path and all three wrapped paths, rejected all 21 faults and left CUDA uninitialized.
- [Opus /001](../../eld-owner-probe/WP-0067/001_2026-12-21_review_eld-owner-probe.md), published at `015e795e8401bfa78a3a99c6b957101ed9931d09`, accepted the source conditionally. An appended shell command caused the independent check to be denied. A dispatch guard also rejected an incomplete ledger path before follow-up. The literal path was restored at `e23faaf8f0ef3d7e26e030a8e81e2b7674160bde`. Fresh [Opus /004](../../eld-owner-probe/WP-0067/004_2026-12-21_review_eld-owner-probe.md), published at `a466ea5a6649b93652e8b0965a0af6c4b55452ee`, ran the exact offline command and confirmed the original source had no intervening change.
- The installed files, interpreter, renderer, model, AST checks and CPU rasters matched the [admission record](../../../coordination/WP-0066/admission.md) before and after execution. The private CPython environment is reused. Its immutability is checked by observation. I verified both hashed-file summaries and both preflight JSON records by cmp.
- [Release](../../../coordination/WP-0067/release.json) at `1c9589c226bf98b15fa81a81a95f0bca6f30f996` observed 14,685 MiB free, five graphics contexts and zero compute jobs. The M1 user service eld-wp0067-native-01.service used RuntimeMaxSec=4200, KillMode=control-group, a temporary sleep inhibitor and `/usr/bin/python3 -I -B docs/research/WP-0067/control_lease.py`. The UUID digest, release digest, opening, timestamps and final observations agree. [Return](../../../research/WP-0067/evidence/return.json) records 66 samples and a sampled peak of 7,418 MiB. Torch's peak reservation was 7,480,541,184 bytes. The service ended with no remaining owned process, the file lock was reacquired and released, and the GPU compute list was empty on return and recheck.
- Evidence froze at `26e03cd2f0df7f694ea1238c04199653119c491f`. I checked all 41 service JSON files against both private bytes and their published blobs. I ran `python3 -I -B docs/research/WP-0066/audit.py docs/research/WP-0067/evidence` on host 3.12.3 and with the private 3.12.10. Both agreed exactly with the [retained summary](../../../coordination/WP-0067/summary.json). A separate direct comparison checked all six complete output byte strings, guard counts and phase endpoints. [Neon /002](../../eld-math-reviewer/WP-0067/002_2026-12-21_review_eld-math-reviewer.md) at `0fc26c5fffc0b5312aca85076550cd67f1950a9c` independently reviewed the released evidence. The independent reader recomputed the time statistics and five file digests, including the release hash missing from the shared audit. The private host, service and post-exit checks remain chair evidence. The last live sample still saw the exiting worker. The later terminal check and chair recheck each saw zero compute jobs.

## Change inventory and remaining limits

Relative to the base, CURRENT.md and INDEX.md set routing and reservations. docs/coordination/WP-0067/{assignment.md,plan.md} bound the correction. docs/research/WP-0067/{README.md,check.py,control_lease.py,paired_observer.py,stock.py} contain the complete research change. The release, recheck, source-review, regression-review, outcome-review and summary JSON files under docs/coordination/WP-0067 and the three linked independent reports are later metadata. Under docs/research/WP-0067/evidence, each of slots 0…6 has start, raw, output, time and valid JSON. The other seven files are opening, platform, loaded, verified, observations, terminal and return JSON. The 35 numbered records plus those seven give 42 evidence files in Git, including the chair return receipt. This report and the ledger close follow the evidence. Reviewer worktrees and private scratch and logs under ~/eLedgerCare-Speed/WP-0067 remain available. Only the assigned branches were published.

Polling can miss transient activity and file checks assume a cooperative local owner. The archived WP-0066 failure traceback preserves an indented blank line at failure.txt line 66. That line raises a Git whitespace warning and is retained as evidence. No interleaved generation, additional pages, accuracy study, optimization, deployment or production implementation was exercised. Windows timings remain historical. Use these Linux measurements only with this exact monitored boundary. The GPU release is consumed. No successor is released.

## Handoff

All reviewed publications and evidence were verified by remote tip checks. The coordinator records the publication of this report in INDEX after commit. Return the scoped result to Jack.
