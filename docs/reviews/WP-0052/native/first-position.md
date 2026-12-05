# WP-0052 · Native-source and evidence referee · independent first position

| Record | Binding |
| --- | --- |
| Manuscript | *Adaptive Verified Blockwise Decoding for OCR*, "Mathematical foundation — Research Draft 0.1". Supplied 51-page edition, SHA-256 `8549a9beafa809db01e2a2c95ceca6f862d665caefb27dc43fdd08c96bf42bd7`. Pages 1–3 are export front matter. The manuscript begins on p. 3 and runs through p. 51, with Eqs. (1)–(122). All 51 rendered pages were read. Equation images govern over text extraction. |
| Referee | eld-rd-reviewer, branch `review/wp-0052-avbd-native`, base `192f8ab600e8fbb5821c5cad295fb14259d1e6d6`, reservation in INDEX.md under WP-0052 |
| Model | Claude Code Opus 5.5 / high was requested. The session reports model ID `claude-opus-5-5`. The effort setting actually applied cannot be observed from inside the session. |
| Participation | This position was written without seeing the math referee or the coordinator. I authored no part of the manuscript. Disclosure: under the same role ID I independently reviewed WP-0050 (/002) and WP-0051 (/001). The manuscript cites WP-0050 timing, so I re-derived that timing here from the archived rows rather than from my earlier text. |
| Native source | These are static readings of the pinned files, and nothing was imported. `modeling_unlimitedocr.py` `f6df813c…f39f1f`, `modeling_deepseekv2.py` `24a15dfd…acaf2`, `_sparse_base_impl.py` `86da9c56…3ccd`, `dash_attention.py` `960b460a…2f77` and `config.json` `607d130a…1126` match the WP-0041 `source.json` receipt, which also pins transformers 4.52.1 and torch 2.13.0+cu130. The other six supplied files were hashed but are not cited. |
| Archived evidence | WP-0050 `native-costs.json` and /004; WP-0049 `common.py`, which supplies the Q0 kwargs; WP-0017 `a1-initial-findings.md`; WP-0023 and WP-0051 dispositions in INDEX.md and CURRENT.md |
| Methods and limits | Local reading, grep, digest checks, equation images and hand algebra. Nothing was executed: no model, no proposed method, no CPU fixture, no GPU probe and no benchmark. Every byte and time figure below is either an archived measurement or arithmetic on stated assumptions. Each one is labeled. |

## 1. Position in one paragraph

The draft is candid about its status (p. 3; register P14–P17, p. 45). Its conditional mathematics is sound: Theorem I, Lemma I, Theorems II–IV and the interval certificates. The decisive problem is how that mathematics meets the pinned native.

- **Continuation path.** The native has exactly one continuation path, and it handles a single new row. Every multi-row call is a prefill that re-initializes per-sequence state from the supplied IDs alone (N1). A2–A4 therefore cannot be discharged by any call to the existing model. They require a new multi-query decode path.
- **Rollback.** That new path must snapshot and restore four state stores besides K/V. Missing any one of them corrupts the output silently (N2–N3).
- **The central tension.** The mechanism that makes speculative verification cheap is processing M > 1 rows per GEMM or expert call. The archive has already shown that this mechanism flips tied BF16 decisions at critical identifiers (N4–N5). The manuscript treats speed and exactness as separable. In this model they come from the same switch.
- **Cost model.** The archived per-token cost is about 109 ms. The manuscript's byte-based terms explain at most about 13% of it, even at β = 100 GB/s, and Theorem V's latency ceiling is below about 1% (N6–N7).

**Recommendation: major revision.** Experiments A and B should not be released as written. Two cheaper discriminators come first (§5).

## 2. Evidence classes

| Claim | Paper proof | Source reading (branch reached, static) | Archived measurement | Unmeasured |
| --- | --- | --- | --- | --- |
| Verified-prefix exactness (Thm I) | Conditional on A2–A5, valid | No native multi-row continuation exists (N1) | — | Any verifier |
| State/rollback (Lemma II, Eq. 67) | Conditional induction, valid | Four side stores (N2) | WP-0050 instrumented single-row runs agreed on newest K/V, DASH contribution and rotary metadata | Rollback |
| Numerical certificate (Thm VI) | Valid given intervals | Head rounds to BF16 before `.float()` (N5) | WP-0017 margin 0.125 → tie; WP-0023 BF16 tie | ε, fallback rate |
| Decode cost c_b | Accounting (Eqs. 36–41) | ≈1.16 GB of weights per step (derived) | ≈0.109 s/token; f ≈ 0.97 (fit, N6) | Decomposition of c_b |
| Cache copying (Thm V) | Arithmetic valid | Premise holds, but misses the dominant copy (N7) | — | Any latency effect |
| Expert reuse (§10) | Eq. (75) arithmetic valid | Already in `moe_infer` (N8) | WP-0017 S1b was faster and changed an ID | Routing overlap |

