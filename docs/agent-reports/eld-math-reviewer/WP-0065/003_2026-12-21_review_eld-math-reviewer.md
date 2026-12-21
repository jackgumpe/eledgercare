# WP-0065 / 003: Independent mathematical reconstruction and protocol review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0065/003_2026-12-21_review_eld-math-reviewer.md`
- Sequence reservation: INDEX.md, WP-0065 table, eld-math-reviewer row
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini Neon, requested route gemini-4-neon-xhigh, extra high effort requested only, applied effort not exposed
- Execution environment: Antigravity CLI, read-only, provider session auto-assigned and recorded by chair
- Published by: eld-coordinator
- Timestamp: 2026-12-21T17:05:04Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0065-math
- Base revision: e04ca920ad0536d7ce5eca00b447a78b91a68cb7 (worktree commit b47897bc74c2949b613920b83778f19ddd9276b9)
- Deliverable revision: b47897bc74c2949b613920b83778f19ddd9276b9 (inspected, no edits)
- Previous report: none in this packet
- Related or reviewed reports: `docs/research/WP-0065/README.md`, `docs/research/WP-0065/check.py`, WP-0065 / 001
- Status: accepted
- Next owner: eld-coordinator

## Summary

Accepted for preparing a separately gated unchanged native Linux reference only. This is an independent non-author review with no prior participation in WP-0065 design, checks, Fable /001, or advisory notes. Independent reconstruction from pinned source and the isolated CPU check confirm the routing, summary-reuse, page-transition, timing, and stock-series mathematics. No live work, installation, or production change is released.

## Objective and acceptance criteria

Reconstruct the mathematical claims, boundary counterexamples, and denominators in `docs/research/WP-0065/README.md`, `check.py`, and selected claims from WP-0065 / 001 against pinned source, execute the offline CPU witness, and judge acceptability for preparing a separately gated native Linux baseline.

## Change inventory

None. Clean read-only worktree at `b47897bc74c2949b613920b83778f19ddd9276b9` with no file, Git, or external changes.

## Decisions and rationale

**Geometry and summary reuse.** From `hf-config.json.txt` and `_block_scores_infer`, block size is 32, local blocks 4, top-K 12, index dimension 128, `dash_stage0` is `head_cls`, and `dash_image_only` is true. For consecutive decode position `p=32b+r` (`0<=r<=31`), key count is `S=p+1`, width `N=b+1`, pad `31-r`, and entmax rank `M=min(16,N)`. Remote blocks satisfy `c<=b-4`, empty through `p=127` and `{0..b-4}` for `b>=4`. The newest remote key is `32b-97=p-r-97<=p-97`, tight at `r=0` (`p=479` gives width 15 and last key 351, while `p=480` gives width 16 and last key 383). In `_decode_attend`, local window `(p-128,p]` overrides block bias on overlap, so key 383 is local at `p=480` (`383>352`) and non-local at `p=511` (`383<=383`) while `N` stays 16. Because remote blocks `c<=b-4` are complete and `idx_k` only appends, each remote summary `K_c` is invariant in real arithmetic within block `b` (and across later blocks as Fable proves). Retaining full-width refresh as comparator is prudent because GPU reduction order and shape parity remain unmeasured. With 32 identical unit rows in block 11 and zeros elsewhere, uniform `1/32` weights make `K_11` independent of `head_cls`, giving score 1 at `p=480` after masking at `p=479` and refuting sentinel extension.

**Candidate masks and Fable claims.** Source inspection of `_uocr_dash_decode_allow` and `_infer_route_select` confirms Fable's two counterexamples. Under fixed image blocks `{1,2}`, crossing `p=159` (`b=4`, remote `{0}`) to `p=160` (`b=5`, remote `{0,1}`) switches fallback candidates from `{0}` to `{1}` while cardinality stays 1. Fable's count-only check misses this disjoint swap, confirming the README rule to compare ordered mask and validity bits. Inside `b=6` (`N=7`, remote `{0,1,2}`), a mid-block `<PAGE>` transition from `p=199` (page 0, `{1,2}`) to `p=200` (page 1, `{3}`) triggers fallback from `{1,2}` to `{0,1,2}`, shifting entmax weights and mean-centered bias. Fable's numerical bounds hold: scale `128/sqrt(128)=8*sqrt(2)` drops a competing block to zero entmax probability at raw gap `2/(8*sqrt(2))=0.1768` (floor `ln(1e-4)=-9.210`), and clamped scores below `-1e4/(8*sqrt(2))=-883.88` rank under `_ENTMAX_NEG=-1e4`. Excluding Fable's bias table values is justified because underlying scores were omitted. Source also verifies that `mcum` is reassigned every decode call but increments only on `<PAGE>`, and `window-001.json` emits `<PAGE>` at index 0 so `qp=0` holds at `p=279`.

