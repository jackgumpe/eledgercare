# WP-0076 / 002 · Independent source and runtime review of the balanced timing diagnostic

- Report path: `docs/agent-reports/eld-owner-probe/WP-0076/002_2026-12-22_review_eld-owner-probe.md`
- Reservation: INDEX.md WP-0076 row 002
- Category: review
- Author: eld-owner-probe
- Actual route: Claude Opus 5.5 (`claude-opus-5-5`) via Claude Code. High effort was requested and is not exposed.
- Session: `dd0c52ce-120a-461b-906b-4218f396dc1d`
- Timestamp: 2026-12-22T11:05:02Z (from `date -u`)
- Repository and branch: jackgumpe/eledgercare · `review/wp-0076-runtime` · w076-claude
- Inspected revision: `b6e361d9f6f512924fe8073b77d20ec3b943fd29`. Packet base is `46afa6fd674fdb9e2beeaca4809e024e2d1ab7e2`. Design /001 is at `af8f6a4a49dff0374af9f53f2e0dd197345799a1`.
- Status: accepted for this diagnostic only
- Next owner: eld-coordinator

## Summary

**ACCEPT.** I found no release blockers. This covers the frozen WP-0076 timing diagnostic only. It approves no implementation, optimization or later runs. I am independent of /001 and of the chair's source.

## What I did

The chair supplied these files in the dispatch: AGENTS, CURRENT, the INDEX row, the assignment, the plan, the WP-0076 README, /001, and the inputs, series, page_worker, page_lease, clocks, report and check modules, plus WP-0074 comparison.

I ran these commands myself:

| Command | Result |
| --- | --- |
| `git status --short --branch` | `## review/wp-0076-runtime`, clean |
| `git rev-parse HEAD` | `b6e361d9f6f512924fe8073b77d20ec3b943fd29` |
| `python3 -I -B docs/research/WP-0076/check.py` | Exit 0. Printed `PASS. 21 slots, balanced blocks, real monitoring lifecycle, 16 hits, marker counts, masks, arithmetic, negative controls and deadlines.` |

I also read these source files myself: the pinned native source `hf-modeling_deepseekv2.py.txt` (lines 126–133, 339–374, 455–463 and 500–531) and WP-0074 `reuse.install`.

## Findings

**Schedule.** The six blocks are ABC, CBA, BCA, ACB, CAB and BAC. Each setting appears twice in each position, and each ordered transition appears twice. Slots 1 and 2 are the G and H diagnostics, and they come before any timed call. There are 21 slots in total. The release binding, the worker and report.py all agree on that count.

**Step toggles and the final choice.** The clock is armed after e_k is recorded and disarmed after e_{k+1} is recorded. None of the sampled steps are adjacent, so each sampled hit gets its own on/off pair. The hit at step 209 ends at e_210, which is the stop-token event. Its disarm is checked with no right-hand clock bound (`s<N` is false), and that is correct. The count of 32 toggles per code and the per-layer label order are both enforced. Marks outside a sampled step raise an error and fail closed.

**Anchors in the native source.** P starts at line 132, the indexer rope entry. Line 516 comes after `_router_qk` returns inside autocast, so preparation covers positional setup, autocast entry, projection, normalization and rotation. Line 521 comes after block scoring. Line 462 is the entry to `_decode_attend`. Q covers lines 367 to 372 (projection and normalization, no rotation). W covers line 354, the entmax call. Each of these anchors has a single call site in the decode function and is not inside a loop. The full-refresh treatment builds `alternate` from `stock.__code__`, so the local line events still fire on the same code object. Only `_block_scores_infer` is replaced, and it sits between the two spans.

**Comparison math.** `rank(both, hurdle)` implements m_d > E for both directions. `outer_only` implements the B-only check against R_B. `sensitivity_D` equals max(H, the largest range of T within any block). Ties and sign reversals return unresolved. The worked examples in /001 are reproduced in check.py.

**Cache, runtime and resource guards.** Cache lifetime, page switches at choices 0, 71 and 209, byte identity with WP-0074 output-5 on every boundary slot, restoration of the patched functions, the 12 GiB reserved-memory cap, rejection of foreign compute, the disk floor and series-size cap, and the 600/360/2400 s deadlines all fail closed. Every attempt is preserved.

**Release binding.** `release_check` pins the integrated parent, requires that the release commit changes only release.json, requires that the source is unchanged since review, ties the review receipt to the SHA of this report, and limits the lease window to 3600 s with a start in the first 1000 s.

## Optional limitations (not blockers)

1. Lines that return DISABLE may or may not be re-instrumented when the events are re-armed. `untagged` is recorded only as a request total. Recording a per-step count would show whether the callback load inside the spans differs between the first hit and later ones.
2. The single-visit call structure is proven only by the runtime sequence check. A mismatch would withhold the decision and use up the lease. It would not produce a wrong ranking.
3. T in B and C includes the arming cost inside each sampled interval. So B−A and C−A are not pure hook costs. The README already states this.
4. A bias that the marker placement adds equally to B and C still passes the rule. /001 states this openly.

## Not inspected or not run

- The systemd unit, sleep inhibitor, `release.json`, `source-review.json`, `positions.modules` and the device return path. Most of these are not yet authored.
- `--torch-cpu` and `report.py`. Torch was not authorized for me, and there is no evidence yet for report.py.
- No hardware, model or network access.

## Handoff

The chair may bind the release to `b6e361d9f6f512924fe8073b77d20ec3b943fd29` together with the publication SHA of this report. No corrections are required. If the source changes, it needs another independent check. Remote receipt is pending publication by eld-coordinator.