## 3. Decisive findings

### N1 · Critical · The ordinary multi-token call is a prefill, not a verifier (p. 9 Eq. 11; p. 46 Experiment A; P14)

The manuscript says, correctly, that Eq. (11) does not assume an ordinary multi-token forward reproduces decode (pp. 9, 46). It leaves the consequences unstated. In the pinned source, q_len decides the branch:

- `modeling_deepseekv2.py:232-243`: q_len > 1 goes to `_dash_attn_forward`, the prefill path. Only q_len == 1 with `_INFER` on reaches `_dash_decode_forward` (484-531).
- Prefill under `_INFER` replaces the router-key cache with keys computed from the supplied rows alone: `past_kv._dash_idx_k[layer] = idx_k` (`modeling_deepseekv2.py:441-444`). Decode appends instead (516-517).
- Page-rope state is rebuilt from the supplied IDs alone. `_build_page_rope_pos(src, q_len)` writes over `past_kv._page_rope_state[layer]` (`_sparse_base_impl.py:1457-1478`). The model-level hand-off then writes over `indexer._page_rope_meta` (`modeling_unlimitedocr.py:673-692`).
- The DASH page record is replaced. For L > 1, `_uocr_dash_decode_allow` recomputes `cache._uocr_pg` from the new IDs and returns None (`modeling_unlimitedocr.py:499-513`).
- The attention bookkeeping is sized to the new rows: S = q.shape[2] (`modeling_deepseekv2.py:436-437`). Meanwhile `k` holds the whole cache after `past_kv.update` (line 186). Prefill also takes the Triton BF16 gather kernel (447-450), whereas decode uses FP32 `torch.matmul` and softmax (`_decode_attend`, 474-481).

**Counterexample (static).** A K = 2 "verification" call on draft rows `[x, y]` containing no image token does all of the following without raising an error:

- It writes over `_uocr_pg` so that every `bmax = −1`. All subsequent `same` checks fail, and `open_row` opens every block (`modeling_unlimitedocr.py:523-528`). Decode then routes over generated-text blocks and other pages.
- It rotates the new K values with coordinates computed as if `[x, y]` were a fresh sequence.
- It shrinks `_dash_idx_k` to two entries.

Accepting `x` afterwards commits a non-native state that the decision rows alone cannot detect.

**Amendment.** Replace Experiment A's first architectural question (p. 46) with:

> The pinned native has no multi-row continuation path. Every q_len > 1 call re-initializes `_dash_idx_k`, `_page_rope_state`, `_page_rope_meta` and `_uocr_pg` from the supplied IDs. A verifier therefore requires a new multi-query decode path.

Then split P14 into:

- P14a: dispatch q_len > 1 to decode semantics.
- P14b: advance the per-row page-rope state K times, once per row, as in `_sparse_base_impl.py:1479-1489`.
- P14c: a per-row DASH allow mask (N3).
- P14d: append `_dash_idx_k`.
- P14e: the row-wise numeric equivalence obligation (N4).

The constructive starting point is that `_decode_attend`, `_block_scores_infer` and `_infer_route_select` are already written for general Lq. The q_len > 1 dispatches are what break, not the attention arithmetic.

### N2 · Critical · Transactional isolation (A4) and the pending-state convention fail silently (pp. 7, 28; Eqs. 2, 65–67)

**Pending-state convention (p. 7).** The source settles the question the manuscript leaves open. The loop feeds each chosen token in the same iteration (`modeling_unlimitedocr.py:1191-1195`). What carries over to the next decision is the last hidden state `h` (1165, 1195). EOS is neither appended nor fed (1179-1181). A length stop appends the token and does not feed it (1188-1190).

**Authoritative state.** The state 𝒳_t must therefore include all of the following:

