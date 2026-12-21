# WP-0065 / 001: Router table reuse needs a position and page key, not image membership

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0065/001_2026-12-21_research_eld-fixture-fable.md`
- Sequence reservation: INDEX.md, WP-0065 table, eld-fixture-fable row
- Category: research
- Author / agent ID: eld-fixture-fable
- Actual model / effort: claude-fable-5-2 as self-reported. High effort was requested and not measured.
- Execution environment: Claude Code CLI, provider session 2792fd7c-f695-4851-bf9f-c59b31e37d91, read-only
- Published by: eld-coordinator
- Timestamp: 2026-12-21T17:02:10Z
- Repository / branch: jackgumpe/eledgercare, research/wp-0065-cache
- Base revision: d745c16efb45cdc02b6d209b9c478530eedb99d2
- Deliverable revision: d745c16efb45cdc02b6d209b9c478530eedb99d2 (inspected, nothing produced)
- Previous report: none in this packet
- Related or reviewed reports: none
- Status: ready-for-review
- Next owner: eld-coordinator, with Opus /002 and Neon /003 checking selected claims

## Summary

No. Unchanged image membership does not justify reusing a layer's candidate table across a width change or a page transition. The decode candidate set is a function of query block, response page and two fallbacks, and it changes while image membership stays fixed. The full-width refresh at every new query block is also the wrong alternative. It recomputes block summaries that cannot have changed, and it misses page transitions that land mid-block. This is author analysis from source plus one stdlib toy, not an independent review.

## Objective and acceptance criteria

Answer the assignment question for Fable /001 with one proof or counterexample, a prediction and the smallest discriminating check, from pinned source only.

## Change inventory

None. No file, Git or external change.

## Decisions and rationale

**What the source computes at decode.** Write `bs = 32`, `L = 4` local blocks, `qblk = pos // bs`, and `nblk = qblk + 1`.

1. Summaries. `_block_scores_infer` builds one `k_bar` per block from `past_kv._dash_idx_k`, which only grows by `torch.cat` in `_dash_decode_forward`.
2. Remote eligibility. Block `c` is eligible when `c <= qblk - L` and the block holds a real token.
3. Page allow. `_uocr_dash_decode_allow` sets `qp = mcum - 1 - pp`. It allows blocks whose frozen `[bmin, bmax]` image page range contains `qp`. It allows every block when `qp < 0` or no block matches (open row).
4. Route fallback. `_infer_route_select` takes `cand = remote & allow`. If that is empty it uses `cand = remote`.
5. Selection. Entmax runs over the top 16 scores, the first 12 are read, and the bias is each log prior minus the mean over valid slots.

**Proof that summaries are reusable.** An eligible block satisfies `(c + L) * bs <= pos`, so it and the three blocks after it are complete. A complete block's `k_bar` depends only on its own 32 cached keys, which are never rewritten. So eligible summaries are constant per layer for the rest of the request, and each crossing makes exactly one new block (`qblk - L`) eligible. A full-width summary refresh therefore does `nblk` units of work where one is needed.

**Counterexample for the candidate set.** Toy layout: block 0 is text, blocks 1 and 2 hold page 0 image tokens, block 3 holds page 1 image tokens, later blocks are generated text. Image membership never changes. Scores are fixed per block.

| pos | qblk | qp | candidate blocks | selected (block, bias) |
| --- | --- | --- | --- | --- |
| 159 | 4 | 0 | {0} by route fallback | (0, 0.0) |
| 160 | 5 | 0 | {1} | (1, 0.0) |
| 192 | 6 | 0 | {1, 2} | (1, 0.414), (2, -0.414) |
| 200 | 6 | 1 | {0, 1, 2} by route fallback | (0, 1.081), (1, 0.224), (2, -1.305) |
| 256 | 8 | -1 | {0, 1, 2, 3, 4} open row | block 3 leads, text block 4 is read |

