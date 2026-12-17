# WP-0064 Independent Graph, Equivalence, and Schedule Analysis

Can a resident Windows 11 worker running unmodified `baidu/Unlimited-OCR-2` at batch one, ordinary depth, and BF16 finish an identical ledger page earlier by removing the Mixture-of-Experts (MoE) host-count read (B), grouping or overlapping experts (C), or both (D), relative to native execution (A)? This blind-phase note was written without inspecting any other WP-0064 role or the external advisory. Every archive figure and synthetic check is reproduced offline by `docs/research/WP-0064/gemini/check.py` (Python 3.12 stdlib only, no timers or device queries).

**Main finding.** On the locked stack (`torch 2.13.0+cu130`, CUDA 13.0, `sm_120`, no `triton`, `flash_attn`, or `xformers`), B and C cannot be isolated in eager PyTorch without coupling extra launches, HBM traffic, or layout changes. Across 3,993 singleton MoE calls, profiled WP-0058 routed GPU work scales to only $0.6891\,\text{s}$, while host launch volume dominates. Removing the 11 count reads saves at most the empty-queue round trip when host-bound and can regress under WDDM flush shifts. Grouping drops 30 expert launches per layer to 5 (or 4 fused), yet regresses if weights are copied on a bandwidth-bound device. Screen operator support offline, then compare A, pruned host routing (A'), and host-grouped batched (C2) on ordinary pages before D.

## 1. Baseline and attached WP-0063 mathematics

We attach four results from `docs/research/WP-0063/host.typ` (commit `518b1ab0986653c591f9a3c8bc40de65f9c18942`, blob `091d638b1e9f0e03b6887f1a0931933f577af90e`) and record one changed premise.

1. **Critical path (L122-L124).** For realized graph $z$ with non-overlapping per-resource vertices $v$, durations $d_v^z$, and predecessors $\mathrm{pred}_z(v)$, $F_v^z=d_v^z+\max_{w\in\mathrm{pred}_z(v)}F_w^z$ (empty max $0$) and $T_z=F_{\mathrm{end}}^z$. Reducing host readiness $h$ by $x\in[0,h]$ at a join $\max(h,g)$ with fixed independent device time $g$ saves $\min(x,\max(0,h-g))$ when release edges stay fixed.
2. **Clock alignment (L100-L106).** On WP-0058 (`timeline.json.gz`, forwards 201-202, 6,974 disjoint activities on device 0, context 1, stream 7), host-minus-device offset $\delta\in[\ell,u]$ spans $[-10.646,+104.154]\,\mu\text{s}$ (primary) or $[-10.646,+5.256]\,\mu\text{s}$ (scalar-read conditioned), with $\pm 500\,\text{ns}$ allowance. Gap $[e_i,s_{i+1}]$ is late if $a_{i+1}>e_i+u$, returned if $b_{i+1}<e_i+\ell$, else uncertain, with minimum pre-issue idle $l_i=\max(0,\min(s_{i+1}-e_i,f_i-e_i-u))$ and $f_i=\min_{j>i}a_j$.
3. **Ordinary pages (L53-L59).** Six warm WP-0056 reads A1-A6 matched all 363 emitted IDs (excluding EOS), UTF-8 bytes, linked page, and stop from prompt length $S=279$ (273 visual tokens, 364 forwards). Outer synchronized times averaged $47.8542666\,\text{s}$ (A1-A5) versus $40.7860450\,\text{s}$ (A6, spread $18.497854\%$), prefill-to-first-token $0.3862\text{--}0.5004\,\text{s}$. Inner decode span $D$ averaged $47.2144229\,\text{s}$ ($130.067\,\text{ms}$/decode) on A1-A5 and $40.1321406\,\text{s}$ ($110.557\,\text{ms}$) on A6. Two uninstrumented WP-0055 A reads took $42.6572364$ and $50.2341790\,\text{s}$. No speed cutoff is inherited. Required fraction $q\ge 0$ and setup $H$ (seconds) over $N_{\mathrm{pg}}$ pages stay symbolic in $\sum_j(T_{A,j}-T_{z,j})\ge q\sum_j T_{A,j}+H$.
4. **Guards and changed premise (L165-L182).** Greedy argmax, the 35-gram guard (window 128), and the single-page guard (`page_token_id=128827`, `eos_token_id=1`, `max_page_tokens=20000`) agree by induction when state and argmax choices match. Unlike WP-0063 (rotary hold, withdrawn argmax-delay test), we analyze the 11 `moe_infer` host reads and 6 routed experts per MoE layer, retaining the rule that profiled spans cannot bound ordinary wall time.

## 2. Symbols and native computational graph (Arm A)

Indices are zero-based with exclusive slice ends. From pinned `hf-config.json.txt`, `worker.py` (L164-L177), `native.py` (L88-L119), `hf-modeling_unlimitedocr.py.txt` (L647-L800, L1126-L1205), `hf-modeling_deepseekv2.py.txt` (L484-L531), and `hf-_sparse_base_impl.py.txt` (L503-L825, L3632-L3729), the constants are $B=1$, $d=1280$, $d_e=896$, $d_{\mathrm{dense}}=6848$, $E=64$, $K=6$, $E_s=2$ (fused shared width $d_s=1792$), $L=12$ ($\ell=0$ dense, $\ell=1\dots 11$ MoE, $L_{\mathrm{moe}}=11$), $V=129280$, $\alpha_r=1.0$, `ep_size=1`, `norm_topk_prob=false`, softmax, greedy top-$k$, and SiLU. Token count is $N=BL_q$, giving $N=279$ in prefill and $N=1$ over $M=363$ decode steps (4,004 MoE calls, 3,993 singleton).

One resident page begins at `torch.cuda.synchronize()`, preserves raster bytes, runs SAM-B, CLIP-L, and projector once, executes layers $0\dots 11$, applies final RMSNorm and `lm_head` to the last token only in FP32, runs both guards, reads `nxt=int(torch.argmax(logits))` (blocking sync), stops on EOS or appends `nxt` and calls `TextStreamer.put`, uploads two 8 B `int64` scalars (`nxt`, `pos`), and ends at `torch.cuda.synchronize()`. `worker.py` checks `HF_MODULES_CACHE` against `model-files.json`, while `observer.py` hooks `infer`, `UnlimitedOCRModel.forward`, tripwires, and DASH fallback rather than `moe_infer`.

In MoE layer $\ell\ge 1$ on $H_\ell\in\mathrm{BF16}^{1\times L_q\times d}$, attention plus residual gives $R_\ell$, then post-attention RMSNorm yields `identity` reshaped to $X\in\mathrm{BF16}^{N\times d}$.

- **Gate (L553-L657).** Both $X$ and $W_g\in\mathrm{BF16}^{E\times d}$ cast to FP32 each call, computing $Z=\mathrm{FP32}(X)\mathrm{FP32}(W_g)^\top$, $P=\mathrm{softmax}_{\mathrm{FP32}}(Z)$, $(w,I)=\mathrm{topk}_K(P,\mathrm{dim}=-1,\mathrm{sorted}=\mathrm{False})$, and $\tilde{w}=\alpha_r w$ (still launching `mul`). Each row of $I$ (`int64`) holds $K$ distinct indices.
- **Prep and host read (L751-L790).** Lines 758-789 are dead (`ep_size=1`). Code forms $C_{n,i}=\mathbf{1}[i\in I_n]$, $c_i=\sum_n C_{n,i}$, unstable $\pi=\mathrm{argsort}(\mathrm{vec}(I))\in S_{NK}$, and $\hat{X}_r=X_{\lfloor\pi_r/K\rfloor}$. Line 790 calls `tokens_per_expert.cpu().numpy()`, transferring $512\,\text{B}$ to pageable host memory (`cudaMemcpyAsync` and `cudaStreamSynchronize`), inserting a host control barrier despite no host consumer of $Y$. At $N=1$, distinctness forces $c_i\in\{0,1\}$, $\sum_i c_i=6$, and $\lfloor\pi_r/6\rfloor=0$, so `floor_divide` and `index` merely copy one $2{,}560\,\text{B}$ row six times and `argsort` uniquely sorts the 6 IDs. Prefill ($N=S>1$) has ragged $0\le c_i\le S$.
- **Loop and join (L792-L824, L746-L748).** Active experts run in ascending ID order via $f_i(S_i)=(\mathrm{SiLU}(S_i W_{i,\mathrm{gate}}^\top)\odot(S_i W_{i,\mathrm{up}}^\top))W_{i,\mathrm{down}}^\top$ in BF16. Concatenating into $O$, inverting $\pi$ (`new_x[pi]=O`), casting to FP32, multiplying by $\tilde{w}$, summing over **unsorted `topk` slot** $s$, casting to BF16, and adding shared MLP $f_{\mathrm{sh}}(X)$ gives

$$Y_n=\mathrm{BF16}\!\left(\sum_{s=0}^{K-1}\tilde{w}_{n,s}\,\mathrm{FP32}(f_{I_{n,s}}(X_n))\right)+f_{\mathrm{sh}}(X_n),\qquad H_{\ell+1}=R_\ell+Y.$$

Notice $f_{\mathrm{sh}}(X)$ is independent of routing, and the $K$ routed experts are pairwise independent given $I$.

## 3. Memory footprints and profiled WP-0058 evidence

One routed expert holds $3{,}440{,}640$ BF16 weights ($6.5625\,\text{MiB}$), one layer $420\,\text{MiB}$, and 11 layers $2{,}422{,}210{,}560$ weights ($4.5117\,\text{GiB}$, $72.435\%$ of $3{,}343{,}978{,}240$ fingerprint parameters, $6{,}687{,}956{,}480\,\text{B}$). Active singleton routed weights are $39.375\,\text{MiB}$/layer ($433.125\,\text{MiB}$/token), versus $13.125$ shared, $50.15625$ dense layer 0, and $315.625\,\text{MiB}$ `lm_head`. All-64 reads $32/3\approx 10.67\times$ active bytes. Naive `W[topk_idx]` then `bmm` reads, writes, and re-reads active weights, costing $3\times$ traffic ($118.125\,\text{MiB}$/layer) plus $39.375\,\text{MiB}$ scratch. WP-0056 peak VRAM was fixed across A1-A6 at $6.7924\,\text{GiB}$ allocated and $6.9668\,\text{GiB}$ reserved ($7{,}480{,}541{,}184\,\text{B}$). Duplicating stacked weights reaches $11.4785\,\text{GiB}$ before workspace, fragmentation, and WDDM/OS reserve on the nominal 16 GB GPU (headroom unmeasured). In-place repacking with sliced views adds $0\,\text{B}$ steady-state weights with $420\,\text{MiB}$ transient per-layer staging, subject to integrity policy.

Below are **profiled** WP-0058 counts (forwards 201-202, two-step host span $854.779\,\text{ms}$, mean $424.946\,\text{ms}$/forward versus ordinary $130.067\,\text{ms}$). They describe the trace only.

| Scope | Count | Host (ms) | Share | GPU (ms) | Kernels | Copies | Syncs |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| `model_forward`|2|849.892|100.00%|15.655|3328, 3352|129, 153|11|
| `dash_decode`|24|549.330|64.64%|8.900|206, 208|7, 9|0|
| `moe`|22|195.184|22.97%|5.831|55|4|1|
| `moe_gate`|22|12.034|1.42%|0.297|6|0|0|
| `moe_infer`|22|123.511|14.53%|4.548|43|4|1|
| `mlp_routed`|132|74.895|8.81%|3.797|5|0|0|
| `mlp_shared`|22|53.097|6.25%|0.967|5|0|0|

All 28 `cudaStreamSynchronize` calls match 22 `moe_infer` pageable 512 B DtoH copies, 2 `argmax` pinned 8 B DtoH copies, and 4 `nxt`/`pos` HtoD copies, plus 2 profiler-stop `cudaDeviceSynchronize` calls. The 12 outside-forward GPU events are two copies of `lm_head` ($774.747$, $774.971\,\mu\text{s}$), cast, `argmax`, one DtoH, and two HtoD. Two `mlp_shared` calls lasted $17.898$ and $21.526\,\text{ms}$ (WP-0059 storage waits totaling $37.191\,\text{ms}$), the other 20 spanned $0.494\text{--}1.325\,\text{ms}$.

All 22 `moe_infer` calls shared one identical 190-op sequence (4,180 ops, zero straddling APIs), and all 132 routed MLPs ran shape `[1,1280]` with 396 `gemvx` calls (median $8.416\,\mu\text{s}$, range $8.000\text{--}14.592\,\mu\text{s}$), 132 SiLU, and 132 `mul`. `moe_infer` splits into pre-loop $26.575\,\text{ms}$ host ($0.500\,\text{ms}$ GPU, 7 kernels, 3 DtoD, 1 DtoH), 6-expert loop $81.081\,\text{ms}$ host ($65.65\%$ of `moe_infer`, $3.797\,\text{ms}$ GPU), and post-loop $15.856\,\text{ms}$ host ($0.252\,\text{ms}$ GPU, 6 kernels). The `.cpu()` `aten::to` totaled $2.612\,\text{ms}$ (mean $118.732$, median $94.050\,\mu\text{s}$), including `cudaMemcpyAsync` $1.469\,\text{ms}$ (median $58.800\,\mu\text{s}$), `cudaStreamSynchronize` $0.161\,\text{ms}$ (median $7.100\,\mu\text{s}$), and device copy $0.014\,\text{ms}$ (median $0.448\,\mu\text{s}$).

Across 1,012 interior `moe_infer` gaps, GPU span totaled $120.632\,\text{ms}$ versus $4.548\,\text{ms}$ busy ($0.0377$ duty). Scalar calibration classifies 989 late, 17 returned, and 6 uncertain ($\sum l_i=82.440\,\text{ms}$). Primary calibration gives 207 late, 17 returned, and 788 uncertain ($\sum l_i=19.002\,\text{ms}$). Before the 22 DtoH calls, $21/22$ are late (scalar), $2/22$ primary, $0$ returned. Post-copy sync wait lower bound is $0\,\text{ns}$, and $\min(r_i-e_i+500\,\text{ns})=20{,}182\,\text{ns}$ is consistent with $5{,}256\,\text{ns}$. The lone uncertain scalar pre-DtoH call (`corr=68459`) witnesses deferred submission because prior gather `corr=68447` returned on CPU $109.685\,\mu\text{s}$ before running $0.960\,\mu\text{s}$ right ahead of the DtoH ($2.880\,\mu\text{s}$ gap), consistent with the DtoH flushing a queued batch.

## 4. Arms A-D and isolability

Let $R\in\{1,0\}$ mark host routing read versus none, and $P\in\{\mathrm{seq},\mathrm{grp}\}$ sequential versus grouped/concurrent execution.

- **A ($R=1,P=\mathrm{seq}$).** Native (10 prep ops, 512 B DtoH, 30 expert kernels, 6 join kernels).
- **A' ($R=1,P=\mathrm{seq}$, control).** At $N=1$, copy `topk_idx` directly (48 B) to drop the 10 prep ops plus `cat`/`index_put_`, separating sync removal from deleting 12 non-expert ops.
- **B ($R=0,P=\mathrm{seq}$).** Without Triton or custom CUDA, indexing `self.experts[i]` needs a host integer. **B1** masks all 64 experts (320 kernels, $32/3\times$ bytes). **B2** loops $s=0\dots 5$ over stacked weights via device `I[0,s]`, copying weights (`B2_mat`, +18 gather ops, $3\times$ bytes) or using an unverified zero-copy indexed GEMV (`B2_zc`). **B3** uses CUDA conditional graph nodes (outside stock eager) or six 1-group `_grouped_mm` calls (unverified on `sm_120`).
- **C ($R=1,P=\mathrm{grp}$).** **C1** runs 6 CUDA streams on `ModuleList` weights (16 event calls/layer, still 30 expert kernels). **C2** batches 3 GEMMs, SiLU, and `mul` (5 kernels, or 4 fused), copying (`C2_mat`, +3 copies, $3\times$ bytes) or zero-copy (`C2_zc`, `torch._grouped_mm` or `_foreach_mm`, unverified on `sm_120`).
- **D ($R=0,P=\mathrm{grp}$).** Device routing plus grouping (`D_mat` via `W[topk_idx]` and `bmm`, or `D_zc` via zero-copy `_grouped_mm` with device `offs=cumsum(c)`).

`C2-A` blends concurrency with dropping 25 launches and changing layout (only `C1-A'` isolates concurrency alone). `B2` and `D_mat` require $c_i\in\{0,1\}$, leaving prefill ($N>1$) on A unless `_grouped_mm` handles zero-length groups. Overlapping $f_{\mathrm{sh}}$ is an orthogonal factor and must stay fixed across A-D.

## 5. Exactness and correctness obligations

Over $\mathbb{R}$, bijective $\pi$ guarantees `new_x[pi]=O` has zero collisions and recovers $f_{I_{n,s}}(X_n)$ (verified exhaustively on 336 ordered `(E=8,K=3)` singletons). Even over $\mathbb{R}$, a tie $P_{(K)}=P_{(K+1)}$ flips the chosen set (indices 5 and 6 tie in `check.py`). In IEEE-754 FP32/BF16, six effects break bit equality (all verified in `check.py`).

1. **Sum order.** Arm A sums in unsorted `topk` slot order. On `ids=[50,2,5,7,63,11]` and BF16 `[16777216,1,1,-16777216,0,0]` with unit weights, unsorted FP32 gives `0.0` (`0x00000000`) while ascending-ID gives `2.0` (`0x40000000`), flipping argmax on `[1.0,y]`.
2. **FP32 cast.** Summing `[1,1/512,1/512,1/512,1/512,1/512]` in FP32 then BF16 gives `1.0078125`, versus `1.0` in BF16.
3. **Reduction tree.** Switching `gemvx` to `bmm`, `_grouped_mm`, or fused `[gate,up]` alters dot-product order (`0.0` sequential versus `2.0` pairwise on `[2^24,1,1,-2^24]`), so C2/D need not match A bit-for-bit.
4. **Gate cast.** Dropping FP32 casts on $X$ or $W_g$ can flip near-tie selections.
5. **Masks and collisions.** In B1, `0.0*inf=nan` poisons the sum, whereas `where(mask,w*y,0.0)` gives `0.0`. Atomic `index_add_` is nondeterministic, duplicate `pi` collides (1 collision on `[0,0,2]`), and prefill $N=2$ hits $\max_i c_i=2$ (10 active experts), exposing unstable `argsort` order to batched GEMM.
6. **Aliasing and failures.** `identity` aliases $X$, and `.type(fp32)` allocates fresh storage before `mul_` (unsafe if $X$ were FP32). C1 needs `record_stream` and main-stream joins before freeing inputs. In-place stacked views need `eval()` and `no_grad()`. Any OOM or error must drain all streams before freeing workspace.

Enforce a two-tier gate. Tier 1 demands bit-exact $Y_\ell$ (proving equality by WP-0063 induction). Tier 2 (if grouped kernels shift rounding) demands identical `token_ids`, UTF-8 bytes, stop reason, page markers, guard branches, and source links, while logging max $|Y_{\mathrm{cand}}-Y_A|$, min top-1/top-2 logit margin, and min top-6/top-7 gate margin. Any divergence vetoes a timing gain.

## 6. Schedules, bounds, interactions, and hypotheses

Model one 11-layer step kernel-by-kernel on host $h$ and GPU $g$ with launch cost $c_h$, sync issue $h_{\mathrm{rt}}$, wire round trip $d_{\mathrm{rt}}$, launch latency $\lambda$, event cost $c_e$, and expert kernel time $g_1$ ($\mu\text{s}$). When strictly host-bound with empty queue at every sync, per-layer saving is $\Delta T_z=\Delta H_{\mathrm{prep}}^z+\mathbf{1}[R_z=0](h_{\mathrm{rt}}+d_{\mathrm{rt}}+\lambda)+(30-K_{\mathrm{op}}^z)c_h+\Delta H_{\mathrm{join}}^z-h_{\mathrm{extra}}^z$. C1 loses $16c_e$, B1 loses about $290c_h$, `B2_mat` wins only if $h_{\mathrm{rt}}+d_{\mathrm{rt}}+\lambda>18c_h$, and `D_zc` beats `C2_zc` by only $h_{\mathrm{rt}}+d_{\mathrm{rt}}+\lambda$. When device-bound with backlog, dropping DtoH removes exposed $d_{\mathrm{rt}}$ plus refill bubble, while grouped GPU time becomes $30g_1/\eta+g_{\mathrm{gather}}$ ($\eta\in(0,6]$). Below are `check.py` makespans ($\mu\text{s}$) and $\Delta_{\mathrm{int}}=T_{D,\mathrm{zc}}-T_{B2,\mathrm{zc}}-T_{C2,\mathrm{zc}}+T_{A'}$.

|Regime|A|A'|B1|`B2_mat`|`B2_zc`|`C1_ms`|`C2_mat`|`C2_zc`|`D_mat`|`D_zc`|$\Delta_{\mathrm{int}}$|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|H1 host-bound|42010|38050|133805|43715|37775|39810|30790|29800|30515|29525|0|
|H2 sync backlog|11056|10704|29349|13047|10077|11408|12365|9454|12057|9087|+260|
|H3 BW-bound|8381|8073|27137|11825|7865|9262|11990|8030|11825|7865|+43|

$\Delta_{\mathrm{int}}$ can be zero (H1), positive (H2 $+260$, H3 $+43$, matching shared floor $G=60$ giving $+40$), or negative ($-40$ when balanced $H_A=G_A=100$ drops to 60 only in D). In **H4 (WDDM batch-phase anomaly)**, with flush cap 20, 10 light pre-ops ($g=1,h=10$), optional sync ($h_{\mathrm{rt}}=d_{\mathrm{rt}}=1$), 20 heavy post-ops ($g=10,h=1$), and a $200\,\mu\text{s}$ CPU-only gap, syncing flushes before the gap ($332\,\mu\text{s}$) while omitting it strands 10 heavy ops ($420\,\mu\text{s}$, regressing $88\,\mu\text{s}$).

Over $3{,}993$ calls ($H=0$), $q\in\{1\%,5\%,10\%\}$ of A1-A5 ($47.854\,\text{s}$) needs $0.479$, $2.393$, or $4.785\,\text{s}$ ($119.845$, $599.227$, $1{,}198.454\,\mu\text{s}$/call, or $102.144$, $510.719$, $1{,}021.439\,\mu\text{s}$/call on A6). Zeroing WP-0058 routed GPU time frees only $0.6891\,\text{s}$ ($1.44\%$ A1-A5, $1.69\%$ A6), full `moe_infer` GPU frees $0.8255\,\text{s}$, and unshrunk profiled `aten::to` sums to $0.4741\,\text{s}$ ($0.99\%$). Hypothetically keeping the profiled $14.53\%$ `moe_infer` share on ordinary A1-A5 $D$ gives $6.861\,\text{s}$ ($4.504\,\text{s}$ loop), leaving `dash_decode` ($64.64\%$) dominant. Sync removal therefore helps mainly under an unmeasured ordinary backlog (H2) or as a prerequisite (with static DASH cache shapes) for whole-step CUDA graph capture.

## 7. Decision rule and smallest discriminating experiment

No execution is released now. Future tests must measure **ordinary** (unprofiled), warm, resident, batch-1 outer synchronized page time $T_{z,j}$ on the locked host, starting on the archived page and adding a preregistered panel. Retain all assigned slots (amortizing $H$ over $N_{\mathrm{pg}}$) and report spread $r(z)=(\max_j T_{z,j}-\min_j T_{z,j})/\min_j T_{z,j}$ separately. Any OOM, crash, timeout, missing record, unexpected `kernel_path`, tripwire hit, or divergence marks the run incomplete or disqualifies the claim without replacement. For four arms, use randomized Williams-balanced $4\times 4$ Latin squares (12 ordered distinct pairs covered once, verified in `check.py`) to cancel first-order carryover.

1. **Static gate.** Verify `torch._grouped_mm` and `_foreach_mm` BF16 on `sm_120` without Triton, confirm VRAM headroom, and pass Tier 1 or Tier 2 parity plus tie and `0*inf` tests. Hold B1 and C1 by default.
2. **Stage 1 (A, A', C2).** Separates prep deletion from collapsing 30 launches to 5 at $R=1$ (`C2_mat` beats A in H1, loses in H2/H3). If C2 misses the chair's preregistered $q$, hold standalone MoE changes and focus on `dash_decode` or whole-step graph capture.
3. **Stage 2 (C2 versus D, plus `B2_zc` if available).** Run only after Stage 1 passes or to test H2 directly. Adopt D only if $T_{C2}-T_D$ clears its preregistered bar within VRAM and flush-tail limits.

## 8. Provenance, commands, and failures

Author `eld-math-reviewer` (Gemini 4 Neon, extra-high effort, session `7d4683e8-10c5-4dcd-a67a-0d3edcaba7a7`, provider receipt governs). Branch `review/wp-0064-schedule`, reservation `dbff4ff5474c26836fe2ae785ef710738ddb69bc`, base `8af6d7eb753c9826024e785523071c142093790c` (42/42 `inputs.json` objects match base, 40/40 unchanged at HEAD, only `CURRENT.md` and `INDEX.md` edited), archive `287db652faf967524798ed21b44e5fc6cc62688f`, checkpoint `0480966938291445591f69f08a13b041c073a96a`. Zero Git writes, delegations, external access, or generated outputs in Git.

| Command (`<scratch>` = private role scratch) | Outcome |
| --- | --- |
| `git status --short --branch`, `rev-parse HEAD`, `HEAD^` | Clean, `HEAD=dbff4ff5...`, parent `8af6d7eb...` |
| `python -B --version` | Python 3.12.10 |
| `python -B -c ...` (inline summaries, 2 attempts) | Failed (exit 1, PowerShell 5.1 quote stripping) |
| `python -B <scratch>/inspect_{archive,moe,deep,extra}.py` | Passed (exit 0), verified pins, syncs, gaps, VRAM |
| `python -B docs/research/WP-0064/gemini/check.py` (runs 1-3) | Failed (exit 1, ID order, missing `d_rt`, coarse attn tail) |
| `python -I -B docs/research/WP-0064/gemini/check.py` (2x via `<scratch>/audit.py`) | Passed (exit 0), deterministic JSON `sha256=d419df70...` |
