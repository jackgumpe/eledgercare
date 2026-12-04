# WP-0049 · Does supervised fitting, or one output-fed final block, change literal field decisions?

**Status: executable candidate with private CPU fixtures and CPU unit contracts. No native measurement exists.** Every quantity below that would come from the Baidu reader is unmeasured until a coordinator-bound lease runs the named phase. Author eld-owner-probe, Claude Opus 5.5 (`claude-opus-5-5`), high requested. Next verifier eld-rd-reviewer (Gemini).

## 1. Question, mechanism and baseline

The reader is the pinned Baidu Unlimited-OCR-2 checkpoint at revision `04809669…` with the Q0 call path. Paper I (WP-0048) supplies the notation: $L=12$ decoder blocks, width $d=1280$, vocabulary $|\mathcal V|=129\,280$, a final RMS norm $N$ and an untied bf16 head $W$. Greedy decoding picks the earliest maximiser of the deciding scores, which are the raw scores $s=\mathrm{float}(W N(x^L_t))$ after the native no-repeat-35-gram and page-count guards.

The packet asks two separate questions.

* **Q-fit.** Does a conventional supervised fit at stock depth change exact postings of two printed fields, `Reference` (four digits, leading zeros allowed) and `Amount` (a dollar literal with two decimals), on fresh synthetic transaction pages? The comparator is the frozen reader $\theta_0$ on the identical free-running path.
* **Q-depth.** At a fixed checkpoint, does re-applying the final block to its own output at selected positions (the *repeat*, Paper I Def. 3) recover more fields than it damages? The comparator is the stock arm. The control is a *duplicate* with the same physical call count and a known null outcome.

The stock arm in both comparisons is the unmodified native `model.infer`. Nothing is installed for it.

## 2. The fitted parameterisation and its guarantees

Let $h_t=N(x^L_t)\in\mathbb R^{d}$ be the native post-norm feature, which is the decoder's `last_hidden_state`. The fitted head is

$$s^{\psi}(h)=\mathrm{float}(Wh)+\tfrac{\alpha}{r}\,B\,(A\,\mathrm{float}(h)),\qquad A\in\mathbb R^{r\times d},\;B\in\mathbb R^{|\mathcal V|\times r},$$

with FP32 $\psi=(A,B)$, $r=16$ and $\alpha=16$. $A$ is initialised from $\mathcal N(0,1/d)$ with CPU seed 49, and $B=0$. The backbone, vision encoder and $W$ are frozen. The fitted reader is the same `model.infer` call with `model.lm_head` replaced by this module (`sidecar.py`). The native loop's `.float()` is then a no-op on an FP32 tensor.

**Claim F1 (θ0 identity).** If $B=0$ and $h$ is finite, then $s^\psi(h)=\mathrm{float}(Wh)$ elementwise, so greedy decoding is unchanged. *Proof.* $B(Ah)=0$ exactly because every term is $0\cdot$finite. In IEEE arithmetic $x+0=x$ for every $x$ except $-0+0=+0$, which compares equal and leaves the argmax order intact. *Boundary.* A non-finite $h$ gives $0\cdot\infty=\mathrm{NaN}$. Gate G4 checks `torch.equal` on real features, and gate G2 checks whole-document token equality.

**Claim F2 (gradient at θ0).** For the weighted loss $\ell=\sum_t\lambda_t\,\mathrm{CE}(s^\psi(h_t),y_t)/\sum_t\lambda_t$ with $g_t=\mathrm{softmax}(s_t)-e_{y_t}$,
$$\partial\ell/\partial B=\tfrac{\alpha}{r}\textstyle\sum_t\lambda_t\, g_t\,(Ah_t)^\top/\sum\lambda,\qquad \partial\ell/\partial A=\tfrac{\alpha}{r}\textstyle\sum_t\lambda_t\,B^\top g_t\,h_t^\top/\sum\lambda .$$
At $B=0$ the $A$-gradient is exactly zero. The $B$-gradient is nonzero unless every weighted token already has probability 1 or $Ah_t=0$. Because the features are detached, autograd over cached $h_t$ gives the exact gradient of the teacher-forced loss with respect to $\psi$.

*Worked example.* Take $d=2$, $|\mathcal V|=3$, $r=1$, $\alpha/r=1$, $A=(1,0)$, $h=(2,1)$, raw scores $(1,0,0)$ and gold token 1. Then $p=(0.5761,0.2119,0.2119)$, $Ah=2$ and $\partial\ell/\partial B=2(p-e_1)=(1.1522,-1.5762,0.4238)$. One plain-gradient step of size $\eta$ changes the scores by $-4\eta(p-e_1)$, so the gold score rises by $3.152\eta$. The CPU test checks that $\lVert\nabla A\rVert=0$ and $\lVert\nabla B\rVert>0$ at update 1, that the loss decreases, that the frozen weights do not change, and that checksummed save/reload reproduces the effect.

**Recipe (single, fixed, `sidecar.RECIPE`).**

* Objective: Paper I Eq. (L_S) with equal family weights and length-normalised documents.
* Token weights: $\lambda=4$ on assigned field-value tokens, $\lambda=0$ on box-coordinate tokens, $\lambda=1$ on all other tokens including EOS.
* Batch: all 16 training documents in every update, so the updates are deterministic with no sampling.
* Optimiser: 16 AdamW updates (β 0.9/0.999, ε 1e-8, no weight decay), lr 5e-3 with 2 warm-up updates then cosine decay to 5e-4, gradient clip 1.0.
* Checkpoints: after updates 8 and 16.
* Selector: the checkpoint with the highest equal-family validation exact-field rate under free-running stock decoding, with ties going to the earlier checkpoint. Validation teacher-forced loss is reported beside it, following Paper I Prop. "Loss and the field-local decision".

