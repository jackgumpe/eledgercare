# Did the repetition mask displace the space before order 702?

Window 62 in [WP-0115](../../research/WP-0115/findings.md) recovered page 184 and left a malformed header on 186. The field text survived but the strict reader withheld all 22 orders there. The old and new page openings match for 71 tokens. The full window histories differ from index 864. Neither Stock's later space nor the experimental comma determines the missing score comparison.

## One observation, no additional exemption

Reproduce the **experimental** window 62 at `d07bea8b3cc7032ff5a02331a41d87d6788bea53`, including its synthetic pages 184–186, original 827-token prompt, native call settings and stop. Warm and check the unchanged WP-0098 device fixtures as before. Use the unmodified WP-0115 mechanism to pass the singleton whitelist for space 223 only at 864, with the original guard restored before that call. Compare all six earlier captured vectors at 864 and 865 and require one exception, full output byte identity, 2,888 generated IDs, 2,889 ordered calls to each guard and the same terminal witness. Keep the archived raw parser. The expected double comma is a negative page outcome and a required control for this matched observation.

Observe the actual native guard calls on page 186 at generated index 1995 (zero-based within this window). No change to decoding there. Record every float32 score before the repetition rule, after it, and after the page rule. Require three 129,280-element vectors with matching receipt hashes, finite input and the exact live prefix and page state. The callback copies tensors and has no timing interpretation.

## Discriminator

Write $x_{a:b}$ for generated IDs from $a$ up to but excluding $b$. A continuation $x_i$ is blocked at step $j$ when
$$
\max(0,j-1024)+34\le i<j,\qquad x_{i-34:i}=x_{j-34:j}.
$$
At $j=1995$ the only such $i$ is 1909 and $x_i=223$. The two instances of order 701 bridge pages 185 and 186. Three page markers have appeared, the last at 1924, and 70 IDs follow it. Thus the page rule leaves every score eligible, including end-of-sequence. Verify that only score 223 changes, to negative infinity, and that the next rule makes no changes.

Let $s_k$ be the original score in logit units at vocabulary index $k$. Greedy selection takes the smallest maximizing index. Let $M$ mask only 223 and $g$ be that selection rule. Require $g(M(s))=14$ (comma), the recorded emission. Since 14 wins among all other candidates and precedes 223, adding space back selects it exactly if
$$
\Delta=s_{223}-s_{14}>0.
$$
If comma scores 4 then a space score of 5 implies displacement. Scores of 3 or 4 retain comma. These controls assume all other scores are zero. See the [prior counterexample](../../research/WP-0115/causality.md). Report actual winners, runners-up, ties, gap and mask changes. A positive gap establishes a direct effect at this exact prefix only. A nonpositive gap refutes it here. Any invalid linkage, unavailable score or incomplete return is inconclusive. No estimate of document accuracy, counterfactual continuation or repair follows.

## Execution and disposition

Subject to the [assignment](assignment.md), require independent source review, byte-verified CPU inputs, GPU identity, idle ownership and exclusive lock. Startup at most 600 seconds, warm-up and one slot each at most 420 seconds, series 1,200 seconds, systemd watchdog 1,300 seconds, outer lease 1,800 seconds. Retain returned artifacts before rejecting output content. Integrity failures before native return can leave only partial evidence. Require supervisor and worker exit, free compute, lock reacquisition and postflight CPU comparisons. No automatic retry. If the diagnostic fails or the page remains rejected, the team should compare several solutions offline. This grants no authority to implement or test a replacement.
