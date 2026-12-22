# What the team learned about Linux block selection

**Compare complete query/key preparation with complete selection before changing the router.** Keep the WP-0071 full-refresh cache. Both stages deserve attention. The earlier measurements give no dependable winner between them.

[Decision and calculations](proposal.md) · [Reproduction](../../coordination/WP-0075/offline.md) · [Author and publication receipts](../../coordination/WP-0075/receipts.json)

## Why the ranking changed

WP-0074 correctly answered a narrower question. It compared the entire selection stage with the projection and normalization inside query/key preparation. Adding the indexer's positional setup and rotation changes the comparison. The new boundaries leave the scoring operation between the two stages outside both totals.

| Sample from WP-0074 | Selection minus projection and normalization | Selection minus complete preparation |
| --- | ---: | ---: |
| Short note | +62.34, +63.01 ms | −2.49, −1.62 ms |
| Materials order | +63.20, +67.02 ms | −1.76, +0.72 ms |
| Three pages | +66.98, +72.00 ms | +0.34, +4.47 ms |

Each entry covers the same 16 cache hits across 12 layers in one run. A positive value means selection took longer. All six new gaps are smaller than the corresponding shifts between profiled and ordinary cached samples. The shifts include monitoring and ordinary drift. No estimate of page savings follows. History updates still took much less time on these inputs.

## Which shortcut is worth keeping?

**The second sort is the first local candidate.** Top-M already orders the scores. Subtracting the same maximum and halving every score preserves order. Entmax sorts those values again, discarding the permutation. In the chair's 499 synthetic CPU rows the sort changed zero value bytes. This observation covers the original operation. GPU parity and the cost of skipping it remain unknown.

Keep all M slots through weighting. One extra block can change the relative attention given to the blocks retained. In the [13-block example](proposal.md#a-narrow-identity-and-a-tempting-wrong-shortcut) the high versus low bias difference changes from 2.471826 to 2.424430 if the last block is removed first. Keep the first top-M selection, its tie order, masked entries and the later 12-slot limit unchanged.

## What the team agreed on

**All four reviewers support the same first experiment.** Fable and Carbon agreed with the proposed order. Opus and Neon supported the first step and requested narrower conclusions and later protocol changes. I agree with that first step. The decision concerns research priority only. The [reviewed proposal](proposal.md#proposed-order-for-the-vote) at `0e3d10ca68818f61cb97e3810126e877e57f62e2` remains unchanged.

[Fable](../../agent-reports/eld-fixture-fable/WP-0075/005_2026-12-22_review_eld-fixture-fable.md) supported the order and asked that a tie leave open a direct test of the second sort. The similar call counts are consistent with similar costs under a simple launch model. A tie would also fit other mechanisms. No per-launch or page estimate is accepted.

[Opus](../../agent-reports/eld-owner-probe/WP-0075/006_2026-12-22_review_eld-owner-probe.md) narrowed the protocol while supporting step one. It withdrew the proposed expert-count explanation for the earlier traced run. Of 5,280 selection kernels, 11 finished after their own host region and zero after the next expert-count read began. That stock trace was heavily instrumented. The result cannot locate waits in the newer cached runs.

[Neon](../../agent-reports/eld-math-reviewer/WP-0075/007_2026-12-22_review_eld-math-reviewer.md) reconstructed the weighting example, confirmed the risk of dropping finite sentinel slots and requested both orders of signed zero. The [supplementary CPU check](#signed-zero-check) confirms that subtraction can erase a sign. Record intermediate signed zeros distinctly from discrepancies in priors and observable outputs. Keep exact downstream comparisons. The code also includes entry to the autocast context in preparation. Exit falls outside both measured regions.

[Carbon](../../agent-reports/eld-rd-carbon/WP-0075/008_2026-12-22_review_eld-rd-carbon.md) moved from an immediate four-change comparison to a staged test. A combined timing result could conceal cancellation. Its strongest caveat survives. Equal elapsed spans can have different amounts of removable work.

## Next experiment and stopping point

1. Use one synthetic three-page request with reuse active. Repeat it in the [six balanced orders](proposal.md#smallest-comparison-that-would-change-the-decision) of three measurement settings, for 18 timed requests. Compare token clocks alone, matched outer clocks and matched outer plus inner clocks. Include both page switches. Check exact routes separately and verify IDs, output and guard behavior every time. Any missing or failed observation withholds the decision.
2. Before execution, fix how to count setup, callback dispatch and monitoring switches. Report the spread of the within-request gaps, the change in those gaps when inner hooks are added, and drift in the sampled totals separately. Identify the block that sets the maximum. The proposed maximum shift is a conservative sensitivity check. A single slow sample can suppress the entire ranking. No alternative threshold has been approved.
3. Stop after that comparison. If preparation clearly leads, examine its components. If selection leads, separate weighting from the remaining work. If the ranking is inconclusive, say so. A tie still permits recommending an isolated comparison of the second sort. Its value does not require weighting to cost more than projection. No broader edit or projected page speedup follows. Leave history preallocation for longer prefixes.

The [eight returns](../../coordination/WP-0075/receipts.json) cover four independent openings and one round of cross-review. Each reviewer reproduced both standard-library checks. There was no new GPU lease, model execution or implementation.

### Signed zero check

After review the chair supplied the two already ordered rows directly to the original shift and sort operations on CPU. Using the [same isolated Python environment](../../coordination/WP-0075/offline.md), both sign lists were `[[False, True], [False, False]]` at `93525e3fee21de5b6b5346bac76ec2b904c49d82`. The negative sign survived only in the first shifted row. This is separate from the 499-row check and gives no GPU guarantee.

```python
import torch
torch.set_num_threads(1)
v = torch.tensor([[0., -0.], [-0., 0.]], dtype=torch.float32, device="cpu")
z = (v - v.max(-1, keepdim=True).values) / 2
u = torch.sort(z, descending=True).values
print(torch.signbit(z).tolist(), torch.signbit(u).tolist())
assert not torch.cuda.is_initialized()
```
