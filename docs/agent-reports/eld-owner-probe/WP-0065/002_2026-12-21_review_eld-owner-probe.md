# WP-0065 / 002: Linux stock protocol review of the chair's exact candidate

- Report path: `docs/agent-reports/eld-owner-probe/WP-0065/002_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0065 table, eld-owner-probe row
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-5 as self-reported. High effort was requested and not measured.
- Execution environment: Claude Code CLI, provider session 2ca12f96-9e51-4554-bad9-7c9c5293c41e, read-only
- Published by: eld-coordinator
- Timestamp: 2026-12-21T17:05:54Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0065-runtime
- Base revision: b47897bc74c2949b613920b83778f19ddd9276b9
- Deliverable revision: b47897bc74c2949b613920b83778f19ddd9276b9 (inspected, nothing produced)
- Previous report: none by this author in this packet
- Related or reviewed reports: WP-0065 / 001 (eld-fixture-fable)
- Status: ready-for-review
- Next owner: eld-coordinator

## Summary

**I recommend accepting** the protocol in `docs/research/WP-0065/README.md` as the basis for preparing a stock Linux run that is reviewed and gated separately. No live run follows from this review. I found no material design issue that blocks a stock baseline or the later matched site test. I list seven implementation obligations that the release harness must meet and a few minor presentation issues. This is an independent review of the chair's candidate. I took no part in authoring it.

## Objective and acceptance criteria

The objective was to check the candidate against the actual pinned source, Linux feasibility, mask and state handling, and candidate limits. A further aim was to separate material design issues from implementation obligations and from presentation issues. The review should then decide whether the protocol can go forward.

## Change inventory

None. I made no file, Git or external change.

## Decisions and rationale

**What the source confirms.** The cited source supports the README's main claims.

- Remote keep is `c ≤ qblk − local_blocks`, combined with block validity, in `_block_scores_infer` (`hf-modeling_deepseekv2.py.txt:414`). The summary for a block comes only from that block's 32 cached router keys and the fixed `head_cls`. That makes the within-block reuse proof sound in real arithmetic.
- Within one query block the tensor shapes are the same at every step. The open question about bitwise equality is therefore mostly about kernel determinism, which the README correctly leaves to measurement.
- The page allow mask is built once per forward from `mcum`. That count includes the current input token and is computed before any layer appends to the cache (`hf-modeling_unlimitedocr.py.txt:517-528`). The same mask is then given to all twelve layers. This matches the "Page candidates" row.
- The decode rotary transition (`hf-_sparse_base_impl.py.txt:1484-1488`) matches the `step` function in check.py, including the clamped marker reset.
- The `indexer` label is restored after inference (`hf-modeling_deepseekv2.py.txt:305`). This confirms that the label read after generation cannot show which stage-0 path was used.
- The historical record supports the README's correction of Fable's prediction. The first returned ID is the page marker, there are 364 forwards for 363 returned IDs, and EOS is excluded. As a result the decode inputs at positions 279 to 641 are at page 0 from the first step, not in an open row.

**What the stock geometry actually looks like.** On the historical layout, image blocks 0 to 8 hold page 0 and the query page stays at 0. From position 384 onward the candidate set is therefore fixed at {0…8}. Blocks that become remote later are never eligible for this page. Summary reuse on the stock page would only save matmul and reduction work. The fallback counterexample is a structural risk that this page does not visit. That is consistent with the README's statement that it makes no claim about which pages a real read visits.

**Linux feasibility.** The three files cited as Windows-dependent do contain kernel32 or Windows-specific calls (1, 2 and 3 matches). The README correctly treats the durable writer, the lifetime pin and the thread timer as things that must be replaced, not ported. Its threat model is honest about this. It assumes a cooperative local owner and does not claim to defend against hostile replacement between checks.

**Material design issues.** None. Fable's distinction between caching candidates and caching summaries is handled correctly. The README keeps a live mask on every query and does not adopt the `(qblk, mcum)` candidate cache. I agree with that conservative choice.

**Implementation obligations** for the separately reviewed release harness:

1. **Positions.** Assert that `position_ids` equals S−1 on every layer and step. The query block comes from `position_ids` while the width comes from the length of `k_all`. The proof and the boundary table assume they stay consistent.
2. **Loaded weights.** Confirm that `head_cls` and every DASH router parameter were actually loaded, with no missing or unexpected keys. `_patched_init_weights` sets `head_cls` to zero. A missing key would silently turn the summaries into plain block means.
3. **Rotary fallback.** Record each layer's decode coordinates or bail events. `_main_rope_coords` silently falls back to 1D through `_page_rope_bail` if the per-layer state or the propagated `_page_rope_meta` is missing. A run with this fallback must not count as qualified.
4. **Decode branch.** Record that all twelve layers take `_dash_decode_forward`. This requires prefill under `_INFER` to have filled `_dash_idx_k`. If it did not, decode quietly drops to `_orig_forward`.
5. **Page layout.** Record the actual Linux `bmin`, `bmax`, `pp` and starting `mcum`. check.py only proves the image spans blocks 0 to 8 if the 273 image tokens are contiguous and start at offset 6 or earlier. The crop mode and the prompt marker placement decide whether that holds.
6. **Linux file and timer handling.** The replacements for the kernel32 paths each need their own review before release. That covers no-clobber publication, file and parent-directory fsync, the monotonic and thread clocks, and checks on file and directory identity.
7. **Kernel path.** The Windows reference recorded `triton_import_failed_dense_fallback` (12 starts, 12 None returns, 12 dense fallbacks). Linux may actually take the Triton path in prefill. The comparator must be the first valid Linux row, as the README already requires, and Windows outputs must not be used.

**Minor presentation issues.**

- The `routing` function in check.py treats page allow as a fixed set. It does not model `qp`, the open row or `chunk_valid`. That is acceptable for witnesses but should be stated.
- check.py does not exercise how the top-M window and the masked columns behave in `_infer_route_select`.
- Fable's −884 ordering edge between the mask and the clamp is still unverified against the checkpoint's norm gains. It is worth one line in the README.
- The 4,200 "hits" depend on the historical geometry. The README already says this.

## Verification

| Check | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `python3 -I -B docs/research/WP-0065/check.py` | worktree at b47897bc | Completed with JSON output: boundaries at 127, 128, 479–481, 510–512, 64 marker sequences, 1,024 positions, 156 and 4,200, 0 measured pages | inline |
| Read the historical window and the checkpoint config with stdlib | same | prompt_len 279, visual 273, forward_count 364, marker first, EOS excluded, page2d rotary, scale 128, floor 1e-4 | inline |
| Source inspection | same | As cited above | listed in the Review map |
| `date -u`, `git rev-parse HEAD`, `git status --short` | same | 17:04:08Z at start, HEAD b47897bc, clean | inline |

**Not run or denied.** A combined read-only command that included `git merge-base`, `git config user.name` and `git log` was denied by the tool policy. As a result I did not check Git identity or the ancestry of base e04ca920. check.py's internal `git rev-parse` against that base did succeed. I did not read the expert loop (`_sparse_base_impl` lines 751–824), the token-order lines (1149–1205), the Triton kernels, the production loader or `protocol.py`. I did not check the count of 18 files. I ran no torch code, device query, timing or install.

## Review map

- `research/astra/sources/hf-modeling_deepseekv2.py.txt` lines 231–241, 300–335, 339–362, 380–417, 484–531 and 254–258
- `hf-modeling_unlimitedocr.py.txt` lines 482–528 and 676–693
- `hf-_sparse_base_impl.py.txt` lines 1451–1489
- `hf-dash_attention.py.txt` lines 736–746 and 766–776
- `docs/research/WP-0058/page/window-001.json`

## Risks, disagreements, and unfinished work

I have no disagreement with the chair's decision. Bitwise equality of reused summaries and the actual behaviour of the Linux kernels are still unmeasured. The 5% span screen is a diagnostic only, as the README states. My review of the expert-loop and token-order claims depends on the chair's citations.

## Handoff

Next owner is eld-coordinator, who should reconcile this report with Neon /003 and fold the seven obligations into the release harness specification. Remote confirmation is pending publication by eld-coordinator.