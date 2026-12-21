# WP-0068 / 003 | Evidence-led native Linux research order

- Path `docs/agent-reports/eld-math-reviewer/WP-0068/003_2026-12-21_research_eld-math-reviewer.md`, reservation `INDEX.md` WP-0068 / 003
- Category `research`, author `eld-math-reviewer`, status `ready-for-review`, next owner `eld-coordinator`
- Route Gemini 4 Neon, requested effort `xhigh`, Antigravity CLI (actual metering and session recorded by chair)
- UTC `2026-12-21T22:31:41Z`, `jackgumpe/eledgercare` on `research/wp-0068-evidence`, inspected base `d50abe5e3ae4c245f9b7e84b6ab919771bcb784b`
- Changes report only, verbatim chair publication, receipt pending

## Priority order and intersections

1. **Attribute the Linux critical path first.** WP-0067 `time-1..6.json` and `stock.py` show rendering, parsing, and publication take 72.3–85.0 ms, under 0.5% of the 17.709 s median. Over 99.5% sits inside `run_infer_multi`, mixing prefill, DASH, MoE dispatch, GPU wait, and `Witness` hooks. Even `thread_user_system_us` (over 99.8% wall) conflates host work with CUDA spin-wait. Ranking rewrites first repeats WP-0054's non-identifiability trap.
2. **Test exact geometry and summary reuse where both lists overlap.** Linux shape and block-summary reuse duplicate safe pieces inside Windows S2 (`_blk_arange`, append-only FP32 index keys, completed `head_cls` `k_bar` summaries). Keep live masking, native main K/V, and stock arithmetic. Naive candidate caching fails at block boundaries and markers (WP-0065).
3. **Gate preallocated main K/V and FP32 cast storage on step 1.** Build them only if copy or cast cost dominates on Linux, checking head strides and VRAM.
4. **Defer CPU prepare-ahead.** Per WP-0064 and WP-0065, off-critical-path work saves nothing, and spin-wait or queue reordering can regress latency.
5. **Park risky arithmetic and quality edits.** Park S1a (lost 14.41 s alone, one prefill vs 363 decodes), S1c (slower, broke page 21), gathered S2 attention (slower, broke page 21, removal fixed page 37), S0, S3, fitted checkpoint (WP-0049), and repeat passes (WP-0050). Keep WP-0051 extraction fixes separate.

## Competing choice, test, stop rules, missing idea

**Serious competing choice.** Try isolated S1b (batched decode experts) first. It alone saved time on Windows (+12.44 s), and Linux's 17.7 s median already halved Windows dense time, so MoE dispatch may dominate. Attribution stays first because S1b broke page 21 (`I08O1-388` to `108O1-388`) and no pair removal fixed it.

**Smallest first test.** Run a paired Linux dense breakdown comparing `Witness` off vs on and splitting prefill, DASH, MoE dispatch, and sync wait under exact token parity.

**Reversal and stop rules.** Promote an exact-arithmetic MoE dispatch check ahead of DASH reuse if step 1 shows MoE dominates with small observer overhead. Stop any candidate on multi-page ID regressions or if net paired savings fail to beat the 3.04% stock span with a positive lower bound.

**Missing idea.** Gate wins on multi-page fragile IDs and top-two logit margins. WP-0067 `output-1.json` already misreads `truth.json` on the high-pressure seal (`I0-701` vs `10-7O1`), proving dense stock parity guarantees neither truth nor near-tie safety.

## Checks and gaps

Supplied inline readings covered routing, WP-0068 assignment/brief, WP-0067 summary, and WP-0017 findings. Independently read `WP-0065/README.md`, `WP-0067/{stock.py,paired_observer.py}`, `time-1..6.json`, `output-1.json`, `truth.json`, `hf-modeling_deepseekv2.py.txt` (lines 335–531), `switches.py`, `WP-0017/decision.json`, `Singleton-speed.typ`, and WP-0016/0049/0050/0051/0064/0067 records. Ran `git rev-parse HEAD`, `git status --short --branch` (clean), and `date -u`. Zero denials. No GPU runs, profiling, writes, or other openings.
