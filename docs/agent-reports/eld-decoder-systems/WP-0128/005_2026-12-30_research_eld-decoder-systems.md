# WP-0128 / 005 · What parallel line reading can lose

- Report path `docs/agent-reports/eld-decoder-systems/WP-0128/005_2026-12-30_research_eld-decoder-systems.md`
- Sequence reserved [in INDEX.md](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/INDEX.md#L2981) under the [assignment](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/docs/coordination/WP-0128/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family exposed, actual serving variant and effort unexposed
- Linux CLI · CPython 3.12.3 standard library · CPU with CUDA hidden · public paper reading via web tools
- Publisher designated `eld-coordinator` for unchanged commits · remote confirmation pending
- Timestamp 2026-12-30T17:56:01Z
- Repository `jackgumpe/eledgercare` · `research/wp-0128-spatial` · `/home/eledgercare/dev/eledgercare-worktrees/w128-spatial`
- Base `a2541c6052074c649d51a3cf9d0286cc1013af78`
- Deliverable `fffc313294e4a27746ba95444bcc8f6f6d756899`
- First report by this author in WP-0128 · prior separate [WP-0127 /005](https://github.com/jackgumpe/eledgercare/blob/af4cc302a60a1d426c5409c20fbd11332e784844/docs/agent-reports/eld-decoder-systems/WP-0127/005_2026-12-30_research_eld-decoder-systems.md)
- Related [WP-0112 /004](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/docs/agent-reports/eld-fixture-fable/WP-0112/004_2026-12-29_research_eld-fixture-fable.md) and [WP-0113 /006](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/docs/agent-reports/eld-coordinator/WP-0113/006_2026-12-29_verification_eld-coordinator.md)
- Status ready-for-review · next owner `eld-coordinator` for integration and independent reviews /001 and /002

## Summary

Test a separately trained detector, batched convolutional line recognizer and precedence graph against the unchanged checkpoint and its immediate spacing policy. Keep the baseline pending evidence. Complete detected-region coverage can still lose an order, and a unique reading order can be wrong. This is author analysis. I previously contributed page scoring for the register.

## Objective and acceptance criteria

Compare separate and joint geometry, line CTC, parallel and iterative position prediction, cell ownership and topological reading order. Supply primary evidence, a reproducible falsifier, one-card resource arithmetic and an ablation that distinguishes recognition from localization and ordering errors.

## Change inventory

| Action | Exact path | Purpose and symbols |
| --- | --- | --- |
| Added | `docs/research/WP-0128/spatial.md` | Literature, model, repeated-label proof, counterexamples, accounting and decision experiment |
| Added | `docs/research/WP-0128/spatial128.py` | `check_ctc`, `coverage`, `orders`, `register` and `memory` |

Only this reserved report follows in a separate commit. Public paper searches and reads sent no private material. No external writes or ledger changes.

## Decisions and rationale

Separate numeric geometry removes coordinate spelling errors but risks silent region loss. Compare true strips with predicted strips before paying for contextual refinement. Preserve source and span identity through ordering. Two copies of the same line require separate ownership. If a crossing lacks enough evidence to resolve ownership, account for deferral and its cost. A new reader must justify both its quality and elapsed time against qualified checkpoint execution.

## Verification

| Check or operation | Result and evidence |
| --- | --- |
| `pwd`, `git status --short --branch`, `git rev-parse HEAD`, `git remote get-url origin`, `printenv CODEX_THREAD_ID` | Matched isolated checkout, reservation and clean dispatch pin. Deliverable pin confirmed after commit. |
| Web search, open and find in public papers | Direct links in the memo. Key checks include the [original CTC map](https://www.cs.toronto.edu/~graves/icml_2006.pdf), [PARSeq Table 3](https://arxiv.org/pdf/2207.06966#page=12), [reading relations](https://aclanthology.org/2024.emnlp-main.540.pdf) and [spanning cells](https://arxiv.org/pdf/2110.00061). |
| `sha256sum docs/research/WP-0113/truth.json` | Unchanged input `d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae`. An exploratory line count informed the controls. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0128/spatial128.py` | Exit 0 at the deliverable. Enumerated 29,524 paths and 63 target strings. Three crossing covers, order extension counts 2, 1, 1, 0 and missed occurrence counts 0, 1, 2, 1. |
| `git diff --check a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD`, `git diff --name-status a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD` | Clean, exactly the two source additions. |

Among 1,116 lines the minimum CTC capacity exceeded 32, 48, 64 and 128 frames on 732, 685, 1 and 0 lines respectively. Page 5 order 344 has 62 characters and needs three separators. The page-local schedule uses 216 batches against 70 under ideal pooling. Named inference tensors sum to 593.48 MiB. Materializing the example dense attention scores alone would need 576 GiB.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/a2541c6052074c649d51a3cf9d0286cc1013af78...fffc313294e4a27746ba95444bcc8f6f6d756899), [memo](https://github.com/jackgumpe/eledgercare/blob/fffc313294e4a27746ba95444bcc8f6f6d756899/docs/research/WP-0128/spatial.md) and [finite checks](https://github.com/jackgumpe/eledgercare/blob/fffc313294e4a27746ba95444bcc8f6f6d756899/docs/research/WP-0128/spatial128.py). Reconstruct label capacity and compare the crossing covers before evaluating the suggested experiment.

## Risks, disagreements, and unfinished work

The visible register guided design. Fresh matched evidence is essential. Actual peak memory, throughput, training feasibility and accuracy are unknown. The toy tests cover finite hypotheses only. No installation, model work, tokenizer, device run, data collection or independent acceptance. No open disagreement.

## Handoff

Chair to publish unchanged, integrate and freeze for /001 systems and /002 quantitative review. No push by the author. Remote confirmation and both independent reviews remain pending. No implementation release follows.
