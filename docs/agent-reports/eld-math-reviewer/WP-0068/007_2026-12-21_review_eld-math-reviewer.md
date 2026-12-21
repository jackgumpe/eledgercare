# WP-0068 / 007 | Evidence review and priority vote

- Path `docs/agent-reports/eld-math-reviewer/WP-0068/007_2026-12-21_review_eld-math-reviewer.md`, reservation `INDEX.md` WP-0068/007
- Category `review`, author `eld-math-reviewer`, status `ready-for-review`, next owner `eld-coordinator`
- Route Gemini 4 Neon, requested effort `xhigh` only (metering unexposed), Antigravity CLI `8817433f-f808-4ecd-940e-9c73f3e77e15`, session recorded by chair
- UTC `2026-12-21T22:39:05Z`, `jackgumpe/eledgercare` `research/wp-0068-evidence`, clean base/deliverable `627200888f4f3e6f5cb86ac69c84fe5ba1a2603c`
- Prior `WP-0068/003`, reviewed `docs/research/WP-0068/README.md`, `checks.md`, chair opening, `WP-0068/001`–`004`, report-only verbatim return, receipt pending

## Vote

**AGREE 627200888f4f3e6f5cb86ac69c84fe5ba1a2603c** on the whole ordered queue, reordering rules, and stop rules. Priority vote only, no technical acceptance, release, or model test.

## Evidence checks

**Two-clock check.** Hand arithmetic on `time-1..6.json` and `raw-1..6.json` reproduces medians of `17.708815 s` total (`106.246820 s` sum), `0.140881 s` to first selection, and `17.428965 s` after (`104.538894 s` sum, `98.3925%` of total, phase 1 `99.5771%`). `stock.py`, `observer.py`, and `hf-modeling_unlimitedocr.py.txt` confirm inner wall `time.time()` after image transfer versus outer `monotonic_ns()`, leaving ~67 ms of pre-loop/observer work in phase 1 and settling Fable's half-time decode rule.

**Span of 3.04%.** `(18.012022 - 17.473338) / 17.708815` equals `3.0419%` (`0.539 s`). Dropping 3.04% as a minimum-gain gate is sound because unpaired spread can hide smaller real paired gains once drift cancels, while noisy raw gains above 3.04% can still cross zero. A positive lower uncertainty bound on paired net contrast is right.

**Slope and Windows counterexamples.** Per-token slope (Opus, Fable) is non-identifiable. Rising time can reflect drift (WP-0067 varied 3.04% across identical reads) or late n-gram scans, while flat time cannot exclude history rebuilds because `idx_k` stays under 329 KB (`nblk <= 21`, `S = 280..642`) and can be launch-bound at flat per-step cost. Windows timing fails given one read per switch per window, a `20.36 s` interaction swing (single-switch sum `-9.42 s` vs combined `+10.94 s`), bundled S2 edits, and S1b page-21 failure.

**Storage versus summaries.** `hf-config.json.txt` has 10 query and 10 KV heads, so `_llama_repeat_kv` never runs, weakening Opus's storage-first claim. Summary reuse at item 2 cuts ~20 ops per layer-step in `_block_scores_infer` while preserving `DynamicCache` and `_dash_idx_k` strides. Preallocated FP32 KV mirrors add VRAM and non-contiguous strides that can alter matmul order. Storage at item 3 and expert dispatch at item 4 (`hf-_sparse_base_impl.py.txt` runs `tokens_per_expert.cpu().numpy()` per MoE layer-step) is a clean tie-break since step 1 promotes whichever wait dominates.

## View changes and optional notes

I dropped my `003` cutoff requiring gains above 3.04%, and kept measure-first attribution, parked arithmetic edits, repeatable Linux controls (`dense`, `19-21`, `37-39`), offline near-tie argmax checks, and separate truth scoring. Optional notes, not objections, are comparing full `Witness` versus tripwire-only hooks in step 1 and scoping step 2 parity to eligible summaries and post-mask scores rather than masked open-block columns.

## Checks and gaps

Supplied inline files covered routing, assignment, brief, WP-0067 summary, WP-0017 findings, five openings, `README.md`, and source excerpts. I ran `git rev-parse HEAD`, `git status --short --branch` (clean), and `date -u`, read `checks.md`, `time-1..6.json`, `raw-1..6.json`, `output-1.json`, `stock.py`, `observer.py`, `WP-0065/README.md`, `switches.py` (400-525), `hf-modeling_unlimitedocr.py.txt` (1120-1160), and `hf-_sparse_base_impl.py.txt` (751-824), and checked arithmetic by hand. Zero denials, no writes, no code or GPU runs.