The box tokens get $\lambda=0$ because 5172 of the 8048 target tokens (64%) are coordinates, and my 0–999 box convention ($\lfloor 1000\,\mathrm{px}/\mathrm{size}\rfloor$ on ink boxes) is an uncalibrated assumption. The boxes still appear in the forced prefix, so later features see native-format context. The learning rate was fixed a priori and not tuned. A null result therefore says nothing about other rates.

**Claim F3 (teacher-forced features are decode states).** `native.Worker.tf_pass` executes the same statements as `_uocr_generate`: `_uocr_build_inputs`, `configure_dash_inference`, a `DynamicCache` prefill with images, and one `model.model` step per token at position $S+t$. The only difference is that it feeds the gold token instead of the argmax. Under full step determinism (Paper I D1), the features along a token sequence therefore equal the free-running features along that sequence. *Decisive observation.* Gate G3 replays the stock arm's own tokens and requires every guarded argmax, including EOS, to match. A mismatch refutes F3 for that run and blocks the fit.

## 3. The repeat, the duplicate and why the snapshot is complete

At decode step $k$ the native loop calls `layers[11].forward` with $a_t$, the token's final-block input. Under the inference path (`_INFER`), `_dash_decode_forward` writes exactly three cache slots. Each write *reassigns* the slot with a new tensor:

1. `cache.key_cache[11]` and `cache.value_cache[11]` via `torch.cat` in `DynamicCache.update`. `_seen_tokens` advances only for layer 0.
2. `cache._dash_idx_k[11]` via `torch.cat`.
3. `cache._page_rope_state[11]['page'|'tok']` via `torch.where` in `_main_rope_coords`.

The MoE gate and experts hold no state in evaluation mode. The decode function writes no module attribute. `StaticSourceBindings` asserts each of these facts against the pinned source bytes.

**Claim D (private branches).** Holding references to the three old objects is a complete private copy $\mathrm{cp}(C^L_{<t})$, and restoring the references discards a branch's writes. The `FinalBlockController` (`depth.py`) implements Paper I Def. 3:

* **duplicate:** call($a_t$), restore, call($a_t$), commit branch $b^*=1$.
* **repeat:** call($a_t$) giving the block output $h^{(0)}$, restore, call($h^{(0)}$), commit $(y,\kappa^{(1)})$ with $y$ chosen from $N(h^{(1)})$.
* **rollback:** a non-finite or failed second branch restores the post-branch-0 references, which commits the stock tuple (P3).

The second call sees the same position ids, page-rope state, `_dash_dec_allow` and `_sparse_source_input_ids`, because the model sets them before any layer runs (Lemma "type compatibility", (iii)). Paper I Thm "duplicate equivalence" then predicts stock = duplicate on every token, committed entry and stop.

*Counterexample with power.* On a two-layer CPU mock with the same write pattern, disabling `restore` reproduces Paper I's shared-cache defect: the final-layer cache grows by two entries per selected step. Both the one-entry check and the parity check catch it. With `restore` enabled, the duplicate's tokens, K/V, index keys and rope state equal the stock run's.

The mock also caught a real defect in this candidate before any device use. `remove()` compared a fresh bound method by identity, so the wrapper would have stayed installed into later "stock" calls. The fix keeps the installed object and verifies that it was removed.

**Selectors (decision-time, committed history only, so Paper I D3 holds).**

* `field-v1` (primary): decode call $k$ is selected iff the decoded last 32 committed tokens contain a whole-word `Reference` or `Amount`, and the text after the last occurrence has at most one newline-or-`</td>` and at most 64 characters. This covers a label's own block, the next block's box and its value, including the closing delimiter.
* `fixed-1-2`: decode calls 1 and 2. This selector is used for parity only.

The selectors are exact functions of emitted tokens. They use no label truth, test outcomes or other arms.

**Cost.** The native loop runs $1+T$ final-block calls for $T$ emitted tokens: one prefill plus one per appended token. The duplicate and repeat run $1+T+n_P$. The controller counts calls directly. For the stock arm the count is derived from source, and the row records that basis.

## 4. Data, families and sampling limits

`fixtures.py` renders 2550×3300 RGB US-Letter pages at 300 dpi with Windows system sans fonts, which are recorded by SHA-256. The PNGs stay private. Each page has a sans-serif top heading, two columns of label/value pairs (borderless or horizontally ruled), exactly one `Reference` and one `Amount` label, distractor labels that never contain either label word, and a footer line. Distractors include four-digit codes (`Batch`, `Ticket`, `Approval`, `Store`) and dollar literals (`Fee`), which have the same shapes as the field values, so binding is not trivial.

| Family | Split | Font | Heading | Rules | Suffix | Ref/Amt column | Rows |
|---|---|---|---|---|---|---|---|
| T1 | train ×4 | Arial | left + subtitle | none | `:` | L/R | 4 |
| T2 | train ×4 | Verdana | centred | ruled | – | R/L | 4 |
| T3 | train ×4 | Tahoma | left + subtitle | ruled | `:` | L/L | 5 |
| T4 | train ×4 | Segoe UI | centred + subtitle | none | – | R/R | 5 |
| V1 | val ×3 | Calibri | left | ruled | `:` | L/R | 3 |
| V2 | val ×3 | Trebuchet | centred + subtitle | none | `:` | R/L | 4 |

