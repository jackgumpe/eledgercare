# WP-0092 / 002 · Persistent replay across the 48-page register, source review

- Report path · `docs/agent-reports/eld-owner-probe/WP-0092/002_2026-12-26_review_eld-owner-probe.md` ([reservation](../../../../INDEX.md#wp-0092--linux-persistent-replay-across-48-pages))
- Category and author · review, eld-owner-probe
- Timestamp · 2026-12-26T03:12:42Z
- Route · Claude Code, requested `claude-opus-5-6` at `xhigh`. The environment names `claude-opus-5-6`. Actual effort is not exposed.
- Session · `d04f9709-686e-41d3-ab2f-811287199093` as dispatched. A locally saved tool result used directory ID `2012813c-8417-4889-8633-81583cb5069d`, so the chair should reconcile the two.
- Repository and branch · jackgumpe/eledgercare, `review/wp-0092-runtime`, worktree `/dev/shm/eld-wp0092-01a2949b/w092-claude`
- Base · `2577483ee08cc34e33e057444b18b72a67c825f3`
- Inspected revision · `f58668d01a113a5b343229718a8cdcb27087ecb2`
- Related report · [WP-0092 / 001](../../eld-rd-carbon/WP-0092/001_2026-12-26_research_eld-rd-carbon.md)
- Status · accepted for release preparation
- Next owner · eld-coordinator

## Disposition

**I accept the design and source at the inspected revision. I found no release blocker and require no source correction.** The planned CPU validation, exact release commit and observed device admission must still pass. This is independent review. I did not write the design or source.

## What I checked

**Graph life.** The WP-0091 replay and allocator hashes are pinned, and the offline check confirms those files are loaded. Each measured P document owns one set from w01 through w16. The two diagnostic documents share a ninth set. One side stream serves all nine. Exceptions restore the binding and dispose of the set.

**Clocks.** The document clock starts at the synchronized w01 render and stops after join, durable publication and a drain. It includes capture, disposal, resets and all fifteen gaps. The reader requires windows, gaps and join tail to sum exactly.

**Schedule and decision rules.** Every P has one E before it and two after. Adjacent rounds have opposite orders, as the balanced rule requires. The 6% test fails at exactly 94 against 100 and passes at 93. An eager control that qualifies in either direction vetoes the result.

**Parity and references.** Every window must equal its pinned stock bytes. Every join must equal the pinned document, whose truth score is recomputed. Diagnostic counts of 146,520 direct and 146,508 delayed checks follow from 6,105 IDs, twelve layers and one missing final overwrite per layer.

**Memory.** All 151 retained windows are compared with the exit of their set's first window, in total and pool-tagged bytes. Requiring zero eager growth is reasonable. WP-0086 reported 7,134 MiB reserved in every group, including dense calls.

**Service bounds.** WP-0086 averaged about 312 s per document, which projects to about 10,620 s for 34. That leaves roughly 4,900 s for loading, diagnostics and drift. Dense diagnostics in WP-0091 took 141 to 144 s against the 420 s limit. WP-0086 used under 30 MB for 769 slots against the 128 MiB cap.

## Verification

| Operation | Result |
| --- | --- |
| `git status --short --branch`, twice | Clean on the assigned branch |
| `git rev-parse HEAD` | Matches the inspected revision |
| `python3 -I -B docs/research/WP-0092/check.py` | Passed, with `real torch decorator False` |
| `date -u` | Bracketed the review |

Routing, plan, design and main source were supplied in the dispatch. I separately read [check.py](../../../research/WP-0092/check.py), the paired rule, binding, clock and reuse modules, the worker's peak reset, and selected WP-0086 and WP-0091 evidence.

## Nonblocking limits

- **CPU Torch and rendering were not run.** My permitted command excludes those flags. The chair should run `--torch-cpu` and `--render` in the pinned environment before release.
- **Short windows can jump.** Two identical eager calls in WP-0091 took 11.41 and 19.27 s. A similar jump is about 2.5% of a document and could leave the result unresolved.
- **The first document is also the first dense call.** Any cold-start cost favors P in that pair. Report the pair individually.
- **Stability is all or nothing.** Growth in one eager window withholds the combined result even if replay is sound. Report where it occurred.
- **Measured P calls lack per-projection comparisons.** Their evidence is exact final output, witness and counts.
- **Two results need manual reporting.** The reader stores the inputs but does not print the 226 and 250 MiB predictions or a sixteen-window uniformity verdict.

## Record and handoff

No denials occurred. I made no repository edits, commits or pushes and used no device, model run or external source. The tool saved one oversized search result under the local Claude directory. This report is the sole addition. Publication and remote receipt are pending eld-coordinator. Any source change after this revision needs a fresh check.