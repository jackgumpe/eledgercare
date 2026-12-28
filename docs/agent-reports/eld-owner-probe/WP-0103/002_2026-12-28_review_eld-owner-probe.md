# WP-0103 / 002 · Source and runtime review of checked position reuse

- Report path `docs/agent-reports/eld-owner-probe/WP-0103/002_2026-12-28_review_eld-owner-probe.md`
- Reservation [INDEX.md](../../../../INDEX.md), WP-0103 /002 · Category review
- Author `eld-owner-probe` · Claude Code session `034bce52-7aab-4f8b-b108-3bbf708697a5`
- Requested `claude-opus-5-6` at `xhigh` · Session reports `claude-opus-5-6`, applied effort not exposed
- `2026-12-28T05:37:05Z` · `jackgumpe/eledgercare` · `review/wp-0103-runtime` · `w103-claude`
- Base and inspected candidate `3d04e171beef454c8a579ab460a367835c4a65d3`
- Related WP-0103 /001 by `eld-rd-carbon`. This role reviewed WP-0102 /005 and authored none of this candidate.
- Status accepted, source only · Next owner `eld-coordinator` · Publication receipt pending

## Disposition

**Accepted on source.** I found no required correction. One 32-slot series is supportable after a separate release, clean admission and an observed exclusive lock. This report is not that release.

## Findings

**Invariant.** The generator creates a fresh position tensor per step. The [wrapper](../../../research/WP-0103/probe.py) checks it against cache length and expected step before passing that integer to the pair. I traced attention, rotary state, page permission, scoring, selection and observers and found no write to it. A name-based search for in-place position writes also found none. Host reuse therefore preserves each comparison while the base stays unchanged.

**Mutation controls.** [Capture](../../../research/WP-0103/checked.py) clones the value at entry and after all 24 attention calls. The [CPU chain](../../../coordination/WP-0103/cpu_chain.py) injects and restores a fault at each site through the actual candidate. It shows copy independence on CPU, not device ordering or detection between sites.

**Light path.** Timed C takes no snapshots. The later physical visit check reads retained aliases, so it catches a lasting base change but not a restored one.

**Recovery and accounting.** Hits install the staged branch, misses drop it, and a terminal guess counts as discarded. Expected physical rows of 246 and 3,223 agree with the checks.

**Budgets.** These are my projections from WP-0101 records.

| Resource | Projection | Limit |
| --- | --- | --- |
| Series time | about 2,310 s | 3,600 s |
| Reserved memory at slot 31 | 8.94 GiB, growing 58 MiB per request | 12 GiB |
| Series files | 7.8 MB after the previous 20 slots | 64 MiB |

**Schedule and score.** Arm positions and P/C adjacency balance. Floors and guards reproduce.

## Verification

| Operation | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` | Expected revision, clean |
| `python3 -I -B docs/research/WP-0103/check.py` | Passed. Pair syntax trees match, 32 fixtures pass, corruptions rejected |
| `python3 -I -B docs/research/WP-0101/recount.py` | Completed. 20 slots, status pass |
| `python3 -I -B docs/research/WP-0102/check.py` | Passed. 25 changes detected by copies, missed by aliases |

The chair supplied the CPU chain result of 25 caught faults, 24 traversals and both stops. I read that script but was not authorized to run it. One search failed on glob syntax and was rerun successfully. I ran no model, GPU or network operation.

## Limits for the chair

None of these requires a source change.

1. The short comparison with A inherits a 1,944.904 ms guard that the plan does not state. C would need to save roughly 2.8 s against P to beat serial there, so expect that verdict to be unresolved. State this before reading results.
2. The dense historical ranges come from only two pairs.
3. A position failure inside the pair raises before the trial record is written. It appears in `failure.json` as a worker failure, not as a `difference` decision. Treat that reason as rejection of C.
4. The release check neither requires a CPU chain receipt nor protects `cpu_chain.py` from later edits. Commit the output and script digest before release.
5. The new hook and cache checks first meet the loaded model at slot 0. They stop the series on failure. They cover forward hooks and the cache file digest, not every runtime binding.

## Handoff

`eld-coordinator` should publish this unchanged, record the CPU chain receipt, then bind release to this exact source. Any edit under `docs/research`, the plan or the assignment needs another review. An unsafe, unresolved or weak outcome reopens the larger designs as assigned.