The family is the source group. Training and validation share no font, and no full design combination appears in both splits. All six families come from one author's generator, so they sample a narrow, authored design space. Validation measures transfer across these designs, not across real documents. The reviewer designs the held-out test layout mechanisms independently, and I have not seen them. With 6 held-out families and 2 fields each, Paper I Prop. "Hoeffding intervals" gives a half-width above 1, so no interval is informative. The pilot can report direction, transitions and harms only.

Targets use the native serialisation observed in Q0 F01: `<PAGE><BLOCK>type[x1, y1, x2, y2]<FORK>text`, with blocks joined by newlines, no trailing newline, then EOS. The reading order is heading, subtitle, the left column row by row (label block, then value block), the right column, then the footer. On the Q0 F01 output, the canonical tokenizer encoding reproduces all 1122 native ids. On F07 it diverges at index 1140 (`x|fac` versus `xf|ac`), so canonical targets are a modelling choice. The 8048 target tokens include 154 field-value tokens.

## 5. Hypotheses, estimands and decision rules

| | H-fit | H-rep(θ) |
|---|---|---|
| Comparator → treatment | θ0 stock → fitted stock | stock → repeat at the same θ ∈ {θ0, fitted} |
| Unit, denominator | assigned field; all 12 fields of 6 held-out families in every arm | same |
| Metric | exact correct posting $Y=\mathbb 1[O=C]$; pooled $(R-G)/N$ and equal-family mean $\bar D$ | same |
| Failures/abstentions | stay in $N$ as not exact; full 4×4 table C/X/A/F | same |
| Pilot rule (descriptive) | favourable only if $R>G$ and zero new wrong posts (→X); harm signal if any new X or $G>R$ | interpretable only if every held-out duplicate equals its stock arm (F1) and qualify-depth D0–D6 pass; then same rule |
| Falsifier | any new wrong post refutes "no harm" for this design; $R\le G$ refutes "net recovery" here | same; a duplicate mismatch refutes the implementation premises, and no efficacy statement follows |

Wrong values, coverage, changed-string-same-correctness, sign-test p-values, per-family $D_f$, warm synchronised wall time per page, cold load time, and torch allocator peaks (allocated and reserved, in bytes) are reported for every arm. A recurrence failure leaves H-fit fully open, because the fit never executes the repeat.

## 6. The smallest discriminating sequence (phases, gates, commands)

Every phase runs from this worktree on a clean committed candidate. The coordinator computes the plan digest, publishes `docs/coordination/WP-0049/device-release.json` on `coordination/bootstrap` with `{owner: eld-coordinator, packet: WP-0049, phase, plan_sha256, candidate, uuid, lease_id, start_utc, end_utc, observed_ownership: true, allowed_resident_pids, driver_version}` (a single object or `{"releases": [...]}`), and launches. Parent and child both re-check the release.

```text
PY=C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe
cd C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-author
%PY% -B -s docs\research\WP-0049\cli.py plan qualify-stock --attempt 1      # prints plan_sha256 (CPU only)
%PY% -B -s docs\research\WP-0049\cli.py launch qualify-stock --attempt 1    # 9 passes, 1800 s
%PY% -B -s docs\research\WP-0049\cli.py launch fit --attempt 1              # 41 passes, 5400 s; needs G1-G4
%PY% -B -s docs\research\WP-0049\cli.py launch qualify-depth --attempt 1    # 10 passes, 1800 s; independent of fit
%PY% -B -s docs\research\WP-0049\cli.py launch predict --attempt 1 --input <blind dir> ^
     --fitted <runs\fit-01\sidecar-00KK.safetensors> --fitted-sha256 <fit.json selected.sha256>   # 37 passes, 3600 s
python -B -s docs\research\WP-0049\cli.py score --pred <runs\predict-01\raw.jsonl> --truth <truth> --out <file>
```

Run `plan` before every `launch` with identical arguments. The predict plan commits to `pages.json` and every PNG's SHA-256.

**Budgets.** 97 page passes out of the packet's 120, leaving 23 for retries (at most 3 attempts per gate). The phase wall limits sum to 3.5 h of the 4 h ceiling. Other limits:

* torch allocator: 10 GiB via `set_per_process_memory_fraction`; peak reserved is checked after every call.
* device memory: at least 12 GiB free at start and 2 GiB during, polled with nvidia-smi every 10 s, together with a census of resident processes.
* host RSS: 15 GiB.
* disk: at least 4 GiB free at start and 2 GiB during; run outputs of at most 256 MiB, or 1 GiB for fit.
* output volume: an estimated total under 100 MiB (17 MB of checkpoints, about 2.2 MB of PNGs, small JSONL), well under the 10 GiB growth ceiling.

All of these are policy bounds, not measured costs. Model weights are read in place from Q0 and never copied. HF, CUDA, torch and temp caches go to the run directory.

**Blind interface.** The input directory holds `pages.json = {"pages":[{"id":"…","image":"<basename>.png"}]}` and the PNGs only. The output is `RUN/raw.jsonl`, schema `wp49-raw/1`, one row per call, with these fields:

