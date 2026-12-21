Source reading is complete. The report follows.

# WP-0068 / 001: Measure the decode timeline before choosing shape, history or expert work

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0068/001_2026-12-21_research_eld-fixture-fable.md`
- Category: research. Author: eld-fixture-fable. Independent opening, no other opening seen.
- Route: Claude Code CLI, `claude-fable-5-2` as exposed, effort high requested only, session `d84e1582-0d03-4986-9072-54337d605131`. Usage not exposed.
- Timestamp: 2026-12-21T22:31:28Z
- Branch and inspected base: jackgumpe/eledgercare `research/wp-0068-interactions`, clean, `d50abe5e3ae4c245f9b7e84b6ab919771bcb784b`
- Status: ready-for-review. Next owner: eld-coordinator. Receipt pending.

## Checks

I ran the three permitted shell commands. I read the WP-0065 README, `hf-modeling_deepseekv2.py.txt` lines 335–419 and 480–531, and `hf-_sparse_base_impl.py.txt` lines 751–824. Dispatch supplied the routing, brief, WP-0067 summary and WP-0017 findings. I did not open the truth file, WP-0016, WP-0054 or WP-0049 to WP-0051. Arithmetic is by hand. No denials.

## Position

**What overturns shape-first.** Shape work is not separable from history work. Block IDs, padding and the validity mask are built inside the same per-token function that rebuilds every block summary and re-concatenates the FP32 index keys (lines 389–408 and 516). Reusing completed summaries within a block skips those shape builds as a side effect. On WP-0065's conditional count that is 13 rebuilds per layer instead of 363. A shape-first result would be superseded by the next item.

**Prediction.** Shape caching alone saves under 0.54 s on the WP-0067 page. That equals the observed 3.04% span, roughly 120 microseconds per layer step. Six whole-page reads cannot see it. A paired series showing more with identical IDs falsifies this.

**Disproof from Windows.** On page 21, S1b, S1c and S2 each alone produced the same wrong ID while the margin fell from 0.125 to a tie. The failure belongs to a thin margin rather than one mechanism. An identical dense page qualifies no floating-point change.

**Expert-first versus history-first.** Expert batching gave the only large Windows saving, 12.44 s over six pages, and it changes BF16 arithmetic. History reuse keeps native arithmetic for completed blocks and can be checked bit for bit against a fresh build. I rank exactness over size.

## Ranked order

1. Stock decode timeline. Take host timestamps at each accepted token. The token is already a host integer, so this adds no synchronization. This is the smallest first test.
2. History-first. Reuse completed-block summaries with live masking on every query, plus preallocated index keys. Shape caching rides along.
3. Expert bookkeeping only. `moe_infer` scatters, sorts and loops over 64 counts to run six experts. Keep each expert call and the weighted-sum order.
4. Parked. Batched expert arithmetic, S1c, S3, S0, the CPU helper, the fitted checkpoint and extra passes. Quality items reopen on extraction evidence as a separate decision.

**Competing choice.** I expect step time to be nearly flat from position 279 to 641 because the tensors are small. A flat profile leaves operation count as the driver. Expert bookkeeping then contends equally and a one-layer site comparison decides.

**Reversal and stop.** If the last quarter of steps runs over 10% slower than the first, history-first is confirmed. If decode is under half of 17.7 s, the decode queue yields to rendering, prefill and publication. Stop any candidate at the first logit mismatch on a matched prefix.

**Missing idea.** Record the stock top-two logit margin per step. Later changes are then judged on thin-margin fields rather than page text.