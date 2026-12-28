# Can two device choices share one host read?

**Test the checked host position first.** WP-0101 prediction lost five of six timed pairs. Removing 25 redundant position reads per attempt could preserve all callbacks. A combined choice read could save one host dependency per hit, but it delays the first visible choice until both vocabulary projections finish. It also projects every discarded branch.

## Compute two answers, publish one at a time

At zero-based choice t, let x be the t emitted IDs and d the nonterminal guess from the last up to 1,024. The [transaction](../WP-0100/transaction.py) already produces two hidden rows. State C₁ consumes the pending final ID of x. State C₂ also consumes d. Each includes its cache, masks, rotary coordinates and summaries. Today the [wrapper](../WP-0101/probe.py) installs C₂ only on the next native input matching d. The second vocabulary projection runs only then.

Keep both projections at singleton width. Let G(prefix,row) apply the vocabulary head, repeat mask, page guard and first-maximum selection in order. Compute

    a = G(x, row₁)        b = G(x followed by d, row₂).

Compute b privately using a copy of the guard state after scanning x. Keep raw scores intact. Read two device integers together. The CPU records a first, even on EOS. EOS ends without append, put or second choice. Otherwise append a and call the streamer once. On mismatch discard C₂ and b and resume with a pending. On equality install C₂ when the wrapper consumes a. Replay the second guard callbacks against the now committed history, then publish b under the same rules.

This preserves the serial prefix by induction if staging matches serial, callbacks preserve numerical inputs and rejected work stays invisible. On a hit x followed by d is exactly the next prefix. On a miss only C₁ survives. Fall back to singleton near either budget. A context cap stops after put, while the last permitted loop choice may still require consumption. If put raises, publish no second event and restore settings and end the stream once. A speculative fault that suppresses an otherwise valid first callback defeats equivalence.

The CPU still needs a before the [native choice clock](../WP-0086/chronology.py), stream and next branch selection. The [generator](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1204) currently converts each argmax to an integer. Verify the new observer and generator separately. Calling the wrapped second guard early would violate its history check.

## Same draft, wrong branch

In the [dense audit](../WP-0101/evidence/trial-6.json), 128828 lost to PAGE at 1919. At 1920 the same draft won. The marker count went from two to three, lifting EOS suppression. Matching by draft ID alone could install the rejected state. Bind results to request, start and parent state. At 2878 the same draft lost to EOS.

## Traffic and break-even

Count D post-prompt decisions through stop, S singles, B attempts, H hits and X = B − H discards per request. Each hit covers two decisions, so D = S + B + H. Packing reduces logical choice reads from D to S + B. Assuming 64-bit IDs, returned payload grows from 8D to 8(S + 2B) bytes, an extra 8X. Head evaluations rise by X. Attention work stays at D + X positions per layer. Wrapper ID and position checks remain.

| Window | Reads before → after | Additional heads | Extra payload |
| --- | ---: | ---: | ---: |
| Short | 210 → 173 | 36 | 288 bytes |
| Dense | 2,878 → 1,897 | 345 | 2,760 bytes |

Assume additive exposed costs in milliseconds. Let g be avoidable delay per hit, w extra projection, masking and payload cost per discard, and q other overhead per attempt including packing and callback replay. Predicted saving is Hg − Xw − Bq. Even with w = q = 0, closing the historical aggregate gaps alone needs 3,379.216 / (4 × 37) = 22.83 ms per short hit and 26,223.947 / (2 × 981) = 13.37 ms per dense hit. These are thresholds. No wait was measured.

## First discriminator

Keep the wrapper check p = 827 + t − 1. For row j in {0,1} require each layer length p + 1 + j. Challenge immutability with a deliberate mutation. Then compare host positions against unchanged prediction and serial with [the same startup, audits and six pairs](../../coordination/WP-0101/plan.md). Unproven immutability blocks this change. A failed serial control is inconclusive. Any mismatch blocks the candidate. Any slower complete pair against original prediction defeats expansion. If flat, measure exposed choice delays next. Under the model, delays below the residual break-even threshold cannot close the gap even with free packing.

[Counts and clocks](../../coordination/WP-0101/summary.json) at `912ab785db1065c8486a813d9343b809f692739f`. Offline proposal only.
