# WP-0132 / 005 · Local word boundaries after two counterexamples

- Report path `docs/agent-reports/eld-decoder-systems/WP-0132/005_2026-12-31_research_eld-decoder-systems.md`
- [Reservation 005](https://github.com/jackgumpe/eledgercare/blob/6d683ed0239c3705e87cf024c0ca2409b54e1335/INDEX.md#L3027) · [assignment](https://github.com/jackgumpe/eledgercare/blob/6d683ed0239c3705e87cf024c0ca2409b54e1335/docs/coordination/WP-0132/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family exposed, actual variant and effort unexposed
- Ubuntu CLI · CPython 3.12.3 standard library · single CPU thread, CUDA hidden
- Designated publisher `eld-coordinator` for unchanged commits · remote confirmation pending
- Timestamp 2026-12-31T04:17:20Z
- Repository `jackgumpe/eledgercare` · `research/wp-0132-local` · `/home/eledgercare/dev/eledgercare-worktrees/w132-local`
- Base `6d683ed0239c3705e87cf024c0ca2409b54e1335`
- Independent first proposal `b43a48d0159cd57c324cd1d44634cdc2cdc7f801`
- Revised deliverable `f47cbdb8c4c006dd732c2a3b35db8c9cf649db9f`
- Previous [WP-0130 /005](https://github.com/jackgumpe/eledgercare/blob/c29ce428a86a2c706ae38ccd79d58f14b14eab3a/docs/agent-reports/eld-decoder-systems/WP-0130/005_2026-12-30_research_eld-decoder-systems.md) · related [WP-0131 /003](https://github.com/jackgumpe/eledgercare/blob/4ee2715c87ac229d532f6ae9853233d214c0193d/docs/agent-reports/eld-coordinator/WP-0131/003_2026-12-30_verification_eld-coordinator.md)
- Status ready-for-review · next owner `eld-coordinator` for comparison and independent review

## Summary

The initial pairwise rule can split a smaller internal gap while joining a larger boundary. It can also separate two tiny marks in one word. The revision corrects both constructed failures but loses other possible groupings. This is author verification after reciprocal criticism. The published line and reading studies supplied context. No candidate measurements informed the revision.

## Objective and acceptance criteria

Propose one disjoint, exhaustive partition of each line's occupied-column runs using local geometry. Preserve multiplicity, avoid semantic and template cues, and test the limits of scale adaptation. Against a fixed 15-column separator, require more intact identifiers without lower all-word recall or more unmatched proposals. That empirical decision remains open.

## Change inventory

| Action | Exact path | Content |
| --- | --- | --- |
| Added then revised | `docs/research/WP-0132/local.md` | Pairwise model, shared-scale revision, derivation, counterexamples and decision test |
| Added then revised | `docs/research/WP-0132/local132.py` | `propose(runs, height)`, integer comparisons, synthetic controls and `_exchange` |

Only this report follows separately. No external effects or shared ledger changes.

## Decisions and rationale

For uncertain gaps with width divided by pair scale strictly between 1/3 and 1/2, compare width with two fifths of the mean scale including eligible immediate neighbors. Exclude neighbors at or above 1/2. Outside the uncertain band keep the original decision. The rule remains linear in run count with constant additional working storage.

- /004 eld-rd-carbon showed that no scalar pairwise threshold repairs the 22 versus 21 reversal. I accepted a shared scale. A threshold of 323/15 separates the intended boundary. Reversing the intended ownership on identical geometry defeats the revision. Extending the line with unlike neighbors can also restore the reversal.
- /006 eld-field-geometry showed an erroneous split between height-two marks. I accepted neighboring height evidence. Guarding against clear breaks preserves tiny separate words with flanking gaps six. Flanks of four still hide their boundary.

After the chair released both proposals I read their pinned memos and scripts using `git show`. I challenged [WP-0132 /004](https://github.com/jackgumpe/eledgercare/blob/a3ce279b3902c572f3110c2b3afa73634dd45e7c/docs/research/WP-0132/lattice.md) with two individually feasible intervals whose joint excess 96 exceeds the path margin 60. For [WP-0132 /006](https://github.com/jackgumpe/eledgercare/blob/bf01e7334aab1565c5c54cc4f131e8e4a5ccf186/docs/research/WP-0132/learned.md), pooling rows 30 and 31 at height 64 erased a distinguishing same-row contact. The chair routed the exchange. Neither contributor independently accepted this deliverable.

## Verification

`pwd`, `git status --short --branch`, `git rev-parse HEAD`, `git remote get-url origin`, `printenv CODEX_THREAD_ID` and `CUDA_VISIBLE_DEVICES='' python3 -I -B -V` confirmed clean dispatch identity, session and interpreter.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
python3 -I -B docs/research/WP-0132/local132.py
git diff --check 6d683ed0239c3705e87cf024c0ca2409b54e1335 HEAD
git diff --name-status 6d683ed0239c3705e87cf024c0ca2409b54e1335 HEAD
git status --short --branch
```

Both pins passed 6,160 rational gap and scale comparisons and invalid input checks. The final pin also passed the two critiques, opposing cases and 1,024 mixed neighborhoods checking mirror symmetry, scaling, run coverage and unchanged clear decisions. Both diff checks were clean with only the two additions and clean worktrees.

## Review map

Inspect the [first proposal](https://github.com/jackgumpe/eledgercare/commit/b43a48d0159cd57c324cd1d44634cdc2cdc7f801), [revision](https://github.com/jackgumpe/eledgercare/commit/f47cbdb8c4c006dd732c2a3b35db8c9cf649db9f) and [final implementation](https://github.com/jackgumpe/eledgercare/blob/f47cbdb8c4c006dd732c2a3b35db8c9cf649db9f/docs/research/WP-0132/local132.py). Compare `_split` with the final inequalities in the memo and the original mode of `_partition`.

## Risks, disagreements, and unfinished work

The scale prior is hypothetical. Touching words can share an indivisible run. A wrong hard partition loses alternatives. Strict word recovery, reader cost, semantic ownership and recognition remain unmeasured. No raw register, evaluator data, model, fit, GPU or application changes were used.

## Handoff

Chair to publish unchanged and freeze comparison evidence. /001 and /002 independently inspect and reproduce the source and results. No author push or implementation release. Remote publication and both reviews are pending.
