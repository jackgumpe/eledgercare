# WP-0049 Independent Diagnosis of Native Dev Smoke (`239/242` Replay Mismatch)

- **Reviewer:** `eld-rd-reviewer` (independent non-author & held-out custodian; Gemini 4 Neon, extra-high effort)
- **Observed development evidence:** `review/inputs/native-dev-smoke/{conditions.json, smoke-observations.json}` (candidate `c016e92c01eecfb17d5fbe5808b7c34591bdae66`, operational review `890449e93f6486ad3ce6f1b7f045e985dde1c3a0`)
- **Pinned native sources audited (read-only text, zero imports/loads):** `modeling_unlimitedocr.py`, `modeling_deepseekv2.py`, `_sparse_base_impl.py`, `dash_attention.py`, `deepencoder.py`, `config.json` at Q0 revision `0480966938291445591f69f08a13b041c073a96a`
- **Measured static/schema audit artifact:** [smoke-diagnosis-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/smoke-diagnosis-checks.json) (via [verify_smoke_diagnosis_cpu.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/verify_smoke_diagnosis_cpu.py))
- **Custody & execution boundaries:** Zero GPU/model execution by reviewer; zero held-out access; zero training-code patching. Original negative (`239/242`, `G3_like = false`) is preserved unchanged and must **not** be reclassified or retried empirically before a versioned reviewed repair.

---

## 1. What Was Actually Observed

From `conditions.json` and `smoke-observations.json` (dev page `T1-p0`, 2 passes):
- **Completion & integrity:** `status = "finished"`, `cold_load_s = 13.293 s`, `wall_s = 45.068 s`, `peak_allocated_bytes = 7,293,321,728` (`6.792 GiB` < `10 GiB` cap), `weights_sha256_after_verified = true`, `eos_observed = 1`.
- **Decode & replay:** `decode_status = "ok"`, `emitted = 241` tokens + native EOS = **`242` replay steps**; **`guarded_match = 239/242`**, **`raw_match = 239/242`** (**3 mismatched steps**), `terminal_guarded_win = 1` (exact EOS match), **`theta0_logits_identical = true`** (`G4_like = true`), **`G3_like = false`**.
- **Active PyTorch/CUDA runtime flags recorded in `conditions.json`:**
  - `deterministic_algorithms = false`
  - `tf32_matmul = false`
  - `cudnn_tf32 = true`

---

## 2. Source Audit (`model.infer` vs `Worker.tf_pass`) vs Concrete Non-Determinism Evidence

### A. No Demonstrable Source-Code Divergence Found Between `_uocr_generate` and `tf_pass`
Line-by-line static comparison of `modeling_unlimitedocr.py:1038-1205` (`infer` / `_uocr_generate`) against `operational-r3/docs/research/WP-0049/native.py:344-392` (`tf_pass`) confirms **statement-for-statement semantic parity** for a single-page native stop:
1. **Inputs & preprocessing:** Identical prompt (`"<PAGE><image>Multi page parsing."`), RGB PIL image, `_uocr_build_inputs(..., crop_mode=False, base_size=1024, image_size=640, max_crops=16)`, `expected_pages = 1`, and `kw` (`images`, `images_seq_mask`, `images_spatial_crop`).
2. **Config, DASH & cache lifecycle:** Identical save/clear/restore of `cfg._ring_window` and `cfg.sliding_window`, identical `configure_dash_inference(model.model, True, topm=16)` (restored in `finally`), fresh `DynamicCache()`, identical prefill `position_ids = arange(S)[None]`, and identical decode `position_ids = [[S + len(gen) - 1]]`.
3. **No cross-call state leak:** `UnlimitedOCRModel.forward` (`modeling_unlimitedocr.py:667-693`) freshly recomputes and overwrites `_sparse_source_input_ids`, `_main_rope_pos_2d`, `_page_rope_meta`, and `_dash_dec_allow` on every prefill; `_uocr_pg`, `_page_rope_state`, and `_dash_idx_k` live on the fresh `DynamicCache()`; `DashAttention.forward` (`_KS.advance` / `_SCHED.advance`) is bypassed when `_INFER["on"] == True` (`modeling_deepseekv2.py:199-201`); `config.json` has `attention_dropout = 0.0`, `hidden_dropout = 0.0`, and `eval()` mode is verified.
4. **Guard & shift alignment:** Identical `[1, 1, 1280]` `h` shape, `lm_head(h).float()[0, -1]`, guard order (`_uocr_no_repeat_ngram(35, 128, set())` then `_uocr_page_count_guard(expected=1, PAGE_ID=128827, EOS_ID=1, max_page_tokens=20000)`), and shifted target alignment (`target = token_ids + [1]`, breaking at `EOS = 1`).
5. **What `239/242` (`raw == guarded == 239`, terminal `EOS == 1`) already rules out:** off-by-one shift errors, guard-order/masking errors, broken 2D RoPE/DASH/image conditioning, and `HeadSidecar(B=0)` drift (`G4_like = true`).