- K/V for 12 layers;
- `_dash_idx_k` for 12 layers (FP32, [S, 128]);
- `_page_rope_state` for 12 layers {page, tok, pf_cnt, n_pg};
- `_uocr_pg` {bmin, bmax, pp, mcum};
- `guard_st` {marker_cum, scanned, page_len} (583-605);
- the `gen` list, which the no-repeat-n-gram guard reads (608-623);
- `h_t`;
- the position counter `S + len(gen)`.

A `crop`-style rollback trims only the key/value lists. The other side stores are ad-hoc attributes on the cache, and several of them are mutated in place: `st['page']` and `st['tok']` (1486-1488) and `st['mcum']` (517).

**Counterexample.** A single draft token `ŷ₁ ≠ b₁` is rejected. If its decode advance has already run, `tok` stays one ahead after K/V is cropped. Every later committed token is rotated at position tok + 1, and nothing raises an error. If `ŷ₁` was `<PAGE>`, then `page` increments and `tok` resets to `pf_cnt[page+1]`, and `mcum` also advances. The sparse read set then moves to the next page's image blocks.

**Amendment.** Define Eq. (2) concretely with the list above. Define Commit_a (Eq. 66) as cropping K/V and `_dash_idx_k` together, plus restoring the in-place records to their pre-round copies. Add P9b: "No unaccounted side store", proved by enumerating every attribute that `forward` writes on the cache object and on the attention or indexer modules (`modeling_unlimitedocr.py:689-693`).

### N3 · Major · DASH multi-position semantics differ from singleton semantics (§11.4 closing line; register lacks an item)

In decode, the allow mask is one row [B, nblk] built from the call's last ID only and broadcast to all q_len queries (`modeling_deepseekv2.py:521-526`). Correct row semantics need a query page for each row, `qp = mcum − 1 − pp`, which changes after any `<PAGE>` earlier in the draft.

**Counterexample.** Take the draft `[a, <PAGE>, c]` on a multi-page input. In the singleton reference, `c` is decoded with qp + 1 and reads page qp + 1's image blocks. A broadcast mask gives `c` page qp's blocks, so the read set differs and the logits differ.

There is a second discrete decision at every layer and step. Block selection is the top-M = 16 window, then the first K = 12 slots and an entmax bias (`modeling_deepseekv2.py:349-361`; `dash_topk_blocks` 12, config line 153). The manuscript only says analogous certificates "may be investigated" (p. 37).

**Amendment.** Add P12b: "DASH block-selection membership and order, per layer, per row". Require the per-row allow mask in P14c.

### N4 · Major · Under realistic verifiers, A3 restates the conclusion, and the speedup mechanism is the documented exactness threat (pp. 10–11; pp. 33–34; Eq. 115)

A3 (p. 10) allows a state "proved equivalent for all subsequent observable decoding behavior". This is a property of the whole future, so asserting it amounts to Eq. (17). A verifier that writes K/V for accepted positions through different kernels changes those entries even when every argmax matches. The manuscript's own §12.4 and its p. 41 warning say as much. Three differences can arise even when the hidden states are equal:

- The native head runs `lm_head` on the last row only, at M = 1 (`modeling_unlimitedocr.py:1167`).
- A verifier runs the head at M = K + 1.
- Each expert MLP sees M = m rows instead of 1 (`_sparse_base_impl.py:794-802`).

**Archival evidence (measured, not population rates):**

- WP-0017 S1b, which batches expert operations during decode, saved 12.44 s over two windows. On its own it also reproduced the page-21 substitution `I08O1-388` → `108O1-388`. At that substitution, in the full-configuration audit, the first competing-token margin fell from 0.125 to a tie.
- WP-0023: running B = 2 changed 7 of 665 long-window IDs. At the first mismatch, the BF16 singleton had tied IDs 24254 and 25089.

**Alternative interpretation the paper should state.** Exactness can also be obtained by making the verifier itself the new reference, for example with batch-invariant kernels. That changes Y_native. Such a change is not covered by Corollary I. It would require re-running the accuracy evaluations, and WP-0051's ordinary-stock reference stands (INDEX).

**Amendment.** In Theorem I, replace A3 with A3′:

> Every committed transition is computed by kernels whose per-row outputs are bitwise equal to the M = 1 native kernels, for K/V, router keys, the head and the guards.

