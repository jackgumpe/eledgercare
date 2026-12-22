# WP-0075/003 Linux selector invariants and timing limits

- Path: `docs/agent-reports/eld-math-reviewer/WP-0075/003_2026-12-22_research_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0075/003
- Category: research
- Author: `eld-math-reviewer`
- Route: requested `gemini-4-neon-xhigh` (`xhigh`) via Antigravity CLI, exposed as Gemini Neon (extra high requested, exact backend unexposed)
- Session: auto-assigned (`9aa17229-db5b-40ff-a9e6-d9b9aebc9a8b`), recorded by chair
- UTC: 2026-12-22T04:35:59Z
- Branch: `jackgumpe/eledgercare`, `research/wp-0075-evidence`
- Base: `6430b450c055c53b38a5c8183519c29321bcfb2b`
- Deliverable: inline report only, chair publishes verbatim, receipt pending
- Status: ready-for-review
- Next owner: `eld-coordinator`

## Result and proposed order

Test outer-boundary timing before changing weighting, deferring history preallocation to longer prefixes. Run one paired comparison on three-page `boundary` with reuse active and unchanged math, bracketing full router query/key preparation (`_dash_indexer_rope` plus `_router_qk`) against `_infer_route_select` with and without inner selection hooks. The alternative is testing exact no-grad, no-sort, cached-index top-M 1.5-entmax directly end to end. Stop once paired outer boundaries separate those spans or show a tie. Reverse toward exact weighting cleanup if selection still beats full query/key preparation cleanly above paired drift and hook cost.

## Weighting and candidate invariants

By algorithm alone, `x.topk(M)` yields finite descending `v_1>=...>=v_M`, making `_Entmax15.apply`, `X.max`, `torch.sort` and per-call `arange` redundant. Keeping the same prefix sums on `z_j=(v_j-v_1)/2` remains FP32-exact.

Two shortcuts fail by algorithm and example. First, slicing `M=16` to `K=12` before 1.5-entmax changes `bias` whenever support exceeds 12. With `p_j=[z_j-tau*]_+^2` and `-1<=tau*<0`, gaps `v_1-v_j>=2` get zero mass, and mean-centering `log(p_j)` cannot cancel a `tau*` shift like softmax cancels its normalizer. On 16 valid scaled scores `(1,0,...,0)` (`sigma=1`, `floor=1e-4`), `M=16` gives `tau*=-11/16`, `p_1=121/256`, `p_2=9/256` and `bias_1=2.3820`, while `K=12` gives `tau*=-(11+sqrt(37))/24` and `bias_1=2.2224`, narrowing the leader-runner gap by `0.1741`. WP-0074 pages expose at most 10 image blocks, hiding this until denser or fallback cases like `cutoff.json` (17 eligible). Second, `_block_scores_infer` clamps to `[-1e4,1e4]` before scaling by `sqrt(128)`, so valid scores `<=-883.88` reach `_ENTMAX_NEG=-1e4` and lose precedence to masked blocks.

## Timing limits and risk

WP-0074 timings do not prove a selection lead. In `summary.json`, `selection` (`130.7-142.9 ms`) leads `projection_norm` (`68.1-71.0 ms`) only because router preparation was split across `index_setup`, `projection_norm` and `index_rotation`. Combined they take `132.7-138.5 ms`, tying `selection` (`-2.5` to `+4.5 ms`) and exceeding it in 3/6 profiles, while `weighting` (`69.5-77.0 ms`) leads `projection_norm` by `1.4-6.0 ms` inside every shift (`20.7-83.9 ms`). Unpaired bookend `D` runs mix hook cost with `73.8 ms` control drift (`boundary` light `B` slot 36, `798.7 ms`, exceeded `D1`, `796.6 ms`), and `selection` fires four line hooks per layer versus one for `projection_norm`. Because unsynchronized host clocks risk cross-span GPU stall bleed, any patch still needs hook-free paired end-to-end checks.

## Sources, checks and gaps

Supplied readings covered routing docs, WP-0075 assignment/brief, WP-0074 `findings.md` and code excerpts. I directly inspected `summary.json`, WP-0074 `README.md`, `series.py`, `comparison.py`, `report.py`, `check.py`, `inputs.py`, `cutoff.json`, `hf-modeling_deepseekv2.py.txt` and `hf-dash_attention.py.txt`, and ran `git status --short --branch` (clean), `git rev-parse HEAD` (`6430b450c055c53b38a5c8183519c29321bcfb2b`) and `date -u`. No Python, timing, GPU, write or delegation ran. `002_2026-12-22_review_eld-math-reviewer.md` is absent in this sparse clone.