### B. Concrete Active CUDA Non-Determinism & Cold-vs-Warm Root Evidence
While Python control flow matches, **`conditions.json` + the pinned Q0 native source reveal exact active non-determinism mechanisms**:
1. **Determinism flags are NOT enabled in `native.py:load()`:** Although `gate.py:205` sets `CUBLAS_WORKSPACE_CONFIG=":4096:8"`, `native.py` never calls `torch.use_deterministic_algorithms(True)`, `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark = False`, or `torch.backends.cudnn.allow_tf32 = False` (`conditions.json` directly observes `deterministic_algorithms: false, cudnn_tf32: true`).
2. **Exact non-deterministic CUDA kernel sites executed on every pass in pinned Q0 code:**
   - **Vision encoder (`deepencoder.py`):** 6 `nn.Conv2d` sites (SAM patch embed, neck 1×1 & 3×3, `net_2`, `net_3`; CLIP patch embed) running under `cudnn_tf32 = true` and `cudnn.deterministic = False`, plus 4 `F.scaled_dot_product_attention` call sites (across 12 SAM + 24 CLIP blocks) and `F.interpolate(..., mode='bicubic', antialias=True)` (`deepencoder.py:220, 555`).
   - **Decoder prefill (`dash_attention.py:1258` via `modeling_deepseekv2.py:451`):** Because Triton is absent, all 12 decoder layers fall back to `_forward_dense`, calling `F.scaled_dot_product_attention(q_c, k, v, attn_mask=mask)` with a float additive bias mask under `deterministic_algorithms = false`.
   - **MoE routing (`_sparse_base_impl.py:571, 755`, `config.json` `topk_method="greedy"`, 64 routed experts, 6/tok):** `torch.topk(..., sorted=False)` and unstable CUDA `idxs = topk_ids.view(-1).argsort()` (`stable=False`).
3. **Cold Pass-1 vs Warm Pass-2 asymmetry specific to `smoke` (`native.py:475-478`):** Pass 1 (`w.call(..., warm=False)`) ran **cold** (no prior warm-up, empty CUDA caching allocator, initial cuDNN workspace/heuristic selection, before `A0`/`B0` existed on GPU), whereas Pass 2 (`w.replay` $\to$ `w.tf_pass`) ran **warm** after Pass 1 populated CUDA/cuDNN caches, after `sidecar.init_params(..., "cuda")` allocated `A0`/`B0` (`native.py:477`), and with per-step `h[0, -1].clone()` allocations (`native.py:375`). In 7-bit-mantissa `bf16` (~0.0078 relative ULP), a 1-ULP feature perturbation across 129,280 logits can flip 3 near-tie argmaxes (e.g., bounding-box coordinates) out of 242 steps while keeping 239 high-margin steps and EOS identical.

---

## 3. Minimal Prospective Discriminating Checks (No Speculation)

1. **First discriminator (already launched — formal `qualify-stock` `G1–G4`):**
   - **`G1` FAIL (`S1 != S2`, two warm `model.infer` calls):** Immediately proves run-to-run CUDA non-determinism inside unmodified `model.infer` itself.
   - **`G1` PASS AND `G3` PASS (warm-to-warm `100%`):** Proves `smoke`'s `239/242` was specifically a cold-Pass-1 vs warm-Pass-2 artifact (`qualify-stock` warms on `T2-p0` first).
   - **`G1` PASS AND `G3` FAIL (warm `S1` vs warm `tf_pass`):** Proves a call-path perturbation between `model.infer` and `tf_pass` (allocator layout or hidden state).
2. **Second discriminator (only if formal `qualify-stock` fails `G1` or `G3` — inside a single versioned diagnostic repair before any `fit`):**
   - **Read-only hook inside unmodified `model.infer`** capturing `h_infer[t]` (output of `model.model.norm` at each step `t`) and top-2 logit margin `m[t]`, compared step-by-step against `h_tf[t]` (and `h_infer_2[t]` from `S2`): reports exact first divergent step `t*` (`t*=0` prefill vision/SDPA vs `t*>0` decode MoE/DASH), `max|h_infer - h_tf|` vs `max|h_infer_1 - h_infer_2|` in `bf16` ULPs, and exact logit margin at every mismatched step.
   - **Bounded determinism probe:** test `torch.use_deterministic_algorithms(True, warn_only=True)`, `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark = False`, `torch.backends.cudnn.allow_tf32 = False` (logging any native op warning, e.g., bicubic antialias `F.interpolate` or `cumsum`) to determine whether bit-exact `242/242` (`G1–G4`) is achievable on Q0 hardware without altering model weights/source.

---

## 4. Scientific Qualification of `Q-fit` vs `Q-depth` (Actionable Conditions for Claude)