Then state that Theorem I is unproved for any verifier until P14e holds. Change P1's status from "Conditional theorem; established" to "Established given A3′. A3′ is open for every candidate verifier."

### N5 · Major · Theorem VI meets the BF16 logit grid and unordered routing (pp. 34–37; Eqs. 84–89, 96–98)

The native computes `self.lm_head(h).float()`. The logits are therefore BF16-rounded before the upcast. For |z| ∈ [16, 32) the grid spacing is 2⁴⁻⁷ = 0.125. The archived ties sit on that grid: WP-0017 records tokens 26 and 1892 tied at 21.625, and 35 of 73 probe passes had tied top logits at selected critical positions.

**Consequences:**

1. ρ_j in Eq. (96) must include output rounding. That means |z_j − z̃_j| can reach one full ulp if the two pre-rounding values straddle a boundary.
2. **Counterexample to certifiability.** Suppose the native has z_a = z_j = 21.625 with a < j, so it emits a. Eq. (87) requires ℓ_a ≥ u_j, which means z̃_a − z̃_j ≥ 2ε > 0. That is impossible whenever the accelerated path also ties. Native ties are therefore always uncertified, and C_F scales with the tie rate. The manuscript gives that rate no symbol.
3. Routing ranks the FP32 softmax scores with `torch.topk(..., sorted=False)` and aggregates the six experts in the returned order (`_sparse_base_impl.py:557-573, 817-823`). Eq. (89) certifies membership only. Set equality does not imply output equality, as p. 37 itself notes.

**Amendment.** Restate Eq. (84) on the actual BF16-rounded head. Add the tie rate τ to Eq. (38) through C_F. Classify P11 and P12 as "sound, but cannot certify ties or summation order".

### N6 · Major · The timing model targets the wrong term; the 52.26 s example needs its scope (pp. 18–22; Eqs. 36–47, 76–81)

**Archive facts (`native-costs.json`, theta0-stock/stock).**

- Six synthetic designed pages. Mean 52.26 s, median 43.26 s, 2,797 output tokens.
- Warm calls under Q0 kwargs: base mode with no crops; page guard on; no-repeat n-gram size 35 with window 128; `dash_topm` 16; a 1,536-token cap; and the streamer on (`eval_mode` False).
- OLS fit of wall time on tokens over the six pages: T ≈ 1.62 s + 0.1086 s × n_tokens. Residuals are within ±0.9 s.
- So c_b ≈ 109 ms, and f ≈ 1 − 1.62/52.26 ≈ 0.97, not 0.90. This is a fit, not a measured split of T_E + T_P.

**Derived bytes per decode step**, from config dimensions at M = 1:

| Component | Parameters |
| --- | ---: |
| Attention projections (12 × 4 × 1280²) | 78.6 M |
| Dense layer 0 | 26.3 M |
| 11 MoE layers (6 routed + shared + gate) | 303.7 M |
| DASH router | 3.9 M |
| lm_head | 165.5 M |
| **Total** | **≈ 578 M ≈ 1.16 GB BF16** |

State traffic adds about 0.23 GB at S ≈ 513 (see N7). The FLOPs are ≈ 1.2 GFLOP.

By the manuscript's own Eq. (76), any effective β ≥ 100 GB/s bounds the byte term at ≤ ~14 ms, which is ≤ 13% of the observed c_b. The compute term is far smaller still. Most of the per-token cost is therefore unattributed. Candidates visible in the source, all unmeasured:

- one host sync per MoE layer (`tokens_per_expert.cpu()`, line 790) plus `int(torch.argmax)`, about 12 per step;
- Python guards;
- streaming;
- a per-distinct-expert launch loop.

**Consequences.** E[C_K] = 2.5 c_b (p. 21) is unanchored. Sections 9–10 optimize terms that, under Eq. (76), are minor. The speedup depends on how per-call overhead scales from M = 1 to M = K + 1, and no equation captures that.

**Amendment.**

1. For p. 21, use this wording: "WP-0050 mean of six warm synthetic stock pages (median 43.26 s) under Q0 kwargs. A linear fit gives c_b ≈ 0.109 s/token and f ≈ 0.97."
2. Add Eq. (38′): c_b = o + w, with C_V(K) = o′(K) + w′(K). Here o is the per-call host and launch overhead and w is the device kernel time.
3. State that the overhead ratio o′(K)/o is the governing unknown.

