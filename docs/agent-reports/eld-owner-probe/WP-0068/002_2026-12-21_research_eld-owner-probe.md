# WP-0068 / 002: Runtime opening on the Linux research order

- Report path: `docs/agent-reports/eld-owner-probe/WP-0068/002_2026-12-21_research_eld-owner-probe.md`
- Category: research
- Author / agent ID: eld-owner-probe
- Route: requested Claude Opus 5.5 high. Model ID exposed as `claude-opus-5-5`. Effort not exposed. Claude Code CLI, session `e2631003-0462-4ace-8cc3-939030716474`
- Published by: eld-coordinator (receipt pending)
- Timestamp: 2026-12-21T22:33:34Z
- Repository / branch: jackgumpe/eledgercare · research/wp-0068-runtime
- Inspected revision: `d50abe5e3ae4c245f9b7e84b6ab919771bcb784b`. The integration base is `37d010a1…`
- Status: ready-for-review · Next owner: eld-coordinator

## Source and checks

The chair supplied the routing, assignment, brief, WP-0067 summary and WP-0017 findings. I read WP-0065 README and `research/astra/sources/hf-modeling_deepseekv2.py.txt` lines 339–531 myself. I also ran `date -u` and `git rev-parse HEAD`. I ran no timing, model or device work.

## What the source shows

- Each decode step calls `k_all.float()`, `v_all.float()` and `repeat_kv` on the entire cache (lines 475–479). Attention is then computed densely over all S keys with a mask (line 480). The sparse selection changes the weights but not the amount of work.
- `torch.cat` copies the full FP32 index-key history every step and stores it on the cache (lines 516–517).
- `_block_scores_infer` rebuilds every block summary from all keys every step (lines 392–407).
- The shapes produced by `arange` and padding are cheap next to these full-history copies.
- The expert loop reads host counts, and greedy argmax produces a host integer. Both force a synchronization point on every token.

## Ranking

1. **Attribute the time by phase and by position before changing anything.** Argmax already synchronizes on every token, so per-token wall time can be recorded with no added synchronization. Record prefill, decode, render and publish separately.
2. **Keep FP32 key, value and index-key mirrors that grow by append only.** BF16 converts to FP32 exactly, so the values would be identical. This is the value-exact part of S2. The live state stays owned by the per-call cache. Ordering must be kept because line 517 writes to the cache before scoring.
3. **Reuse completed block summaries** under the WP-0065 refresh rule.
4. **Cache shape and rank setup on the issuing thread.** Fold this into item 2.
5. **Batch the chosen experts during decode (S1b).** Retest this only under an exact-ID gate on pages 21 and 37.

**Park** S0 (no saving), S3 and S1a (both slower), S1c (it changed the page-21 ID) and CPU helper threads. The helpers have no proven independent operand. The fitted checkpoint and the extra decode pass are quality questions and should be decided separately from speed.

## Smallest first test

Take one resident read of the dense page and plot each token's time against its position p (279–641).
- If time rises clearly with p, the full-history work is on the critical path, and items 2 and 3 lead.
- If time stays flat, host synchronization and kernel launch overhead dominate, and S1b moves to first place.

## Serious competitor

**S1b first.** On Windows it saved 12.44 s, which is the largest recorded saving. It also broke a field ID. A Linux S1b test with a hard stop on any ID change would compete directly with items 2 and 3.

## Stop or reversal

- Stop any candidate whose ID stream, page text or guard counts differ from the WP-0067 comparator.
- Reverse items 2 and 3 if the position slope is too small to matter.
- Value-exact inputs do not guarantee bit-identical matmul. A change in strides or kernel choice could alter the reduction order.

## Missing ideas

- The decode attention named "sparse" costs as much as dense attention. This was not on either list.
- The WP-0067 timings do not yet separate render and publish costs.

## Gaps

- I did not check whether the WP-0067 receipts already contain phase clocks.
- I did not inspect the expert-loop source beyond WP-0065's description of it.
- No performance, accuracy or bit-exactness claim is made.

## Handoff

Return to eld-coordinator for publication on research/wp-0068-runtime and for cross-review 006.