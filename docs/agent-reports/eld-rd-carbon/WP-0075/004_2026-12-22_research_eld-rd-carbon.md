# WP-0075/004 Experimental design for Linux block selection

- Path: `docs/agent-reports/eld-rd-carbon/WP-0075/004_2026-12-22_research_eld-rd-carbon.md` ([INDEX.md](../../../../INDEX.md#wp-0075--linux-block-selection-and-entmax-examination))
- Category: research
- Author: `eld-rd-carbon`
- Route: Gemini Carbon (High), Antigravity CLI, requested `gemini-4-carbon-high` effort `high` (unexposed), session `997bd71b-8306-4d99-8aa9-947fe82ebcbd`
- UTC: 2026-12-22T04:36:04Z
- Base: `jackgumpe/eledgercare` `research/wp-0075-transfer` (`/home/eledgercare/dev/eledgercare-worktrees/w075-carbon`), clean HEAD `6430b450c055c53b38a5c8183519c29321bcfb2b` (integration `cd2188e11407f5b05866d9636216b0ca4f15ae14`)
- Next owner: `eld-coordinator` (`ready-for-review`, inline report, receipt pending)

## Comparator, attribution, and profiling critique

[WP-0074](../../../research/WP-0074/findings.md) makes WP-0071 reuse (`B`), not stock (`A`), the baseline. Placing `D` at the unpaired ends of `DBAABABBABAABD` ([series.py](../../../research/WP-0074/series.py#L9)) against the six-run `B` median confounded drift with hook cost. On `boundary` ([summary.json](../../../coordination/WP-0074/summary.json#L1546-L1660)), `D1` (`796.63 ms`) beat adjacent `B1` (`798.66 ms`) by `2.04 ms`, while `D2` (`822.55 ms`) trailed `B6` (`743.27 ms`) during late drift. Re-timing unchanged math profiles hooks, not recoverable time.

In [report.py](../../../research/WP-0074/report.py#L125-L128), `selection` summed four tags (`130.7-142.9 ms`) while query/key prep counted only `projection_norm` (`68.1-71.0 ms`), omitting `index_setup` (`32.5-33.9 ms`) and `index_rotation` (`32.1-33.6 ms`). Full query/key prep (`132.7-138.5 ms`) ties `selection` (~17% each) across all profiles. Unsynchronized `monotonic_ns()` clocks host dispatch while GPU work drains at host reads like `count_read`. `Clock.line` ([comparison.py](../../../research/WP-0074/comparison.py#L113-L122)) also fired `401` `sys.monitoring` callbacks per token on every step, not just 16 sampled hits. Adjacent `D-B` gaps on `short` and `order` (`6.3-25.7 ms` over `6,416` marks) put `selection`'s three extra hooks at 1-2.5 ms, so grouping caused the 67 ms gap.

## Order, balanced test, and stop rule

1. **First test**. Test exact [`_infer_route_select`](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L339-L362) and [`_entmax15`](../../../../research/astra/sources/hf-dash_attention.py.txt#L772-L800) (`C`) against unhooked `B`, dropping `autograd.Function`, redundant `max`/`sort` on descending `topk(M)` output, and per-visit `arange`. With host shares tied, `weighting` plus `bias_validity` (`103-113 ms`) launches ~40 tiny ops on 16 scalars, while mandatory projections dominate query/key prep.
2. **Alternative and second step**. Trim query/key prep (triple `nan_to_num` and per-layer RoPE in [`_router_qk`](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L365-L378)). If re-attribution comes first, run four `BD/DB/BD/DB` pairs bracketing full query/key prep against `selection` with symmetric hooks active only on 16 sampled steps.
3. **Third**. Defer history preallocation (`1.2%`) to longer prefixes.

**Measurement and stop rule**. Run 15 slots in one worker on three-page `boundary` (1 warm-up, `B`/`C` full-visit and 17-block `cutoff` parity gates, 6 `BC/CB/CB/BC/BC/CB` pairs) with token and request clocks and zero inner hooks. Abort on any route, bias, mask, or SHA-256 mismatch. Advance `C` only on 6/6 post-first-token wins with median saving above `B`'s range. Stop Python selection edits if `C` saves <1% or misses 6/6 wins, proving GPU queueing masks those launches.

## Limits, reversal, and checks

Evidence covers one Linux GPU, one worker, short prefixes (`S<=1,037`, `<=10` eligible blocks/page), and host clocks. Windows is context only. Risks are GPU overlap hiding host cuts or FP32 tie shifts. Reverse first choice to query/key prep if CPU `cutoff` checks break parity without `sort`/`max`, op audits show larger removable RoPE/`nan_to_num` work in query/key prep, or step-gated outer timing puts `selection` below full query/key prep.

**Checks**. Supplied readings covered routing docs, `INDEX.md`, WP-0075 [assignment](../../../coordination/WP-0075/assignment.md) and [brief](../../../coordination/WP-0075/brief.md), WP-0074 `findings.md`, and pinned code (`2e8fb16c7afe6b18098795f01a5faf366394b68b`, `a092333063b0fa17f1c20f5612946ffcdabd52b0`, `0cbdc526b003bd87c4e9d524e3236246c9f9e445`). Locally I ran `git status --short --branch`, `git rev-parse HEAD`, `date -u`, and read WP-0074 [README.md](../../../research/WP-0074/README.md), `comparison.py`, `series.py`, `report.py`, [reuse.py](../../../research/WP-0074/reuse.py), `summary.json`, and `hf-modeling_deepseekv2.py.txt` (120-200, 335-531). Sparse checkout omitted `WP-0068/README.md` and prior reports. No writes, Python, or GPU runs occurred.