### N7 · Major · Theorem V is arithmetically correct but has a sub-1% latency ceiling on this native (pp. 25–27; Eqs. 57–64)

**Premise check.** The router keys concatenate (`modeling_deepseekv2.py:516`). The K/V cache does too, if transformers 4.52.1's `DynamicCache.update` concatenates as it does in the public 4.52 source. Its `cache_utils.py` is pinned by digest but was not supplied, so I did not re-read it.

**Omissions:**

1. P ≈ 280, not 0. Base mode gives 273 image positions plus BOS and the prompt (`modeling_unlimitedocr.py:546-569`).
2. `_decode_attend` materializes an FP32 copy of the entire K/V cache in every layer at every step (`k_all.float()`, lines 475-476). An incremental cache does not remove this.

Per position, layer and step, the modeled bytes are:

| Operation | Bytes |
| --- | ---: |
| Concatenation (read + write) | 10,240 |
| FP32 upcast (read + write) | 15,360 |
| FP32 attend reads | 10,240 |
| Router keys | ≈1,536 |
| **Total** | **≈ 37 KB** |

The incremental cache removes ≈ 11 KB of that, about 30%.

At the mean page (N = 466, mean S ≈ 513), the removable traffic is ≈ 69 MB per step against ≈ 1.39 GB modeled. At β = 100 GB/s that is ≈ 0.7 ms per step, about 0.6% of c_b or ≈ 0.3 s per page. At a higher β it is proportionally less.

**The manuscript's worked example (p. 27).** Its figures are exact: 7,664,640,000 B, 7.695 GB, 30.72 MB and 99.60%. With P = 280 and N = 500, W_avoided = 61,440 × (140,000 + 124,750) ≈ 16.3 GB per page. That is still ≤ 3% of the ≈ 578 GB of weight reads per page.

**Amendment.** Retitle §9 "Reduction of append-copy volume". Add the FP32 upcast term and the P term. Replace the final assessment's "Reduce redundant memory movement" (p. 51) with "a bounded copy reduction (≤ ~1% of c_b under Eq. 76 at β ≥ 100 GB/s)". Predict Experiment B as null unless c_b attribution shows allocator- or copy-bound time.

### N8 · Major · Expert reuse is not an independent third mechanism (pp. 29–33, 51; Eqs. 71–81)

For any multi-row call, `moe_infer` already sorts tokens by expert and calls each distinct expert once on its rows (`_sparse_base_impl.py:751-824`). The reuse in Eq. (81) is therefore inside C_V(K). It cannot be added on top. The three mechanisms on p. 51 double-count.

The native loop launches one expert MLP per distinct expert. If that loop is launch-bound, the MoE cost per verification call scales with U_m. Under the manuscript's own uniform model, the amortization ceiling is η_m = mr / E[U_m]:

| m | E[U_m] | η_m |
| ---: | ---: | ---: |
| 2 | 11.44 | 1.05 |
| 4 | 20.83 | 1.15 |
| 8 | 34.88 | 1.38 |
| 16 | 50.75 | 1.89 |

Correlated OCR routing would raise these values. Exactness additionally requires each expert GEMM's per-row output to match its M = 1 output, which is the S1b risk.

**Amendment.** Fold §10 into C_V(K). Rewrite p. 51 as "two mechanisms: fewer sequential calls, and per-call amortization including expert grouping". Add: under a per-expert-launch model, the MoE share of C_V is bounded below by E[U_m]/r times the singleton MoE cost.

### N9 · Moderate · The reference machine is not bound to its operating point (pp. 7–8, A1, A5)

The manuscript names only the page-count guard (p. 8). The reference also includes:

- no-repeat n-gram size 35 within a 128-token window, applied before the page guard (`modeling_unlimitedocr.py:1168-1172`);
- the 1,536-token cap;
- max_length;
- DASH top-M 16;
- base mode.

These change A_t for draft rows. For example, the n-gram ban caps any verbatim history copy at 34 tokens within the window. This matters for copy-style drafts.

**Sound check.** Under Q0 kwargs, A_t is never empty:

- EOS never enters `gen`, so it can never be banned.
- The forced-`<PAGE>` branch needs page_len ≥ 20,000 > 1,536.

So Eq. (5) is well-defined for this configuration. An empty A_t would have made `torch.argmax` return ID 0.