* `page_id`, `image`, `image_sha256`, `image_size`, `arm` (stock, duplicate, repeat, observe), `checkpoint` (`theta0-stock`, `theta0-sidecar`, `fitted`, `fitted-kN`), `checkpoint_sha256`, `selector`, `label`, `call_index`, `warm`, `kwargs`
* `status` (ok, length, error), `error`, `finish_reason`, `raw_text`, `token_ids`, `n_tokens`, `prompt_tokens`, `prompt_sha256`, `expected_pages`, `num_pages_out`
* `wall_s` (synchronised before and after), `native_time_s`, `native_prefill_s`, `peak_allocated_bytes`, `peak_reserved_bytes`, `device_free_after`
* `model_forward_calls`, `final_block_calls`, `final_block_basis`
* controller arms add `depth` with these fields:
  * `final_block_calls`, `n_selected`, `rollbacks`, `calls_identity`, `branch_equal_all`, `one_entry_per_position`, `alias_restored_all`
  * per selected position: `k`, `pos`, `token_in`, digests of branch outputs and committed K/V/index slots, rope `[tok, page]`, `raw0`/`raw1` (pre-guard winner and margin), and `deciding` (post-guard winner, chosen token, margin, masked count).

Rows with `warm=false` are excluded warm-ups. The truth for `score` is either the author's truth directory or `{"pages": {id: {"family": …, "fields": {"Reference": …, "Amount": …}}}}`.

## 7. What was observed, what is conditional and what is open

* **Observed on CPU (this candidate):**
  * Fixture determinism: a re-render reproduces all 22 PNG/truth/target digests.
  * Every page has exactly one instance of each label and each value printed once. The blind `pages.json` files contain only `id` and `image`.
  * The author scorer posts all 44 target-transcript fields correctly and handles 9 constructed structures plus failure cases.
  * The Paper I worked accounting example reproduces exactly: $R=4$, $G=2$, $\hat\Delta=1/6$, $\bar D=3/8$, 2 new wrong posts, sign-test p-values 9/256 and 5/16.
  * Sidecar F1/F2 hold on CPU, and the controller contracts pass on the mock.
  * Static bindings hold on the pinned source bytes.
  * The plan digest is deterministic, and admission refuses without a release.
* **Conditional:** F3 depends on G3; Claim D on the live device depends on D0–D6. The canonical-target choice and the box convention are assumptions. Qualification measures box agreement (`score` → `box_agreement`) as a diagnostic.
* **Open (unmeasured):** every native token, timing, memory figure, gradient on real features, fit effect and repeat effect.

## 8. Successor amendments 1–2 (supersede §6 commands and budgets; §1–§7 stay as submitted at 3d4b119c)

### 8.1 What changed, and why

| # | Premise in 3d4b119c | Changed premise | Consequence |
|---|---|---|---|
| A1 | The process `Popen` returned is the worker | The Q0 venv `python.exe` is a launcher. The coordinator observed supervisor → launcher → base interpreter. | `gate.classify` builds the owned set from psutil descendants created no earlier than the launcher whose exe is exactly the pinned base interpreter or the launcher. `verify_worker_identity` joins the worker's self-report (pid, create time, exe, parent) to that observation. RSS, device census and kill use the owned set; no process is admitted by name. No device lock is taken (the outer supervisor holds the mutex and job). |
| A2 | G3 assumed EOS = 1 | EOS is read from the tokenizer and must equal the targets' EOS. G3 needs a native stop, a replay of every emitted step plus the terminal step, guarded winners equal everywhere, and a terminal winner equal to the observed EOS. | A `length` stop or an incomplete replay fails G3 and is retained. Raw (pre-guard) agreement is reported, not gated. |
| A3 | One 6-arm predict matrix | Six predeclared matrices are assembled from independently admitted components (§8.3). | A failed or held depth gate never blocks the stock-depth comparison, and an unavailable fit never blocks frozen depth. Mixed outcomes in either direction are supported. |
| A4 | Depth qualification at θ0 only | `qualify-fitted-depth` runs the same gates at the frozen fitted checkpoint. | A fitted repeat can enter held-out only through its own receipt. |
| A5 | `branch_equal_all` was vacuously true with no selections, and parity omitted fields | Summaries are non-vacuous. D2 is position-matched. Held-out parity separates whole output, committed state vs branch 0, raw winners, operator facts and selections. | See §8.2. |
| A6 | `probe.last` was attached after truncation; branch validity used block output only | No deciding facts are attached to a never-scored step. Validity requires a finite block output and finite post-norm head scores. Branch-1 failure rolls back with provenance; failure of both branches halts. Winners use `argmax` (first maximum). At most 96 positions are selected per page. | D6 cannot read stale scores, and NaN cannot enter JSON. |
| A7 | The author scorer posted repeated identical labels | Every label sighting counts. More than one sighting abstains (`duplicate_label`), as do a label without a value and a value bound to both fields. B5 adds stacked lines inside a block. | All 44 target fields stay C. The fit-01 validation counts are unchanged (§8.5). The reviewer's scorer still governs held-out. |
| A8 | `fit` was re-runnable | The fit ran once at c016e92c (fit-01; k=8, `e66457db…`) and `cli.plan` refuses `fit`. Prior stock and fit receipts are admitted from tree 76ac5eaf only through `receipts.inspect`, which checks the bound digest and the actual gate contents. | No rerun or reselection is possible from this tree. |
| A9 | — | Added `smoke-depth`: a measurement-first 2-pass diagnostic (warm-up plus one θ0 duplicate). | A controller failure surfaces in minutes, before the 10-pass qualification. |
| A10 | — | Added `recheck`: one page (the first committed page), bound to the primary predict plan and the coordinator freeze receipt, under its own lease and run directory, with label `RC`. | The recheck is never counted in the primary estimate. Scope `stock` prioritises the two stock checkpoints when passes are short. |
| A11 | Packet usage was not enforced across runs | `within_packet` charges every run directory (its full ceiling if receipts are missing). Until a predict has finished, development phases must also leave room for the primary stock block (§8.4). | Depth work can never consume the stock-depth comparison. |
| A12 | Receipts recorded no inner runtime | `worker-identity.json` records pid, ppid, exe, create time, `sys.executable`, `_base_executable`, prefix, parent/grandparent, venv relation and the effective `PATHEXT`, `PATH`, `CUDA_VISIBLE_DEVICES` and thread variables. `worker.json["load"]` records the CUDA device name, UUID, capability and cuDNN flags. | Coordinator c016 contribution (attributed): BF16 byte hashing, worker ancestry join, deterministic environment propagation. |

