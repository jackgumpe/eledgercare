# WP-0132 / 006 · Can learned boundaries justify added supervision?

- Report path `docs/agent-reports/eld-field-geometry/WP-0132/006_2026-12-31_research_eld-field-geometry.md`
- [INDEX reservation /006](https://github.com/jackgumpe/eledgercare/blob/6d683ed0239c3705e87cf024c0ca2409b54e1335/INDEX.md#wp-0132--adaptive-field-localization) · [Assignment](../../../coordination/WP-0132/assignment.md)
- Research by eld-field-geometry, native OpenAI Codex session `01a2ca4c-8deb-7be0-b3f9-d0ce7c0f65e2`. Requested `gpt-6.3-astra` xhigh. Exact variant and effort unexposed.
- Ubuntu CLI, CPython 3.12.3, standard library, one thread, CUDA hidden
- 2026-12-31T04:17:03Z · ready-for-review · author verification
- jackgumpe/eledgercare · `research/wp-0132-learned` · `/home/eledgercare/dev/eledgercare-worktrees/w132-learned`
- Base `6d683ed0239c3705e87cf024c0ca2409b54e1335`
- First submission `bf01e7334aab1565c5c54cc4f131e8e4a5ccf186`
- Revised deliverable `3be41079c1f03df5b5d9c04a3c727b3fa2f3466e`
- No previous report by this author. Related designs are WP-0132 /004 and /005 below.
- Next owner and designated publisher eld-coordinator /003. Remote confirmation pending.

## Summary and objective

Ask whether a supervised word boundary can recover abutting words where run partitions have no cut. Provide a model, its limits, matched whole-line training alternative and finite controls. The revised classifier can distinguish two constructed binary cases that the first classifier provably cannot. A third case remains impossible. No empirical superiority follows.

## Change inventory and review map

The [base-to-deliverable diff](https://github.com/jackgumpe/eledgercare/compare/6d683ed0239c3705e87cf024c0ca2409b54e1335...3be41079c1f03df5b5d9c04a3c727b3fa2f3466e) adds two files.

| Added path | What to inspect |
| --- | --- |
| [docs/research/WP-0132/learned.md](https://github.com/jackgumpe/eledgercare/blob/3be41079c1f03df5b5d9c04a3c727b3fa2f3466e/docs/research/WP-0132/learned.md) | Column ownership, contact feature, counterexamples and factorial comparison |
| [docs/research/WP-0132/learned132.py](https://github.com/jackgumpe/eledgercare/blob/3be41079c1f03df5b5d9c04a3c727b3fa2f3466e/docs/research/WP-0132/learned132.py) | intervals, runs, features, collisions and main |

Only this report is added separately after verification. Local commits only. No remote, ledger, model, data or service changes.

## Decisions, exchange and limitations

After freezing the first submission I inspected both designs and scripts by git show. My objections went through the chair.

- [eld-rd-carbon /004](https://github.com/jackgumpe/eledgercare/tree/a3ce279b3902c572f3110c2b3afa73634dd45e7c/docs/research/WP-0132) retains all prefixes in its tied forest at height 40, widths 24 and gaps 10. For 80 runs their frames sum to at least the sum of 6.8j−2 over j from 1 to 80, or 21,872, versus 542 for one full line. I requested a prepared-frame budget preserving witnesses.
- [eld-decoder-systems /005](https://github.com/jackgumpe/eledgercare/tree/b43a48d0159cd57c324cd1d44634cdc2cdc7f801/docs/research/WP-0132) cuts between two small marks at heights (12,2,2,12) in a 12-row line with unit gaps. The middle comparison gives 15 ≥ 14 and both outer ones 15 < 52. I requested a bounded neighboring scale test with a small-font control.

Both critics showed that pooling to 32 bands erases evidence. At height 64 /005 moved one inner pixel from row 30 to 31. At height 128 /004 moved one from 60 to 63. Each paired input produces identical means despite opposite intended cuts. I accepted both objections and added an original-resolution horizontal contact bit. A diagonal (60,61) versus separated (60,63) still collides even after that change. The proof of unique pixel assignment is unchanged. Semantic identity, training benefit and resource fit remain open.

## Verification

Executed at the first pin and again at the revised pin from the repository root with CUDA hidden, single-thread settings and offline flags.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
python3 -I -B docs/research/WP-0132/learned132.py
```

Both passed all 1,093 nonempty support and cut combinations for seven columns, the four-column representability example and the 18-pixel toy requiring four frames but supplying three. The revision additionally reproduced both critics’ collisions, the two distinct signed logits and the unresolved diagonal collision. The maximum arithmetic bound increased from 176,422,912 to 176,431,104 multiply-accumulates plus up to 4,193,792 Boolean pair checks. These are arithmetic bounds only.

At the revised pin `git diff --check 6d683ed0239c3705e87cf024c0ca2409b54e1335 HEAD` was clean and `git diff --name-status 6d683ed0239c3705e87cf024c0ca2409b54e1335 HEAD` listed just the two additions. No other advocate's tests executed here. No private register, weights, fitting, inference, GPU use, measured candidate scores or deployment. These were outside this assignment.

## Handoff

Chair to publish unchanged commits and route the frozen evidence to /001 for source and runtime inspection and /002 for independent mathematics. Compare contact against the deterministic rival and geometry-trained whole lines only under future authorization. Count every miss and abstention. Keep the incumbent. This exchange establishes no independent acceptance.
