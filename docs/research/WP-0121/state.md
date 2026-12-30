# One retry can preserve a useful newline

When can [Fable's retry](../../agent-reports/eld-fixture-fable/WP-0120/007_2026-12-30_research_eld-fixture-fable.md) beat horizontal spacing? Both [wider failures](../WP-0120/choices.md) suggest the same alternative, two spaces. The distinction is what happens when newline works. Keep A as comparator and compare entire requests.

## A constructed separation

After `<BLOCK>text[55,` suppose the preferred single space is banned, native ` on` is impossible, and the first two certified survivors in descending score order are newline and two spaces. Let newline lead to `319,606,360]<FORK>Order` and a normal stop. Horizontal spacing chooses two spaces. Let that branch immediately start a new block. Retry preserves the valid box with no alarm. The horizontal branch abandons the open header. Reverse the two continuations and both policies recover the box. A third possibility is a restart on both branches. Retry then reproduces B's failure.

These are constructed conditional continuations in [state121.py](state121.py). Each symbol represents a token. The tiny checker recognizes this one box only. Its winner lists stand for ordered scores with ties resolved. Existing B eligibility, whole-fragment feasibility, budget and spelling checks are inputs under the [unchanged rules](../WP-0118/policy.md). Only certified open-field pieces, barriers and explicitly invalid fixtures enter the candidate tape. Opaque bytes, including `82` and `D9` in hex, stop the scan. No new byte proof applies.

## Single transaction

1. Run B normally. Arm only after an actual whitespace-only edit at the verified comma. On the very next decision the alarm requires the actual unforced, unbanned winner to be structural `<BLOCK>` in the unfinished header. Never infer it from the raw leader. Leave a valid page transition, EOS or any other winner alone. Never watch a second step.
2. On alarm find the next certified survivor on the **original** guarded vector. If absent or blocked by uncertainty or a control, finish the current B attempt with its original winner. No rebuild. Otherwise discard the provisional branch, rebuild from the original prompt and score the conflict again. Require exact agreement before choosing the second survivor.
3. Inspect its own next decision. A second restart in the open field discards that branch too. Rebuild again, reproduce B including the original follow decision, disable retry and finish. No third alternative. An invalid guard, empty support, cancellation or replay mismatch aborts the request with no output.

Each attempt creates an empty cache, replaying the prefix into history and page counters. Equality includes the ordered decision, bans and a tag representing exact scores. The toy assumes these fields determine all future state. Actual replay must reset image and prompt state, routing, attention cache, masks, counters, recorder and stop state, and check the regenerated prefix and score receipts. No truncation assumption. Keep discarded attempts in diagnostics. Withhold **all** streamed tokens and callbacks until normal finish. Only the final attempt can publish once. The two possible discards strictly advance the phase, bounding attempts by three. Given deterministic replay, the final B path after two alarms is identical by induction on the next decision. A matching winner alone cannot establish determinism.

## Decision work through the follow call

Let `t` be the zero-based generated conflict index. Count one scored decision per call, including the first score from prefill. Write `L=t+2` through the next decision. One discarded fresh attempt costs `L`. A reusable prefix through the conflict costs `L−1` once and each continuation costs one. Assume both cached strategies preserve a usable first continuation for fallback.

| Outcome | Fresh retry | Ideal cached retry | Eager cached pair |
| --- | ---: | ---: | ---: |
| No second candidate | L | L | L |
| First silent, second available | L | L | L+1 |
| First alarm, second silent | 2L | L+1 | L+1 |
| Both alarm | 3L | L+1 | L+1 |

At 196, fresh totals are 198, 396 or 594 calls. A cached retry that discards the first continuation but retains the conflict state needs `L+2` on two alarms. Thus the earlier cached comparison does not bound fresh replay. The table excludes later committed decisions, partial aborts, candidate scanning, cache copies and timing. Charge every actual call including failed attempts. Fresh replay needs one live decoder cache plus buffered output and replay evidence. Preserving both cached paths costs extra branch state.

Compare retry, horizontal and A per matched window through stop. Count every rejected page, missing or extra occurrence, placement failure, abort and discarded call. A successful newline lost to horizontal spacing separates the policies. An alarm one decision late or a silent wrong number defeats the one-step detector. No observed ordering of runtime or quality follows here.

Inputs at `1f076650b07f840dc04aa58f9900c6b306db06e1`. Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0121/state121.py` at repository root.
