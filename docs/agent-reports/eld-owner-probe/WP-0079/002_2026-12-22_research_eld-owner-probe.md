# WP-0079 / 002: Runtime trace of history copies versus expert dispatch

- Report path: `docs/agent-reports/eld-owner-probe/WP-0079/002_2026-12-22_research_eld-owner-probe.md`
- Reservation: INDEX.md WP-0079 row 002 · Category: research
- Author: eld-owner-probe · Requested route: claude-opus-5-5, effort high requested only, via Claude Code · Session `94fdc215-baf8-4471-8328-77dc20026c46` · Published by eld-coordinator
- Timestamp: 2026-12-22T18:27:03Z (from `date -u` at start)
- Branch: research/wp-0079-runtime · Inspected HEAD `8eb38467a0f574e21244eeda8ee6b8e80deeb77b` · Packet base `41017ec05faed29cee993fcd5ab3fa50bbeded82`
- Independence: I read no other WP-0079 opening. Status: ready-for-review · Next owner: eld-coordinator

## Summary

I would test expert dispatch first on these lengths. History copying should get its own test only for a much longer prefix. The host intervals in the record understate history because they measure only when the copy is issued, not how long it takes on the device.

## Runtime trace

- **History.** Line 509 (`past_kv.update`) and line 516 (`torch.cat` of FP32 router keys) issue full-prefix copies. The first consumers are `_block_scores_infer` (520) and `_decode_attend` (528). The full FP32 conversions at 475–476 are a separate cost, recorded under `casts`, not `history`. A private preallocated router-key buffer is exact. It needs a reset per request and a slice view over the active prefix. Preallocating the main cache changes layout, because a slice is non-contiguous. On the three-page profile, history took 9.61 ms over 16 steps, about 0.6 ms per step.
- **Dispatch.** Decode has one token with six experts, so every expert gets one row. The `.cpu()` at line 790 is the only forced sync in each MoE layer. Sorting at 752–756 and the scatter-and-cast steps at 815–823 are setup work that could be removed exactly. Read the six IDs once, call each expert on the same `[1,hidden]` row, then multiply and sum in top-k order with the same dtypes. The expert matmuls are unchanged, so this is not the parked S1b batching. Dispatch came to 62.11 ms, about 3.9 ms per step and about 350 µs per MoE layer, assuming 11 of the 12 layers have experts.

## The misleading interval

`count_read` (5.3–6.6 ms) includes waiting for earlier device work, including history copies. `main_history` shows only the time to issue the copy. Because `count_read` stayed small, the device was probably keeping up and the host was the bottleneck at these lengths. That is an inference, not a measurement. Under host-bound conditions, removing issued operations saves time directly.

## Ranking

1. Exact dispatch simplification.
2. Router-key preallocation, as a cheap exact alternative.
3. Main-cache preallocation or a retained FP32 copy, for longer prefixes only.

**Strongest competing argument.** Host intervals hide the device cost of history, so history's true cost is unmeasured. Removing dispatch setup might only move the wait to the line 790 sync.

**Signal that reverses my order.** The first is `count_read` rising with position. The second is a balanced comparison where removing dispatch setup leaves the time to the next sync unchanged. Either means the device is the bottleneck, and then history copies and the casts come first. For a materially longer prefix, check `count_read` and `casts` against position before choosing.

## Checks

| Operation | Result |
| --- | --- |
| `git rev-parse HEAD` | `8eb38467a0f574e21244eeda8ee6b8e80deeb77b` |
| `date -u` | 2026-12-22 18:27:03 UTC |
| `python3 -I -B docs/research/WP-0074/check.py` | PASS |
| Read `summary.json` detail_ns for all six profiles | dispatch subtotals and history figures as above |

I took the source lines and findings from the supplied readings. I did not run `report.py`. I made no timing, GPU, OCR or external access, and made no writes. The layer count comes from 1,200 visits divided by 100 IDs, and the dense first layer comes from the `labels()` logic. Publication receipt is pending.