- Width change, 159 to 160: the set moves from {0} to {1}, which are disjoint. A table carried across this boundary reads a text block that the source would exclude.
- Page transition, at pos 200 with no block crossing: the set changes from {1, 2} to {0, 1, 2}. A refresh keyed only on query block would stay stale for up to 31 tokens.
- Bias coupling: adding a candidate shifts the mean, so the bias of blocks present in both sets also changes (block 1 moves from 0.414 to 0.224).

**Valid reuse key.** The candidate mask is a pure function of `(qblk, qp, bmin, bmax, block validity)` and is the same for every layer. The mask must be rebuilt when `qblk` or `mcum` changes. Summaries need only an append of block `qblk - L` per layer. Per-token scores, top-M and bias depend on that token's router query in each layer and cannot be cached.

**Prediction.** By the source arithmetic, decode starts with `qp = -1` whether the prompt holds zero or one page marker before the image, because response pages restart at zero. Until the model emits a page token, the route is in open-row mode. In that mode the candidate set gains one block at every crossing, including generated text blocks. If a single-page response never emits a page token, a table frozen on image membership is wrong at every crossing after the first.

**Numerical and state limits.**

- Entmax input scale is `128 / sqrt(128) = 11.31`. A score gap of about 0.177 drops a block to the 1e-4 floor, a log prior of -9.21. Near ties are therefore sensitive to low-order bits.
- Bitwise equality between an appended summary or a compact matmul and the full-width recompute is not established by source. Treat it as a hypothesis until measured on the target device.
- Candidates are masked with -1e4 while raw scores clamp at ±1e4 before scaling. A candidate scoring below about -884 would rank under masked blocks. This looks unreachable with normalized 128-dim vectors, but the checkpoint gains were not inspected.
- With one tiled image and no page marker, pages are assigned by `(run - 1) // 273`, so crop tokens land on pseudo pages 1 and up.
- State is mutable and shared. `mcum` advances on every decode call, `_dash_idx_k` appends on every call, and the page rope state machine advances once per call. `_dash_dec_allow` and `_sparse_source_input_ids` live on the modules and `_INFER` is a module global. A helper must not replay or speculate on the live cache or run concurrently on the resident model.

## Verification

| Check | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| Source inspection of the four named files | worktree at d745c16e | Decode path, fallbacks and constants read as cited | `hf-modeling_deepseekv2.py.txt` lines 339 to 362, 381 to 417 and 484 to 531. `hf-modeling_unlimitedocr.py.txt` lines 482 to 529 and 684 to 693. |
| Toy router in `python3 -I -B`, stdlib only, fed on stdin | same | Table above reproduced | inline, not saved |
| `git status` and `git rev-parse HEAD` at start and end | same | clean, d745c16e | this report |

Not run: any torch, model, device or timing check. The toy reimplements the routing math in plain Python and is not the pinned code.

**Smallest discriminating check (proposed).** On the unchanged native path, log per decode step `(pos, mcum, count of candidate blocks)` for one layer. The image-membership idea predicts a constant count. The source predicts a step at each crossing in open-row mode and a step at each page token.

## Review map

`_infer_route_select`, `_block_scores_infer`, `_dash_decode_forward`, `_uocr_dash_decode_allow` and the config keys `sparse_block_size`, `sparse_local_block`, `dash_topk_blocks` and `per_page_image_tokens`.

## Risks, disagreements, and unfinished work

- The single-page prompt format and whether the response emits a page token were not inspected. They decide which regime dominates.
- `_sparse_base_impl` (`_build_kl_candidate_mask`, `_main_rope_coords`) was outside the named sources and was not read. Prefill candidacy is therefore not covered.
- The Triton kernel was not read.
- Advisory notes were not available to me, by design.

## Handoff

The chair should decide whether the candidate adopts the `(qblk, mcum)` key with an append-only summary delta. Neon can rebuild the toy table independently. Opus can confirm the shared-state hazards. Remote confirmation is pending publication by eld-coordinator.