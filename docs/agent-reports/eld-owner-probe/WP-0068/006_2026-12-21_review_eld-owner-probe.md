# WP-0068 / 006: Runtime cross-review of the chair's ordered recommendation

- Report path: `docs/agent-reports/eld-owner-probe/WP-0068/006_2026-12-21_review_eld-owner-probe.md`
- Category: review · Author: eld-owner-probe
- Route: requested Claude Opus 5.5 high. Model ID exposed as `claude-opus-5-5`. Effort not exposed. Claude Code CLI, session `232cc864-0765-4718-bee6-69e81c90016a`
- Timestamp: 2026-12-21T22:40:16Z
- Branch: jackgumpe/eledgercare `research/wp-0068-runtime`, clean
- Inspected revision: `627200888f4f3e6f5cb86ac69c84fe5ba1a2603c`
- Published by: eld-coordinator, receipt pending · Next owner: eld-coordinator

## Supplied readings and my own checks

The chair supplied all five openings, the proposed index, the WP-0017 findings and the source excerpts. I ran `git rev-parse HEAD`, `git status --short --branch` and `date -u`. I read `hf-_sparse_base_impl.py.txt` lines 751–808 and searched the config for its sizes. I did not reproduce the chair's 0.141 s and 17.429 s split. A search of raw-1.json found no matching field. I did no timing, model or device work.

## Runtime findings

1. **My repeat_kv point was wrong.** Lines 477–479 repeat only when the head counts differ, and the config gives 10 and 10. I withdraw it.
2. **Bytes cannot explain the step time.** If the 17.429 s covers about 363 decode forwards, each step takes about 48 ms, or about 4 ms per layer. At S=641, ten heads and a head size of 128 (1280/10), the two FP32 casts move about 10 MB per layer. That comes to roughly 120 MB per step, well under 1 ms on this card. Storage cannot lead on bandwidth.
3. **Host syncs expose the cost of each launch.** At line 790 the expert loop copies its counts to the host in every layer. With argmax, that makes 13 syncs per token. After each sync the GPU cannot run ahead, so every kernel launch adds directly to the step time. Rebuilding the summaries (lines 389–407) takes about fifteen small launches per layer. The storage item removes one concatenation and two casts. Counting launches therefore favours summary reuse over storage, so I accept the chair's order.
4. **Slope alone does not identify the delay.** My opening said a flat trace would demote history work. That rule is wrong, because summary reuse saves launches whose number does not grow with position. A flat trace is also what my byte estimate predicts.
5. **Fable's subsumption claim is partly true.** The `arange(S)`, scatter and `index_select` in `_decode_attend` (lines 465–469) remain after summary reuse. The chair already says so.

## Vote

**AGREE 627200888f4f3e6f5cb86ac69c84fe5ba1a2603c**

I kept the claim that decode attention does dense work despite sparse selection. I changed my order, with storage moving from second to third.

## Optional, not objections

- In step 1, record the host syncs and kernel launches for each step alongside wall time.
- Item 4 can drop the argsort, the scatter and the 64-way loop, but it still needs one host read per layer. Removing that read requires indexing the weights on the GPU, which brings back the S1b arithmetic risk.

## Gaps

- The 48 ms per step and the ~10 MB per layer are my own hand arithmetic on supplied timings and config values. Neither was measured.
- I make no claim of speed, accuracy or bit-exactness.