### 8.2 Duplicate parity: what is proved, what is measured, and where

**Notation.** For a decode position $t$, write $C_{<t}$ for the committed layer-11 state before $t$. It consists of the key and value caches, `_dash_idx_k[11]` and `_page_rope_state[11]`. Write $a_t$ for the final-block input, $B$ for the final block, and $P\subseteq\{0,\dots,T-1\}$ for the selected decode calls. The duplicate computes:

* $(h^{(0)},\kappa^{(0)})=B(a_t;C_{<t})$;
* then restores $C_{<t}$ (the snapshot is a complete private copy because every write is a reassignment; §3);
* then $(h^{(1)},\kappa^{(1)})=B(a_t;C_{<t})$, and commits $\kappa^{(1)}$.

**Claim P (conditional).** Suppose:

1. at every $t\in P$, $h^{(1)}=h^{(0)}$ and $\kappa^{(1)}=\kappa^{(0)}$ bitwise (D3, measured on every page and arm);
2. the stock run at the same weights is reproducible call to call (G1, measured on development).

Then the duplicate's committed state at each selected $t$ equals the stock run's committed state at $t$, and its whole output equals the stock output.

*Proof sketch.* Induct on $t$. Assume equal committed states and tokens before $t$. If $t\notin P$, both runs make the identical single call. If $t\in P$, branch 0 is that same stock call, by 2. By 1, the committed $\kappa^{(1)}$ equals $\kappa^{(0)}$, and $h^{(1)}$ equals the stock output. The head and guards are then identical, so the next token is equal. ∎

**Boundary.** If premise 2 fails (run-to-run nondeterminism), whole-output inequality between two runs says nothing about the controller. That is why D2 compares the duplicate against an **observer** run, a single stock call that records the same digests. The development gates measure the full chain:

* D0: observer = stock;
* D1: duplicate = stock;
* D2: the duplicate's $[(k,\text{token}_\text{in},\text{pos},\kappa)]$ list equals the observer's and is non-empty.

In held-out runs there is no observer. Parity there consists of:

* whole output (measured);
* committed state vs branch 0 (measured);
* raw winners (measured);
* zero rollbacks;
* the call increment $=|P|$.

`committed_vs_stock_run` is labelled "not observed held-out (development D2 only)".

**Worked example (CPU, `NativePureGates`).** Two pages each with one selection $(k{=}4,\text{token}{=}7,\text{pos}{=}300)$ pass D0–D7. The following variants are rejected:

* the same rows with $|P|=0$ fail D0, D2, D3 and D5;
* changing one committed K digest fails D2;
* one extra physical call fails D4;
* equal ids but different text fails D1.

**Counterexample guarded.** A duplicate with $|P|=0$ is output-identical to stock for trivial reasons. 3d4b119c scored it as a parity pass; this tree reports `repeat_interpretable=false` for that checkpoint unless some page has $|P|>0$.

### 8.3 Matrices, receipts, schedule and passes

Let $n=6$ pages and $W=1$ warm-up.

| Matrix | Stock arms | Depth arms | Required receipts | Passes $=W+n\cdot(\text{arms})$ |
|---|---|---|---|---|
| `stock` | θ0 | — | stock_qual | 7 |
| `conventional` | θ0, fitted | — | stock_qual, fit_receipt | 13 |
| `frozen` | θ0 | θ0 dup/rep | stock_qual, depth_qual | 19 |
| `fit-and-frozen-depth` | θ0, fitted | θ0 dup/rep | + fit_receipt, depth_qual | 25 |
| `fit-and-fitted-depth` | θ0, fitted | fitted dup/rep | + fit_receipt, fitted_depth_qual | 25 |
| `full` | θ0, fitted | both | all four | 37 |