**Amendment.** Write B_θ as the `_uocr_generate` loop with the Q0 kwargs listed, pinned to the receipt above.

### N10 · Moderate · Cost scope against WP-0049/50/51

AVBD can only change latency; Corollary I (p. 12) says as much. The archive locates the current product errors elsewhere:

- WP-0051: three selected target values were already wrong in the saved raw OCR, and two correct values lacked mapped continuation rows. Saved-output continuation matching was named the first investment.
- WP-0049: supervised fitting cut 12/12 to 8/12.

The draft-training separation in §13 is therefore correct and important. The proposed 60-minute packet with at most six calls (p. 48) cannot include building P14a–e. Within this packet's bounds, no GPU work is justified until §5 Steps 0–1 are done.

## 4. Sound claims (confirmed)

- **Status and register.** The status line (p. 3) and P14–P17 marked unproved or unmeasured (p. 45) are accurate. The refusal to run one large packet (p. 46) and of an implementation order (p. 51) is appropriate.
- **Dimensions (p. 6).** L = 12, d = 1280, |V| = 129,280, H_KV = 10, d_h = 128, E_r = 64, r = 6 and E_s = 2 all match `config.json`. Layer 0 is dense (`first_k_dense_replace` 1), which supports the wording "applicable MoE layer". Gating uses softmax without top-k renormalization at scale 1.0, consistent with Eq. (70) with g_e equal to the softmax score.
- **Tie convention.** Eq. (5)'s lowest-index rule matches `torch.argmax` and the archive (WP-0017: tokens 26 and 1892 tied at 21.625; 26 was selected).
- **Hand algebra.** Lemma I; Eqs. (29) and (31) (E[min(A+1, R)] = Σ_{i=0}^{min(K, R−1)} s_i); Eqs. (33)–(35); Eqs. (40)–(41) as a ratio of expectations; the 1.638 and 0.775 examples; B_KV = 61,440 B; Eq. (75), giving 34.9 for m = 8. The math referee owns deeper checks.
- **Specific warnings that hold.** The divergent-cache fallback warning (p. 41), the scope warning on logical bytes (p. 27) and the warning against a uniform routing model (p. 31).
- **Archive citations.** The WP-0050 figure of 52.26 s matches the archive. The WP-0017 and WP-0023 citations (pp. 33–34) are supported. In WP-0050, the instrumented single-row observe and duplicate runs agreed on 393 committed entries, covering the newest K/V, DASH contribution and rotary metadata. That supports A1-type reproducibility on that path only.

**Minor.**

- The "github.com" anchors on pp. 6, 7 and 33 carry no repository path or SHA.
- The symbol J is used both for the first disagreement (Eq. 12) and for the round count (p. 19).
- Eq. (36) counts N transitions. The native performs N head and argmax decisions but N − 1 decode forwards, plus the prefill.

## 5. Smallest discriminating sequence (recommendation only; not run)

**Step 0 (CPU, offline, no model).** Under exactness, b_i equals the saved native tokens. For any draft that depends only on committed history, the quantities p_i, s_i, μ_K and the bonus-token rate can therefore be computed exactly from archived token IDs (WP-0049, WP-0050 and WP-0051 stock outputs). Examples of such drafts are prompt-lookup, n-gram and markup-grammar predictors. Apply the 35/128 n-gram rule to each draft row.

- **Falsifier:** μ₄ < 1.5 on the archived pages.

**Step 1 (one page, sole lease, stock path unchanged).** Use the existing `_td` timers plus a synchronized profiler to attribute c_b into kernel time and host/launch/sync time. Token IDs must match the saved WP-0050 IDs byte for byte.

- **Decision rule:** an exactness-preserving verifier keeps every GEMM at its M = 1 shape and can amortize only shared host overhead. Bound S_oracle,max = μ_K·c_b / (o + (K+1)·w) using Step 0's μ_K.
- **Falsifier:** park AVBD if S_oracle,max < 1.2.

**Step 2 (only if Step 1 passes).** Implement P14a–e. Then run a K = 1 identity test: two rows per round, the pending bonus token plus ŷ₁, on whole archived pages. The test requires bitwise-identical IDs and side stores against stock.

- **Falsifier:** any mismatch falsifies A3′ for that path before any timing is done.

Scientific disposition and any release belong to the coordinator under WP-0052.
