# WP-0092 / 001 · Does one capture pay across sixteen windows?

**Separate recovery, magnitude and breadth.** [WP-0090](../../../research/WP-0090/findings.md) saved 11.58% on w02 with fresh capture. Here w02 inherits graphs from w01. Saving 16 s there while losing 1 s in each other window leaves only 1 s before join overhead. A 2 s slower join reverses the result.

## Pair entire documents

Use the [plan](../../../coordination/WP-0092/plan.md) with stock warm-up, then these eight rounds of four documents, then two excluded diagnostic documents. E is eager with summary reuse and ordered Entmax. P adds router replay.

```text
EP EE | PE EE | PE EE | EE EP | EE EP | EE PE | EE PE | EP EE
```

Label each EE pair in its round's treatment order. Each order has two treatment pairs first and two second. P occupies positions 2,5,9,16,20,23,27,30, centered at 16.5. Every P has one preceding and two following E documents. Report first minus second following E to detect possible carryover. Recalculate all eight savings against immediately preceding E. If that sum reverses sign, flag dependence on order. Neither check eliminates nonlinear drift.

Start synchronized before first render, finish after mapping, join, durable publication, disposal and final drain. Include all fifteen intervening gaps and resets. Charge stream creation on first use, all twelve live captures in w01 and teardown once. Reconcile the document clock with summed decode, remaining request time and gaps including join.

For each endpoint in ns use d=E−P, reporting 100d/E within pairs. Apply the [prior rule](../../../research/WP-0090/experiment.py#L110-L131). For adjacent opposite-order savings u,v take q=(u+v)/2 and r=(u−v)/2. Require ≥7 wins, ≥3 per order, every q positive and median(q)>2 max(MAD(q),median|r|), with unscaled median absolute deviation. Mirror for slowdown. Veto either directional EE result and require absolute balanced median above the largest two-round mean absolute EE gap. Otherwise unresolved.

Require faster documents and summed decode plus positive total elapsed savings for recovery. Test w02 separately and test the other fifteen request times summed per document. Only sixteen individual passes support uniformity. Windows share eight pairs.

## How much transferred?

Propose a secondary 6% hurdle for document and w02 separately, roughly half the earlier dense advantage. Apply the same positive screen to 94E−100P with original EE veto and 100 times its unshifted floor. This tests remaining headroom after charging 6% of E. Failure leaves smaller gains eligible.

Across six directly adjacent combined-arm repeats in [WP-0086](../../../research/WP-0086/findings.md), absolute differences reached 1.553% of first time despite 7.41% drift between group medians. WP-0090 absolute EE gaps reached 1.915%. Replay saved at least 8.568%. After the proposed charge the balanced median still clears both hurdles, 8.339 s versus 2.583 s and 1.432 s. Historical comparisons motivate the threshold. Current controls decide. At the slowest prior combined document time, 34 documents take 10,765 s before additional overhead. Diagnostic readbacks and drift still threaten the 15,600 s cap.

## Check lifetime and memory

Require exact stock IDs, stop, text, witness, source links and ordered joined bytes on all scored documents. Reset the 827-ID prompt, history and summaries every request. Keep compatible weights, router identities, layout and stream ordering. P publishes 6,105×12=73,260 independent Q/K pairs per document. Across the two diagnostics retain one separate set through w16→w01. Check 146,520 pairs against eager bytes and 146,508 after overwrite, comparing layer digests across documents. Any mismatch, missing slot or guard breach withholds qualification.

Record synchronized current allocated, active and reserved bytes at entry, live, disposal and returned scope, separately from inference peaks. Reconcile stream and pool changes against [WP-0091](../../../research/WP-0091/findings.md). One handle and nine sets predict 34+9×24=250 MiB additional reservation, including 226 through measured documents, conditional on the same allocator behavior. Check all 120 measured P windows after w01 individually for zero net reserve change, plus gaps, eager controls, retries and final release. Distinguish first shape effects from graph pools. A new pool on w02 challenges retention. Opposite changes can cancel in totals. Require 72 tracked objects while resident and zero after disposal. Idle reservations can persist. No long-run bound follows.

## Record

- Research · eld-rd-carbon · 2026-12-26T03:06:52Z · ready-for-review. Continuing [OpenAI native Codex](../../../coordination/WP-0091/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Actual backend, effort and usage unexposed locally. Prior WP-0091 /001 author.
- jackgumpe/eledgercare · `research/wp-0092-design` · `/dev/shm/eld-wp0092-01a2949b/w092-astra`. Base `2577483ee08cc34e33e057444b18b72a67c825f3`, clean dispatch `d30770bd33920b88ca344468a1bc5a787476c1b8` via `git status --short --branch` and `git rev-parse HEAD HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` verified all 4,719, 224 and 988 sealed records for WP-0086, WP-0090 and WP-0091 respectively, timing arithmetic, schedule, memory and counts. No device, model or external work.
- Sole [reserved](../../../../INDEX.md#wp-0092--linux-persistent-replay-across-48-pages) addition `docs/agent-reports/eld-rd-carbon/WP-0092/001_2026-12-26_research_eld-rd-carbon.md`. Unstaged. No commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