The schedule runs the stock block first (every admitted checkpoint's stock arm on all six pages in `pages.json` order), then the depth block. A row-level failure (error, halt or truncation) is recorded and the schedule continues. Only safety stops end a run: the pass budget, the device-free floor or the allocator high-water mark. Rows already written persist. `predict.json` is written in `finally`.

The coordinator chooses the largest matrix whose receipts all passed, **before** the single blind opening. The main schedule needs exactly the six committed pages. No interim held-out output is scored or used for tuning.

### 8.4 Packet arithmetic

**Used at c016** (coordinator returns):

* smoke-01: 2 passes / 108.4 s;
* qualify-stock-01: 9 passes / 262.4 s;
* fit-01: 41 passes / 1293.4 s.

That totals **52 passes / 1664.2 s**.

**Planned remainder** (at most): smoke-depth 2, qualify-depth 10, qualify-fitted-depth 9, predict 37 and recheck 7. That is 65 passes, so the packet total is 117 ≤ 120.

**Wall ceilings** for the remainder are 600 + 1500 + 1500 + 3600 + 600 s. Added to the 1664.2 s already used, that is 9464 s ≤ 14 400 s. The blind-run wall cap is $\min(\text{ceiling}, 600+90\cdot\text{passes})$, so a `conventional` predict plans 1770 s.

**Reserve rule.** Before a predict has finished, a development phase starts only if

$$u+c+13\le120 \quad\text{and}\quad u_s+c_s+1800\le14\,400,$$

where $u$ and $u_s$ are the passes and seconds used so far, and $c$ and $c_s$ are the phase's ceilings. For example, three qualify-depth attempts and three qualify-fitted-depth attempts would use $52+30+27=109$ passes. The third fitted attempt is then refused, because $82+9+13>120$, while `conventional` (13 passes) stays available.

### 8.5 Observed, conditional and open (as of this candidate)

**Observed (coordinator-published records at c550d268, all from source c016e92c)**

* smoke-01 matched 239/242 replay steps: 241 emitted tokens plus EOS, terminal winner = EOS, G4-like true. This negative result is retained. Its cause is **not established**.
* qualify-stock-01 passed G1–G4, with 242/242 (T1-p0) and 223/223 (T3-p0) guarded and raw steps.
* fit-01 passed all 6 integrity and gradient checks; the base was unchanged.
* Validation equal-family exact rate was θ0 12/12, k8 11/12 and k16 9/12. k=8 was selected and frozen (`e66457db…`). Teacher-forced validation loss fell, from 0.0132 to 0.0049 (k8) and 0.0046 (k16), while free-running exactness did not improve.

**Observed on CPU (this tree)**

* All 26 CPU contracts (`cli.py check`) pass.
* The prior c016 receipts are admitted by digest and gate contents.
* Author scorer v2 rescoring of the fit-01 validation rows reproduces 12/12, 11/12 and 9/12. Abstention reasons change from `missing` to `label_without_value` for k16; the counts are identical to v1.

**Conditional**

* The meaning of any held-out repeat contrast depends on D0–D7 at its checkpoint and on held-out duplicate parity.
* The fit effect is a single-recipe, single-seed pilot on authored families (see the reviewer's fixed-design caveat).

**Open**

* Every depth measurement on the device.
* The cause of the cold-smoke 3/242 disagreement.
* All held-out outcomes.

**Timing scope of a row**

* `wall_s` is CUDA-synchronised around `model.infer`. It includes native preprocessing, prefill, decode, guards, the file-backed streamer and controller bookkeeping.
* `depth.bookkeeping_s` separates the instrumentation, including the device-to-host digest copies that synchronise CUDA.
* `image_open_s` (PNG read and decode), `cold_load_s` and the warm-up row are excluded.
* Order effects are visible through `call_index` and `schedule_position`. The stock block always precedes the depth block.

### 8.6 Commands (run by the coordinator in the isolated native worktree at this exact candidate)

```text
PY=C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe
R=C:\Users\jackg\eLedgerCare-Speed\WP-0049\author\runs
F=--fitted %R%\fit-01\sidecar-0008.safetensors --fitted-sha256 e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d --fit-receipt %R%\fit-01\fit.json
%PY% -B -s docs\research\WP-0049\cli.py plan smoke-depth --attempt 1                      # optional diagnostic, 2 passes, 600 s
%PY% -B -s docs\research\WP-0049\cli.py plan qualify-depth --attempt 1                    # theta0 D0-D7, 10 passes, 1500 s
%PY% -B -s docs\research\WP-0049\cli.py plan qualify-fitted-depth --attempt 1 %F%         # fitted D0-D7, 9 passes, 1500 s
%PY% -B -s docs\research\WP-0049\cli.py plan predict --attempt 1 --input <sealed\input> --stock-qual %R%\qualify-stock-01\qualify-stock.json --matrix <M> [receipts for M]
     M=stock                                        (no further flags)
     M=conventional                                 %F%
     M=frozen                                       --depth-qual %R%\qualify-depth-01\qualify-depth.json
     M=fit-and-frozen-depth                         %F% --depth-qual ...
     M=fit-and-fitted-depth                         %F% --fitted-depth-qual %R%\qualify-fitted-depth-01\qualify-fitted-depth.json
     M=full                                         %F% --depth-qual ... --fitted-depth-qual ...
%PY% -B -s docs\research\WP-0049\cli.py plan recheck --attempt 1 --input <sealed\input> --page <first page id> --prior-plan %R%\predict-01\plan.json --prior-freeze <coordinator freeze receipt> [--scope stock]
```

Replace `plan` with `launch` using identical arguments once the coordinator's release binds that plan digest. `python -B -s docs\research\WP-0049\cli.py check` runs the CPU contracts.

## 9. Amendment 3 · continuing the externally interrupted primary run (infrastructure only)

**Question.** The primary blind run `predict-01` (r4 = `001e1aa3`, tree `223e448a`, matrix `full`, 36 scheduled cells) was stopped from outside: the outer Windows job ended with `RuntimeError: other compute client encountered` after 409.078 s. It left no supervisor or worker receipt. The coordinator's interruption receipt (sha256 `69259582…99ee`) records 7 complete rows: the excluded warm-up and the stock cells of the first three pages (θ0 and fitted). Two questions follow:

* Can the run's resource charge be proven below the r4 fallback?
* Can the 30 remaining cells run unchanged, so the primary estimate is the planned one?

Nothing experimental changes:

* the model, frozen adapter (k=8, `e66457db…`), controller, selector and scorer;
* the D0–D7 and stock receipts;
* the matrix, the held-out page order and the cell assignment.

Completed cells are not decoded again, and no cell is dropped or chosen.

**The r4 fallback.** `gate.packet_usage` charges a run without receipts its full plan ceiling, 37 passes / 3600 s. With 73 finished passes, that gives 110 passes. A 31-pass continuation (30 cells plus a warm-up) would then be refused, because $110+31>120$. This charge stays in every ledger record as `fallback_charge`.

**Claim C (proven charge).** Let $r$ be the number of complete rows in the partial stream. If the premises below hold, the interrupted run started at most $r+1$ native passes.

*Premises.* Each is checked statically from the loaded r4 source by `continuation.source_premises()`, and its falsifier is tested.

* (P1) `Worker.call` increments the pass counter (`bump`) exactly once, before `model.infer`, and writes and flushes its row before returning. An exception inside `infer` becomes a row.
* (P2) `_blind` runs one warm-up and then one sequential `for` loop over `w.call`.
* (P3) `predict` consumes passes only through `_blind`.
* (P4) The native module contains no thread, process or async construct.
* (E) The outer job ended every process of the run, according to the external stop receipt.

*Argument.*

* By P1–P4, call $k+1$ cannot bump before call $k$ has returned, so its row was already flushed. At every instant, therefore, $\text{passes} \le \text{rows flushed}+1$.
* Flushed bytes are in the OS and survive process termination. Power was not lost.
* By (E), no pass started after the stop.
* The stream must be newline-framed, must hold `call_index` $1..r$ in exact schedule order, and must have the bound sha256 and byte count. Under those conditions, $r$ is exactly the number of completed calls, and at most one more was in flight.

*Worked example.* $r=7$ (warm-up plus 6 cells), so the charge is 8 passes. The charged wall time is 409.078 s, the outer job's measured elapsed time, which contains the supervisor's lifetime.

*Boundary and counterexample.*

* If any premise fails, the plan refuses and the fallback stands. Tests mutate each premise: a removed flush, a removed bump, a second loop, or an imported `threading`.
* A torn final line, a gap in `call_index`, cells out of schedule order, a warm-up on a held-out page, inner receipts that are present, or a digest mismatch also make the plan refuse.

*Unknowns.*

* Whether call 8 actually started. It is charged as started and recorded as an event.
* The original process's postflight and post-run weight check.

**Durable starts for any later interruption.** A continuation installs a wrapper around the unchanged `Worker.call`. Before the native call it appends a start event (`wp49-call-start/1`: `call_index`, cell, label, monotonic and UTC time) and runs flush plus `fsync`. After the call it fsyncs the row file. An interrupted continuation is therefore charged exactly its logged starts, with the wall ceiling, because no end time exists. Its in-flight call is recorded as an event. Up to 3 attempts can continue the same remaining suffix. Each later attempt pays one more warm-up.

**Budget (passes / seconds).**

| run | reserved (plan) | measured | charged maximum | r4 fallback |
|---|---|---|---|---|
| finished development runs | – | 73 (coordinator ledger) | 73 | 73 |
| predict-01 (interrupted) | 37 / 3600 | 7 rows flushed; outer 409.078 s | 8 / 409.078 | 37 / 3600 |
| predict-resume-01 (31 = warm-up + 30) | 31 / 3390 | at run | ≤ 31 / ≤ 3390 | 31 / 3390 |
| recheck-01 (first page, `all`) | 7 / 600 | at run | ≤ 7 / 600 | 7 / 600 |
| **total** | | | **119 ≤ 120** | 148 |

The wall time stays within 14 400 s even if the three development runs after c016 are charged their full ceilings: $1664.2+600+1500+1500+409.1+3390+600 = 9663.3$ s.

If `predict-resume-01` is interrupted after $j$ cells with one call in flight, it is charged $j+2$ passes. Its successor then plans $31-j$. The total before any recheck is 114 for every $j$, so the full one-page recheck ($114+7=121$) is refused. That is the exact limit. A `--scope stock` recheck (3 passes, total 117) still fits. Every interrupted attempt is charged its 3390 s wall ceiling, so the ledger may refuse a third attempt on wall time. No waiver is applied; the ledger decides at launch.

**Process boundary and its effect.**

* The restored stream holds segment 0 (the original process: cold load, warm-up, and the 6 stock cells of pages 1–3) and then segment 1 (a fresh process).
* Segment 1 hashes the full weights before a cold load, runs a new excluded warm-up, then runs the 30 remaining cells. They are the stock cells of pages 4–6 and every depth cell.
* For pages 1–3, the stock arm and the duplicate/repeat arms therefore come from different processes. `assemble` lists these six page|checkpoint pairs.
* The held-out whole-output duplicate parity of those pairs is a cross-process comparison. The cold smoke run showed one condition-dependent disagreement (3/242) whose cause is open.
* Reports must therefore stratify parity and contrasts by this split. No gate or decision rule is changed.
* The first-page recheck under a separate lease decides it. A fresh-process stock decode of page 1 that equals segment 0 supports process-independence. A difference isolates the process effect from the controller.

**Restored stream (`assemble`, CPU only, exclusive create).** For each segment, in order, the stream contains:

1. a `wp49-segment/1` header: run, plan digest, raw digest and bytes, rows, cell range, reserved / measured / maximum / charge / fallback, and process boundary;
2. the run's `raw.jsonl` bytes, unchanged;
3. a `wp49-event/1` line for a charged call that left no row.

The assembly refuses unless every scheduled cell appears exactly once, in schedule order. Header and event lines carry no `label`, so the unchanged r4 `cli.py score --plan predict-01/plan.json --label H` scores each cell exactly once. This is tested on constructed rows. Nothing is scored before the coordinator freezes the whole restored stream.

**Source compatibility (checked at every plan).**

* The working bytes of `native.py`, `depth.py`, `sidecar.py`, `scorer.py`, `receipts.py`, `common.py`, `fixtures.py`, `cli.py`, `protocol.json`, `commitments/fixtures.json` and `tests/test_cpu.py` equal their r4 git objects.
* `gate.py` equals r4 plus exactly the optional `ledger=None` argument of `supervise`.
* The tracked file set is r4's plus the additive `continuation.py` and `tests/test_continuation.py`.
* Receipts are re-admitted with `receipts.inspect(..., current_tree = r4 tree)` and must equal those frozen in the primary plan.
* `predict-resume` is registered additively in `native.PHASE_FN` and uses the unchanged `native.main`: identity, admission, handshake, environment, full weight hash before load, postflight and `worker.json`.

**Commands (coordinator; native worktree at this exact candidate).**

```text
PY=C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe
R=C:\Users\jackg\eLedgerCare-Speed\WP-0049\author\runs
K=--prior-run %R%\predict-01 --interruption C:\Users\jackg\eLedgerCare-Speed\WP-0049\author\inputs\primary-interruption-metadata.json --interruption-sha256 6925958216ce4cc00bd707b672882e4b4b3bc43797acbd3bbe6e772c6c8599ee
%PY% -B -s docs\research\WP-0049\continuation.py plan predict-resume --attempt 1 %K%          # 31 passes, 3390 s; prints proof + ledger
   (only if attempt 1 is interrupted)  plan predict-resume --attempt 2 %K% --resume-run %R%\predict-resume-01
%PY% -B -s docs\research\WP-0049\continuation.py assemble %K% --resume-run %R%\predict-resume-01 --out <private\restored-predict.jsonl>
   coordinator freezes the restored stream (freeze_predictions.py) -> <freeze receipt>
%PY% -B -s docs\research\WP-0049\continuation.py plan recheck --attempt 1 %K% --resume-run %R%\predict-resume-01 --restored <private\restored-predict.jsonl> --prior-freeze <freeze receipt> --page <first committed page id> [--scope stock]
```

Replace `plan` with `launch` after the coordinator's release binds the printed `plan_sha256` (phase `predict-resume` or `recheck`). The release at `lease_commit` must hold exactly one `predict` release for the primary plan digest, and the freeze commit's `predict-freeze.json` must exist. The plan checks both by object id; it reads no freeze content. Resource watching remains the coordinator's, and every r4 guard against unapproved device processes is unchanged.

**Custody of this amendment.** The author read only `inputs/primary-interruption-metadata.json`. The author opened no prediction, raw transcript, blind PNG, truth, private score or outcome metadata, and ran no device work. The 9 new CPU contracts use synthetic ids, rows and receipts in private scratch. The plan and assemble validators read only structural keys of the frozen stream: schema, phase, label, page, checkpoint, arm, `call_index`, position and warm.

## Appendix · custody and incidents

**Areas.** Owned areas are `docs/research/WP-0049` and `C:/Users/jackg/eLedgerCare-Speed/WP-0049/author`. Private material lives at `fixtures-v2/`, which holds PNGs, truth, targets and the manifest (`42da5227…`). The public commitment is `commitments/fixtures.json`, which contains only hashes and family designs.

**Interpreter.** The CPU checks ran on the venv's base interpreter, CPython 3.12.10 (`C:/Users/jackg/AppData/Local/Programs/Python/Python312/python.exe`), with the read-only Q0 venv `site-packages` *appended* to `sys.path` and `-B` set, so no bytecode was written. Running the venv launcher needed an approval that this session could not obtain. Device phases must use the pinned venv interpreter, and `gate.admit` enforces that.

**Incident 1 (disclosed).** One train image from the first fixture build (`fixtures-v1`, manifest `25d92f1e…`, page T2-p0) was displayed to the author's model provider during a visual render check. v1 is retained unchanged as an exposed render-check set and is not used. v2 changes only the seed namespace and has never been displayed.

**Incident 2 (disclosed).** One CPU-check run assigned `CUDA_VISIBLE_DEVICES=""`. Windows deletes a variable assigned an empty string, so the test called `torch.cuda.is_available()` with the device visible, which queried the CUDA driver's device count. No tensor, model, context allocation or measurement followed. The tests now use `-1`, never call `is_available()`, and fail if CUDA becomes initialised.

**Unchanged.** No GPU work was leased or run. No model or model-code import, Q0 write, network access, held-out data, reviewer area or other project was touched.
