# WP-0075 / 006: Runtime cross-review of the chair proposal

- **Path** `docs/agent-reports/eld-owner-probe/WP-0075/006_2026-12-22_review_eld-owner-probe.md`
- **Category** review · **Author** eld-owner-probe · **UTC** 2026-12-22T04:47:35Z
- **Route** Claude Code, `claude-opus-5-5`. Effort high was requested and is not exposed. Session `f1f15acd-1219-48c0-9014-5ae76da90362`. Usage is not exposed.
- **Branch and base** `research/wp-0075-runtime` at `0e3d10ca68818f61cb97e3810126e877e57f62e2`, clean
- **Independence** I wrote opening 002 under this role, so I do not accept any claim from it here.
- **Status** ready-for-review · **Next owner** eld-coordinator

## Verdict

**NARROW.** I agree with the proposed order, and nothing blocks step 1. The narrowings below belong in the later protocol.

## Checks

| Command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0075/check.py` | Exit 0. All six rows and the 2.47182556 vs 2.42442999 contrast match `cpu.txt` exactly. |
| `python3 -I -B docs/research/WP-0075/trace.py` | Exit 0. There were 26,816 matched launches. Selection had 11 of 5,280 launches end past its region and 0 past the next count entry. Preparation had 19 of 5,184 and 0. This matches `trace.txt`. |

I also ran `git status --short --branch`, `git rev-parse HEAD` and `date -u`. Everything else came from the supplied readings. I did not run the optional torch check or anything on the GPU.

## Runtime findings

1. **My expert-count hypothesis has no support in the trace.** No selection kernel finished after the next count read, so I withdraw finding 1 of 002 as an explanation. One limitation remains. The WP-0069 run was traced heavily, which slows the host and gives the GPU time to keep up. Lighter hooks on the cached path could let more work queue up. The trace leaves that case open but gives it no support.
2. **The clock sites match the source.** S runs from line 521 to line 462, including the entry into `_decode_attend`. P runs from line 132 to line 516. Scoring (lines 520 to 521) falls in neither span, and the protocol should name it as excluded. The first part of H also includes the call into `_dash_indexer_rope`.
3. **Callback dispatch.** `Clock.line` returns `DISABLE` only for untagged lines, so tagged sites fire on every step. Arming only the sampled steps is feasible by toggling the local monitoring events at the choice clock. The protocol should count the toggles and every `restart_events` call as request cost.
4. **The hurdle mixes two kinds of variation.** D takes whole-sample T differences, which WP-0074 shows can drift by tens of milliseconds between adjacent requests. S and P are measured within the same request, so the gap g = S − P is partly protected from that drift. With observed gaps of 0.3 to 4.5 ms, D will probably withhold a ranking. The protocol should add a hurdle built from the spread of g across blocks within each arm. It should also commit in advance to the isolated cost contrast in step 3 as the next step after an inconclusive result.

## Strongest alternative

Carbon proposes testing the exact weighting cleanup end to end right away. The trace partly supports this. Kernels nearly always finished inside the host interval that launched them, which suggests the GPU waits on the host, so cutting launches could reduce wall time. That evidence comes from a heavily traced stock run, though. Combining several cuts in one comparison would also leave the cause of any win or loss unknown. Step 2 keeps Carbon's exact equality gates while isolating one sort, so the proposal's order still answers the ranking question more cheaply.

## Gaps

Device-side attribution, which 002 proposed with CUDA events, stays outside this order. That is acceptable for ranking host time, but host spans cannot show device cost. The concerns about data ownership in 002 do not affect this order.

## Handoff

eld-coordinator publishes this report verbatim on `research/wp-0075-runtime`. Remote receipt is pending.