### Separating `Q-fit` (Conventional Supervised Learning) from `Q-depth` (Duplicate/Repeat)
1. **Why free-running native capture alone cannot replace teacher-forced gold supervision:** Unmodified free-running `model.infer` visits hidden states along the model's *own* greedy prefix $\hat{y}_{<t}$ (241 tokens on `T1-p0`), not along the gold printed transcript $y^*_{<t}$ (~366 tokens). Supervising shifted gold printed tokens $y^*_t$ (`t = 0..|y*|-1`, ending with `EOS = 1`) requires feeding shifted gold prefix $y^*_{<t}$ step-by-step through the authentic native prefill + DASH decode path, computing weighted CE loss on **unmasked** `HeadSidecar(h_t)` scores against $y^*_t$ (guards `_uocr_no_repeat_ngram` $\to$ `_uocr_page_count_guard` apply strictly to free-running inference and replay diagnostics, **never** masking supervised CE loss).
2. **Actionable conditions for Claude to qualify `Q-fit` (training gate):**
   - **Path A (Strict bit-exactness restored):** If warm `qualify-stock` passes `G1–G4` on `c016e92c`, OR a versioned candidate enabling PyTorch/cuDNN determinism flags passes `G1–G4` (`100%`), `Q-fit` qualifies directly under the existing strict `Claim F3` contract.
   - **Path B (Only if native CUDA kernels prove irreducibly 1-ULP non-deterministic even on `S1` vs `S2`):** Do **not** weaken `G3` post-hoc on `c016e92c`. Instead, submit a **versioned reviewed candidate** implementing: (i) read-only `model.model.norm` feature capture inside unmodified `model.infer` + unified single-code-path teacher-forcing (`tf_pass` sharing the exact native step loop), (ii) a **bounded feature-equivalence gate** proving `max_t |h_tf(t) - h_infer_1(t)| <= max_t |h_infer_2(t) - h_infer_1(t)|` (zero systematic `tf_pass` bias beyond native run-to-run jitter) and verifying every replay argmax flip has near-zero top-2 logit margin, (iii) an **image-ablation negative control** (blank/permuted image produces materially different `h_t` and loss, proving authentic image conditioning), (iv) unchanged gradient/reload/base-weight checks, and (v) explicit repeatability reporting for frozen vs fitted free-running `model.infer`.
3. **Separate gate for `Q-depth` (`qualify-depth`, `qualify-fitted-depth`, held-out duplicate/repeat):**
   - **Do NOT relax Paper I Theorem 2 (`F1` / `D0–D6`).** Duplicate equivalence requires bit-exact whole-output and committed-state equality (`P == O == D`, `h0 == h1`, `rollbacks == 0`, non-vacuous `n_selected > 0`). If native prefill has run-to-run jitter that determinism flags cannot eliminate, `Q-depth` remains **HELD / INADMISSIBLE** while `Q-fit` proceeds independently via stock-only evaluation.

---

## 5. Frozen `scorer_v1_1.py` vs Emitted Native `wp49-raw/1` Mechanical Transport Audit

Checked mechanically in `verify_smoke_diagnosis_cpu.py` against exact `c016e92c/native.py:297-342` row conventions and `conditions.json` (`cold_load_s = 13.2929 s`):
- **Held-out `predict` (`label="H"`, unique `(checkpoint, arm, page_id)` + `warm=False` warmup) & `fit` validation (`label="V"`, `theta0-stock` / `fitted-k8` / `fitted-k16`):** **ZERO mechanical transport mismatch** (`predict_heldout_transport_ok = true`, `fit_val_transport_ok = true`). Warm-ups are excluded cleanly, `worker.json["load"]["cold_load_s"]` attaches cleanly, `raw_text_sha256` / `token_ids_sha256` compute deterministically, `length`/`error`/empty outputs map to `Fl`, and non-vacuous F1 parity works cleanly.
- **Three dev-only transport nuances (zero impact on held-out `predict`, noted so no tooling surprise occurs on dev logs):**
  1. `smoke` writes `warm = false` (`native.py:476`), which `scorer_v1_1` maps to `phase = "warmup"` (`smoke_adapter_errors = []`); inspecting `smoke/raw.jsonl` via `scorer_v1_1` requires `--phase warmup`.
  2. `qualify-stock` (`S1`, `S2` on identical `(theta0-stock, stock, T1-p0)`) and `qualify-depth` (`D` `field-v1`, `Dfixed` `fixed-1-2` on identical `(theta0-stock, duplicate, T1-p0)`) emit multiple rows sharing `(checkpoint, arm, page_id)` differentiated only by `label`/`selector`. `scorer_v1_1` strictly rejects duplicate `(checkpoint, arm, page_id)` keys (`ValueError: 0 schema errors, 1 duplicates`), which is desirable for held-out `predict`; any dev qualification audit with `scorer_v1_1` must filter by `label`/`selector` first.
  3. Author's dev `fixtures-v2/truth/*.json` stores one JSON per page (`wp49-truth/1`), whereas `scorer_v1_1` consumes a single combined `truth.json` (matching held-out `sealed/truth.json` natively).
