# Why did the primary transfer check fail?

The [original test](README.md) stopped at the [copy census](../../coordination/WP-0088/primary-status.json). I assumed the inspection and delivery register would each upload 24 times in an eight-step window. The retained [delivery trace](evidence/trace-79.json) has 16 uploads. All 88 count reads and eight choice reads are present. We saw this before writing the supplement. **The primary result stays withheld.** Preserve its source at `5809cf08735555e3cb48a1280c45c840c155e790`, the [release](../../coordination/WP-0088/release.json) at `f7942fe07fb737c5ff4e24772536cf17cab47de6` and [sealed evidence](../../coordination/WP-0088/checks.json) at `b12d1fac29095bafff46ccd4a1b776743b4c50aa`. No further device calls.

## A content-dependent prediction

At the start of each interval j=194,…,201, token j has just been selected. The next guarded choice uses j+1 accepted tokens. Let M(j) count page markers through token j inclusive. On these 210-ID streams the cap 20,000 cannot bind and no fourth marker is present. The [native page guard](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L605) writes negative infinity to the stop logit exactly when M(j)<3. This follows directly from the last conditional after excluding the excess-marker and length branches. Reconstruct the native state from the empty prefix, advance it once per choice and verify that this equation holds over the window. Also run the pinned repetition function and require that it makes no writes here.

For these two fixed traces posit two 8-byte uploads for the next input and position, and one additional 4-byte upload for each such scalar guard write. For eight steps the expected upload count is

    16 + Σⱼ 1[M(j) < 3].

The [inspection](../WP-0083/evidence/output-20.json) has markers at 0,71,209, predicting 24. The [delivery register](evidence/output-79.json) has markers at 0,70,141, predicting 16. A third marker at 197 would predict 19 as only j=194,195,196 precede it. The count of writes follows from the code. Their correspondence to transfers is a testable hypothesis about this implementation. Transfer sizes and order cannot prove the identity of a source value. These two traces motivated the rule and provide no fresh validation of it.

## Checks and decision

The [offline supplement](recount.py) requires exactly the two uploads, eleven 512-byte expert-count reads, the predicted optional upload and an 8-byte token read, in order **at every step**. A missing or extra copy, a transfer crossing a choice boundary, or an unexplained guard rejects this account. Exercise counterexamples. First require the exact original failure, seals, stock outputs and resource return. Recheck the old trace with both readers and require equal results. Source comparisons restrict the changes in the three analysis functions to propagating the predicted count and replacing the fixed constant. The original software, all 80 slots, decisions, ordering and time boundaries stay unchanged. No timing threshold is relaxed.

Any recovered result is retrospective. Do not promote a faster schedule, infer a device-wide bottleneck or fit an adaptive policy from it. A fresh test could move the third marker into the middle of the measured interval and check the predicted transition. Review roles are bound in the [amendment](../../coordination/WP-0088/replay-assignment.md).

Run `python3 -I -B docs/research/WP-0088/recount.py --brief`. The unabridged output is the supplemental reconstruction. The original `report.py` intentionally fails at the count check.
