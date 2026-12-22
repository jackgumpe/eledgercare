# WP-0075 / 002: Runtime opening on Linux block selection

- Report path: `docs/agent-reports/eld-owner-probe/WP-0075/002_2026-12-22_research_eld-owner-probe.md`
- Reservation: INDEX.md WP-0075 row 002
- Category: research
- Author: eld-owner-probe
- Route: Claude Code, model `claude-opus-5-5`, effort high requested but not exposed. Session `9a4aed8a-f68e-45ff-a2e1-ae79d29a638c`
- Timestamp: 2026-12-22T04:35:44Z
- Branch: `research/wp-0075-runtime`, worktree w075-claude
- Base revision: `6430b450c055c53b38a5c8183519c29321bcfb2b` (clean, verified)
- Status: ready-for-review
- Next owner: eld-coordinator

## Summary

I think the selection lead mostly measures how many small GPU operations the host issues. It probably does not measure the device cost of the weighting arithmetic. My recommendation is to settle what the clocks capture before changing the weighting.

## Inputs and operations

The dispatch supplied the readings. I ran `git rev-parse HEAD`, `git status --short --branch` and `date -u`. I read `hf-modeling_deepseekv2.py.txt` lines 318–531, `hf-_sparse_base_impl.py.txt` lines 762–790 and WP-0074 README lines 30–41. I ran no timing, tensor check, model or GPU work.

## Findings

1. **The host clocks see only issue time for selection.** Lines 339–362 and entmax (`hf-dash_attention.py.txt` 790–800) never synchronize with the device. All parameters are Python floats or ints (lines 326–328), so `int(p[...])` does not wait for the GPU either. The non-parallel expert path reads `tokens_per_expert.cpu()` at `hf-_sparse_base_impl.py.txt:790`, which forces a wait in each mixture layer. GPU work queued by selection is therefore probably charged to expert dispatch. This conclusion comes from the code and still needs measurement.
2. **The weighting share matches the operation count.** By my approximate count, selection issues about 50 tensor operations per layer, and entmax issues about 27 of them. That is about 54%, and the recorded weighting share was 53.02–53.85%. The match supports the launch-count explanation but does not prove it.
3. **Some work is repeated.** `topk` already returns values in descending order, but entmax runs `max` and `sort` on them again. It also creates a new `arange` on every call. Removing the redundant max and sort should give identical values, even with ties. The router key history is copied by `torch.cat` in every layer at every step (line 516), so total copying grows with the square of sequence length.
4. **Data ownership is fragile.** The router keys live in an attribute added to `past_kv`, outside the cache's own update logic. `_dash_dec_allow` is per-request state stored on the shared layer module. Both assume one request at a time.
5. **Where a shortcut would first show a mismatch.** The selected blocks and their validity are fixed before entmax runs (lines 353–357). Any change to the weighting would therefore show up first in `bias` (line 361), then in the pre-cast attention output. Running entmax over only K entries instead of M gives the same result only if the support size is at most K. A uniform window does not reveal the difference, because both versions produce a centered bias of 0.

## Proposed order

1. **No GPU.** Count the operations in the selection and query/key regions from the pinned source, and check the redundant-sort argument on CPU.
2. **Measure with device events.** On the same three-page window with reuse active, record CUDA events at the selection and projection boundaries alongside the outer host clocks, with no added synchronization.
3. If device time for selection turns out small, target the number of launches across the whole router step. Leave the weighting math alone.
4. Test whether entmax can be truncated to K entries only after a support-size check.
5. Keep history for longer prefixes.

**What would reverse my first choice.** Device-event time for selection close to its host time, or a run path without the expert synchronization at line 790.

## Gaps

I did not read the WP-0071 summary cache source or `comparison.py`. The operation counts are approximate and depend on how the norm and RMS kernels are implemented. The attribution is inferred from source and has not been measured.

## Handoff

Coordinator publishes verbatim. Remote receipt pending. Review goes to the WP-0075 cross-reviewers.