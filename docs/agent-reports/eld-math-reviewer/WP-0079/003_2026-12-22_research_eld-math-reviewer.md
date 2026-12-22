# WP-0079 / 003 Independent evidence opening

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0079/003_2026-12-22_research_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0079 row `003`
- Category: research
- Author: eld-math-reviewer
- Route / effort: Antigravity CLI, Gemini 4 Neon, xhigh requested only (runtime identity not exposed)
- Session: `9eb56724-e50c-4645-8eb9-e8fd280b2614` (chair records session)
- Published by: eld-coordinator verbatim, receipt pending (sole change)
- Timestamp: 2026-12-22T18:27:18Z
- Branch: `jackgumpe/eledgercare`, `research/wp-0079-evidence`
- Base: `8eb38467a0f574e21244eeda8ee6b8e80deeb77b` (packet `41017ec05faed29cee993fcd5ab3fa50bbeded82`)
- Related: WP-0068, WP-0073, WP-0074 (`2e8fb16c`, `a0923330`), WP-0076, WP-0078
- Status: ready-for-review
- Next owner: eld-coordinator

## Ranking and evidence boundaries

For ordinary Linux lengths (1–3 pages, `S<=1,037`), test **question 4 (expert dispatch) before question 3 (history copies)**. Across six WP-0074 16-hit profiles, `expert_dispatch` (`sort_pack`, `count_read`, `dispatch`, `combine`, excluding `gate`, `expert_call`, `shared`) took 59.21–65.24 ms (7.78–7.93%), versus 9.19–9.97 ms (1.20–1.23%) for `history` (`main_history` plus `router_history` 3.32–3.57 ms) and 13.23–14.38 ms (1.73–1.75%) with `casts` (3.99–4.41 ms). That is 6.35–6.55× `history` and 4.45–4.55× history plus casts, and unprofiled 16-hit medians stayed flat as `S` tripled (`short` 740.3, `order` 735.1, `boundary` 738.7 ms).

Yet these data prove neither recoverable savings nor three-case separation. Post-hoc leads pass WP-0074's shift rule only on `short` (49.89 vs 27.57 ms), failing on `order` (50.49 vs 61.93 ms) and `boundary` (52.50 vs 83.88 ms). `expert_dispatch` also fires 1,760 hooks versus 384 for `history` (576 with `casts`), and WP-0076 showed hooks plus drift skew host spans.

## Invariant, counterexample, and long prefixes

At decode batch one and `ep_size==1`, `torch.topk` selects six distinct IDs and every `sorted_tokens` slice equals `x` bitwise. Skipping `cnts`, `argsort`, 64-slot scanning, and unsort scatter while calling selected experts in `topk_ids` order preserves exact inputs and sum order.

However, attention, history, casts, `gate`, and `sort_pack` run asynchronously until `tokens_per_expert.cpu().numpy()` (`count_read`) syncs the host in all 11 MoE layers. As a counterexample, if GPU copies and casts outrun host slack by 0.5 ms per layer, host clocks still bill launch cost to `history` and `casts` while charging that 0.5 ms wait to `count_read` in `expert_dispatch`. Cutting `sort_pack` can likewise shift wait into a six-ID host read.

At longer prefixes, `expert_dispatch` stays `O(1)`, while 12-layer read-write traffic grows as `12S` KiB (`router_history`), `120S` (`main_history`), and `180S` (`casts`), totaling `312S` KiB per token (~6.0 GiB at `S=20,000`). Long prefixes elevate main KV plus casts ahead of `router_history`, tenfold smaller and exposed to WP-0073 append overhead.

## Test, alternative, and stop

Run an order-balanced, unhooked test of exact single-token dispatch on `order` and `boundary`, holding full-refresh cache, Entmax, and parity fixed. Reverse priority if dispatch fails whole-request repeatability or `count_read` wait grows linearly with `S`. For long documents, test main KV preallocation or retained FP32 KV at `S>=8,000`. Stop dispatch on any parity miss or shifted wait, and stop history at ordinary lengths while step latency stays flat.

## Operations performed and gaps

Dispatch supplied routing docs, WP-0068, WP-0074 findings, and code excerpts. On clean `research/wp-0079-evidence` at `8eb38467a0f574e21244eeda8ee6b8e80deeb77b`, I ran `git status --short --branch`, `git rev-parse HEAD`, `date -u`, `python3 -I -B docs/research/WP-0074/check.py` (pass), and `python3 -I -B docs/research/WP-0074/report.py` (verified 301 files, `summary.json`), and read WP-0074 scripts, `summary.json`, `trace-35.json` excerpts, pinned sources, and WP-0073, WP-0076, and WP-0078 findings. No writes, `--torch-cpu`, GPU runs, lookups, or delegation ran. Host clocks leave GPU kernel times and long-prefix crossovers unmeasured.
