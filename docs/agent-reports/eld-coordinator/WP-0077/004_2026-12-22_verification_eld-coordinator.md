# WP-0077 / 004 · Verification of one fewer Entmax sort on native Linux

- **Report** `docs/agent-reports/eld-coordinator/WP-0077/004_2026-12-22_verification_eld-coordinator.md` · verification · [reservation](../../../../INDEX.md#wp-0077--isolating-the-second-entmax-sort-on-linux) at `52bae3ac10b22327f7150f8a8c603eb9adfc5997`
- **Author and publisher** eld-coordinator, Ubuntu Codex `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, recorded OpenAI gpt-6.3-astra max · 2026-12-22T15:37:34Z
- **Repository** jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- **Base** `8f3b28898967a3b78984a75d35055413a27eb634` · [prior verification](../WP-0076/004_2026-12-22_verification_eld-coordinator.md)
- **Frozen candidate** `8b2e3ccdfa93362bcc4cad9a63f6aa822b059b4b` · [one release](../../../coordination/WP-0077/release.json) `8b9106ef072f011cfc082c425aa99b2f6d64e330`
- **Evidence** `9eab87c565db3cd2f32dc4b71705b762cc6bf1ec` · [findings](../../../research/WP-0077/findings.md) `18b4d84a9987f39bee9f6db2b2b81b62304c5931`
- **Status** accepted for this experiment · next owner Jack

## What changed and who checked it

Jack approved the isolated second-sort comparison. I froze a private ordered-input change on top of WP-0071 full refresh. A and B retained the original first top-k and all 16 weights. The [Astra memo](../../eld-rd-carbon/WP-0077/001_2026-12-22_research_eld-rd-carbon.md) at `4af1ab79904c6b6c77abb8bef23a8c806c5edffb` set the separate timing rules before measurements. The [design author](../../../coordination/WP-0077/design-session.json) continued the distinct GPT-6.3 Astra max session assigned in WP-0076. Backend effort and usage were not independently metered.

[Opus /002](../../eld-owner-probe/WP-0077/002_2026-12-22_review_eld-owner-probe.md) at `8d74d45dd363184a71d3a5f5cce38f407637db9c` admitted the exact source. [Neon /003](../../eld-math-reviewer/WP-0077/003_2026-12-22_review_eld-math-reviewer.md) at `f60b6be0c7c0e882fe56535ca7b5ab595ff352b3` independently reconstructed and accepted both timing decisions. The [source receipt](../../../coordination/WP-0077/source-review.json) and [reconstruction receipt](../../../coordination/WP-0077/outcome-review.json) give the actual sessions, requested settings and exposed usage. I published all three author returns unchanged on their respective branches. Each publication was verified by comparing report bytes, hash, parent revision, Git author and remote tip.

## Reproduction and failure evidence

1. At `62407d2c13dba41c64288dbfb49a6a2efc040442` the first CPU fixture completed its 200 routing and 15 row checks, then failed in the synthetic attention loop. `check.py` reused the tensor variable `values` as a list of captured rows. Indexing it by a tensor slice raised `TypeError: list indices must be integers or slices, not tuple`. I changed the test variable to `captured` in the frozen candidate, reran all preflight and CPU tests and submitted that revision for review. No model invocation or lease was used for this correction.
2. `python3 -I -B docs/research/WP-0077/check.py` passed under CPython 3.12.3 and 3.12.10. The [recorded commands](../../../coordination/WP-0077/release.json) include `check.py --torch-cpu` on the device-hidden pinned installation, the earlier observer tests and comparisons of the inventory, source, notices, model and input rasters. Both CPU signs, the cutoff, exception restoration and all 720 synthetic visits passed. The same installation, model and raster comparisons passed again after return, using `post77b` as the destination.
3. I checked the free device, lock, process group, service limits and active sleep inhibitor. The worker used the existing native Linux Torch 2.13.0+cu130 environment, one NVIDIA GeForce RTX 5070 Ti, BF16 and checkpoint `0480966938291445591f69f08a13b041c073a96a`. The supervised series took 230.355 seconds. [113 observations](../../../research/WP-0077/evidence/observations.json) included 105 with the sole compute worker. Peak process use was 7,418 MiB, peak Torch reservation 7,134 MiB and minimum free disk space 18,681,110,528 bytes. The log had a Triton deprecation warning for `tl.make_block_ptr`. The existing path completed with no fallback. The [return](../../../research/WP-0077/evidence/return.json) confirms inactive service, absent supervisor and worker, zero compute jobs and successful lock reacquisition and return.
4. One warm request, two diagnostics and all 16 timed requests completed. There were two additional warm weighting sequences and 24 timed weighting sequences on the diagnostic rows. The GPU fixture caught one zero-sign reordering with exact downstream results. All 2,520 diagnostic visits and 18 boundary outputs passed. There were no retries or unplanned exclusions.
5. `python3 -I -B docs/research/WP-0077/report.py | cmp docs/coordination/WP-0077/summary.json -` passed. I separately used CPython `fractions.Fraction` with sequence endpoints and phase timestamps to recover the pair orders, savings, block medians, deviations and decisions. In-memory changes to 14 fields and records were each rejected. Tests covered tensor and prior linkage, replay order, elapsed time, output identity, cache reset, timing probes, terminal counts and device return. The unchanged archive passed again. The additional interval and sensitivity calculations in the findings use the same original records.
6. `git diff --check` covers the packet. I used `git ls-remote`, `git merge-base --is-ancestor`, `git show` and SHA-256 checks to verify publication. The ledger records the final report pin after publication.

## Disposition

On this three-page input, skipping the second sort passed the frozen rule for the complete weighting function (12/12 pairs, median 14.383% saving) and the resident request (8/8, median 1.075% saving). The paired request median was 106.152 ms. The median block saving was 117.585 ms against a 66.563 ms threshold. Retain this as a research candidate for other row widths. Do not extrapolate to arbitrary Entmax inputs, hardware, document populations, accuracy or production latency.

## Change inventory

| Location | Changes |
| --- | --- |
| CURRENT.md, INDEX.md | Reservation and closure |
| docs/coordination/WP-0077/ | assignment.md, plan.md, rasters.json, design-session.json, source-review.json, release.json, checks.json, summary.json and outcome-review.json |
| docs/research/WP-0077/ | README.md, inputs.py, series.py, comparison.py, isolate.py, page_lease.py, page_worker.py, report.py, check.py and findings.md |
| docs/research/WP-0077/evidence/ | 176 new files named and hashed in [the full inventory](../../../coordination/WP-0077/checks.json) |
| docs/agent-reports/ | Only the four WP-0077 reports at the exact INDEX paths. This verification follows the evidence and findings. |
| Private | ~/eLedgerCare-Speed/WP-0077/ contains the assigned scratch, run and provider records. Three dedicated w077-* checkouts remain in /home/eledgercare/dev/eledgercare-worktrees. The one service and inhibitor ended. |

## Limits and handoff

The offline records preserve comparison results and hashes. Transient GPU tensors were discarded. No live parity check can be repeated from those hashes alone. The timing population was one synthetic input repeated in one warm process, with the existing observer and no throughput or cold-start claim. The chair recommends a separate check on the shorter one-page inputs. The current release is spent. No installation, training, checkpoint edit, production change, customer data, further GPU work or successor packet.