**Page transitions, timing, and stock rules.** In `_main_rope_coords`, ordinary tokens map `(g,t)` to `(g,t+1)` and `<PAGE>` maps to `(g',F[max(0,g')])` with `g'=min(g+1,h)`. At `h=2` and `F=(1,274,276)`, a marker at `(2,280)` resets to `(2,276)`, whereas duplicate mutation yields `t+2`. Main and indexer rotary share these coordinates since `index_dim==head_dim==128`. For time-zero independent helper demands `w_j>=0` with non-decreasing deadlines `d_i`, prefix feasibility requires `W_i=sum_{j<=i}w_j<=d_i`, attained in order. Under uniform stall shift, `S_i=max(S_{i-1},W_i-d_i)` with `S_0=0` yields `max_{k<=i}max(0,W_k-d_k)`, verifying `(3,7)/(4,9)` gives `(10,1)` and `(5,2)/(2,5)` gives `(7,3)`. At a join with branch time 12, cutting the issuer from 10 to 6 yields `max(10,12)-max(6,12)=0`. On `window-001.json` (`prompt_len=279`, 363 generated IDs), decode spans `p=279..641` across 364 forwards, 13 query blocks, 156 refreshes, and 4,200 conditional hits across 12 layers. Freezing the first valid scored row prevents fastest-row bias, `n+1` forwards and guard calls match `_uocr_generate` even at `n=0`, `(10,10,10,10,10,11)` seconds gives span `10%>5%`, and invalid slots withhold series statistics.

## Verification

| Command or check | Revision | Actual result | Evidence |
| --- | --- | --- | --- |
| `git status --short --branch` | `b47897bc74c2949b613920b83778f19ddd9276b9` | Clean `review/wp-0065-math` | Shell stdout |
| `git rev-parse HEAD` | Same | `b47897bc74c2949b613920b83778f19ddd9276b9` | Shell stdout |
| `tail -n 11 INDEX.md` | Same | Confirmed WP-0065 / 003 row | `INDEX.md` |
| `python3 -I -B docs/research/WP-0065/check.py` | Same | Exit 0, 1,024 positions, 64 marker sequences, 156 refreshes, 4,200 hits, 0 Linux pages | Stdout JSON |
| `date -u` | Same | `Mon Dec 21 17:05:04 UTC 2026` | Shell stdout |
| Native file reads | Same | Verified routing, RoPE, guard, 18-file manifest, and protocol source | Repo files |

Not run: PyTorch, CUDA, Triton, PDFium, model execution, or live Linux timing.

## Review map

Inspected `docs/research/WP-0065/README.md`, `check.py`, `docs/coordination/WP-0065/assignment.md`, `inputs.json`, WP-0065 / 001, `research/astra/sources/hf-config.json.txt`, `hf-modeling_deepseekv2.py.txt`, `hf-dash_attention.py.txt`, `hf-modeling_unlimitedocr.py.txt`, `hf-_sparse_base_impl.py.txt`, `docs/research/WP-0058/page/window-001.json`, `workers/local_ocr/local_ocr/protocol.py`, and `model-files.json`.

## Risks, disagreements, and unfinished work

- No mathematical defect blocks preparing a separately gated unchanged native Linux baseline.
- Any later paired trial using `(sum(A_i-B_i)-J)/N_p` must freeze its uncertainty estimator, confidence level, minimum `N_p` (`N_p=4` cannot achieve two-sided 0.05 under an exact sign test), and setup-time variance in `J`.
- Minor offline limits: `check.py` checks `git_objects` at `PINS["base"]` rather than `HEAD` while reading working-tree PDFs, and its 64-sequence `step` loop duplicates the same recurrence inline.
- Live Linux parity, Triton fallback behavior, trained `q_norm` and `k_norm` gains, and wall-clock stability remain unmeasured.

## Handoff

Return this report inline to `eld-coordinator` on `review/wp-0065-math` for unchanged-byte publication at `docs/agent-reports/eld-math-reviewer/WP-0065/003_2026-12-21_review_eld-math-reviewer.md`, referencing inspected deliverable `b47897bc74c2949b613920b83778f19ddd9276b9`. Remote confirmation is pending coordinator publication. Next action is chair disposition to Jack with no live execution released.
