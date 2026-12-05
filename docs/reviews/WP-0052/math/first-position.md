# WP-0052 Independent Mathematical Peer Review — First Position

## Provenance, Identity, and Review Scope

- **Work packet / reservation:** WP-0052 ([INDEX.md](../../../../INDEX.md#wp-0052--peer-review-of-the-avbd-manuscript)), repository `jackgumpe/eledgercare`, branch `review/wp-0052-avbd-math`.
- **Base / reservation revision:** `03df77c09c9cb15650e03cb0f9c482eaf96996e4` (WP-0052 ledger reservation over product base `192f8ab600e8fbb5821c5cad295fb14259d1e6d6`).
- **Reserved canonical report path (deferred to post-exchange phase):** `docs/agent-reports/eld-math-reviewer/WP-0052/001_2026-12-05_review_eld-math-reviewer.md`.
- **This deliverable:** `docs/reviews/WP-0052/math/first-position.md` (independent first position only; uncommitted, unpushed, ledger untouched).
- **Manuscript reviewed:** *Adaptive Verified Blockwise Decoding for OCR* — **Research Draft 0.1** (proposed title: *State-Preserving Speculative Decoding and Adaptive Computational Allocation for Single-Pass Optical Character Recognition*), **51 pages total** (pp. 1–2 export cover and planning summary; pp. 3–51 manuscript body: Abstract, Sections 1–18, Equations (1)–(122), Theorems I–VI, Lemmas I–II, Corollaries I–II, Proof Register P1–P17).
- **Supplied manuscript SHA-256:** `8549a9beafa809db01e2a2c95ceca6f862d665caefb27dc43fdd08c96bf42bd7` (934,339 bytes). All 51 rendered 144-dpi page images were read directly; rendered mathematics governed over linearized text extraction.
- **Static pinned-source and public-evidence reads:** Static read-only inspection of pinned native modules (`config.json`, `configuration_deepseek_v2.py`, `modeling_deepseekv2.py`, `modeling_unlimitedocr.py`, `_sparse_base_impl.py`, `dash_attention.py`) and archived WP receipts (`docs/coordination/WP-0023/decision.json`, `docs/coordination/WP-0050/disposition.json`).
- **Reviewer role, model disclosure, and independence:**
  - **Stable role ID:** `eld-math-reviewer`
  - **Requested model / effort (`INDEX.md`):** Gemini 4 Neon / `xhigh` requested.
  - **Actual model / effort / environment:** Gemini 4 Neon (XHigh) in an Antigravity CLI session (session model selection configured to `XHigh`; actual backend-applied reasoning effort is not independently inspectable beyond the session configuration).
  - **Participation and independence:** Independent non-author peer reviewer. Zero authorship of the manuscript or any WP-0052 code; zero consultation with `eld-rd-reviewer` or any other WP-0052 review artifacts.
- **Execution compliance:** Strictly static paper review and algebra. Zero model execution, zero CPU/GPU fixture runs, zero hardware probes, zero implementation or testing, zero tool/worker dispatch.

---

## Executive Verdict

**Disposition: Major Revision Required (Blocked as a Formal Correctness Foundation).**

Research Draft 0.1 is unusually candid about its empirical gaps and correctly identifies speculative verification, state equivalence, numerical certification, and cache complexity as the decisive technical problems. Its elementary algebraic core (tail-sum acceptance expectations, homogeneous geometric series, roofline bounds, concat-vs-incremental $K/V$ byte accounting, uniform MoE occupancy, and backward induction for a finite-horizon MDP) is largely sound.

However, the manuscript's **five most consequential formal foundations—Equations (67), (94), (98), (102), and (115)—and several surrounding claims contain structural mathematical flaws** that invalidate the claimed guarantees as printed:

1. **Eq. (67) / Lemma II** proves only single-step common-path reconstruction, **not** observational equivalence ($\widetilde{\mathrm{Next}} = \mathrm{Next}$), **not** speculative rollback isolation, and **not** safety of Baidu's in-place mutated side state (`_dash_idx_k`, `_page_rope_state`, `_uocr_pg`, `guard_st`).
2. **Eq. (94)** correctly unrolls Eq. (93), but Eq. (91)–(93) fails as printed on Baidu due to (a) circular fixed-branch assumptions across jump-discontinuous MoE (`norm_topk_prob=false`) and DASH hard top-$K$ routers, (b) omitted intra-block KV/index-key error coupling for positions $k \ge 2$, (c) missing compact-domain bounds for non-globally-Lipschitz SwiGLU/RMSNorm/DASH-log-entmax, and (d) an omitted final RMSNorm bridge between $h_L$ and $h$.
3. **Eq. (98)** (and surrounding Eqs. (96)–(101)) contains a **reversed inequality** in Eq. (96), drops the guard-support quantifier $A_t$ and tie-breaking asymmetry, cannot mathematically certify exact native BF16 ties (such as WP-0023 step 84), and invokes Higham's $\gamma_{2d}$ in Eq. (100)–(101) where $2d u_{\text{BF16}} = 10 \not< 1$ (even $d u_{\text{BF16}} = 5 \not< 1$ and $2 d_h u_{\text{BF16}} = 1$ hit a pole!).
4. **Eq. (102)–(105)** omits $a \ge 0$, leaves the norm on growing-length/discrete state undefined, and runs into two structural impossibilities: for any append-only KV cache norm, **$a \ge 1$ is forced** (ruling out bounded contraction $a < 1$), and **periodic exact native $B=1$ checkpoint replay mathematically forces $\mathcal{S}_{\text{decode}} < 1$** whenever committed rounds accumulate nonzero cache drift ($b_t > 0$).
5. **Eq. (115)** is an ill-posed non-constructive specification (`argmin` need not exist or be unique over non-compact mixed algorithm space $\mathfrak{A}$; mismatched $\mathcal{D}$ vs $\mathcal{D}_{\text{admitted}}$; missing hardware tuple $\mathcal{H}$; free-variable constraint $\theta = \theta_0$; ambiguous round-boundary vs per-token $S_t^\Omega \sim S_t^\theta$).
6. **Surrounding claims:** Eq. (52) is **not** a valid stopping criterion under non-convex setup/tiling cost; local Eq. (50) is globally suboptimal against Eq. (53); Eq. (11)–(15) mishandles EOS/budget/forbidden boundaries; Eq. (31) omits conditioning $s_i$ on $R$; Eq. (106)–(109) has an off-by-one draft index; and Proof Register entries P6, P9, P11, P13 overstate what the draft proves.

### Summary Table of Findings

| ID | Claim / Eq / Page | Severity | Core Failure Mode | What Remains Provable |
| --- | --- | --- | --- | --- |
| **F1** | Eq. (65)–(67), Lemma II (pp. 28–29) | **Blocker** | Common-path-only single-step reconstruction; omits $\widetilde{\mathrm{Next}}=\mathrm{Next}$, tail-invariance, speculative rollback, in-place side state, buffer aliasing, pending-token offset | Transactional observation-equivalence induction over full state $(B_t, \ell_t, \sigma_t, u_t)$ with frame & tail-invariance laws |
| **F2** | Eq. (90)–(94), Sec. 12.1 (pp. 37–38) | **Blocker** | Algebraic unrolling sound, but premises fail: MoE/DASH jump discontinuities, omitted intra-block KV coupling ($k\ge 2$), non-global Lipschitzness (SwiGLU/RMSNorm/DASH), missing final RMSNorm ($h_L \to h$) | Interleaved inductive layer-by-layer branch-certified local enclosure on compact balls with explicit KV/router cache error input |
| **F3** | Eq. (84)–(89), (95)–(101), Sec. 11–12.3 (pp. 34–39) | **Blocker** | Reversed inequality in (96); missing $A_t$ & guard equality in (98); dropped tie-asymmetry; exact BF16 ties uncertifiable; Higham $\gamma_{2d}$ undefined in BF16 ($2du=10>1$); FP32 softmax collapse & `sorted=False` order | Pairwise margin certificate on non-empty $A_t=\widetilde{A}_t$ with index-aware $\ge$ for $j>a$, computable $\rho_j(\tilde{h}, e_h)$, and FP32-acc + BF16-cast error model |
| **F4** | Eq. (102)–(105), Sec. 12.4 (pp. 40–41) | **Blocker** | Missing $a \ge 0$; undefined norm over growing KV + discrete state; append-only KV forces $a \ge 1$ (no contraction); checkpoint-replay breaks $\mathcal{S}_{\text{decode}} > 1$ whenever $b_t > 0$ | Exact zero-drift cache invariant ($b_t=0 \implies E_t\equiv 0$) or finite-horizon multi-step block bound for $a \ge 1$ (non-contracting) |
| **F5** | Eq. (113)–(116), Sec. 14 (pp. 43–44) | **Major** | Ill-posed `argmin` (non-uniqueness/non-attainment); $\mathcal{D}$ vs $\mathcal{D}_{\text{admitted}}$ & quantifier gaps; missing hardware $\mathcal{H}$; free variable $\theta=\theta_0$; round vs token $t$; Wald overshoot in (116) | $\varepsilon$-infimal formulation over certified feasible subset $\mathfrak{A}_{\text{cert}}(\mathcal{H})$ with bound quantifiers and Wald-corrected finite-page latency |
| **F6** | Eq. (49)–(54), Sec. 8 (pp. 22–25) | **Major** | Eq. (52) fails as stopping criterion under fixed speculative overhead; local (50) suboptimal vs global (53); missing terminal truncation in (49); dead budget state in (53) | Eq. (52) characterizes single-step local improvement; valid stopping rule only if $s_{k+1}/\Delta C_k$ is non-increasing; Bellman (53) sound for finite/measurable sufficient state |
| **F7** | Eq. (5), (9)–(15), (23), (31), Thm I, Lem I (pp. 7–15) | **Major** | Empty $A_t$ undefined in (5); terminal/budget overshoot in (11)–(15) & $A=0$ gap in Thm I proof; Lem I (23) terminal domain/label; Eq. (31) unconditional $s_i$ in $\mathbb{E}[M\mid R]$ | Conditional exactness of Thm I, Cor I, Lem I, and truncated Eq. (31) with explicit boundary/budget truncation and conditional $s_i(R)$ |
| **F8** | Sec. 10, 13, 15, 16 (pp. 29–33, 41–48) | **Minor–Major** | MoE bounds need $m\ge 1$; rejection can make grouped MoE traffic worse than sequential; native `moe_infer` already groups; layer 0 dense; Eq. (106)–(109) off-by-one $\hat{y}_0$; P6/P9/P11/P13 overstated; Eq. (119) norm unspecified | Exact MoE occupancy (75), Jensen upper bound, corrected draft indexing, and calibrated proof register |

---

## Core Re-Derivations of Designated Equations

### F1 — Equation (67), Equations (65)–(66), and Lemma II (pp. 28–29) — **Severity: Blocker**

**As printed:**
$$\mathcal{C}_t = (B, \ell_t, \sigma_t), \quad (65) \qquad \mathrm{Commit}_a(\mathcal{C}_t) = (B, \ell_t + a, \sigma_{t+a}), \quad (66)$$
$$\mathcal{D}(\mathcal{C}_0) = S_0 \;\text{ and }\; \mathcal{D}\!\left(\widetilde{T}(\mathcal{C}_t, y)\right) = T_\theta\!\left(\mathcal{D}(\mathcal{C}_t), y\right) \implies \mathcal{D}(\mathcal{C}_t) = S_t \;\forall t. \quad (67)$$

**Assumptions vs. as-printed gaps:**
1. **Common-path / observational-incompleteness gap:** Lemma II proves only that if both machines are externally fed the *same* token sequence $y_1, \dots, y_t$, the reconstructed slice $\mathcal{D}(\mathcal{C}_t)$ equals $S_t$. It does **not** prove the remaining two obligations of forward simulation Eq. (23) (p. 13): $\widetilde{\mathrm{Next}}(\mathcal{C}_t) = \mathrm{Next}(\mathcal{D}(\mathcal{C}_t))$ and $\widetilde{\mathrm{Terminal}}(\mathcal{C}_t) = \mathrm{Terminal}(\mathcal{D}(\mathcal{C}_t))$. Because an incremental cache runs attention directly over the physical buffer $B$ (without materializing $\mathcal{D}(\mathcal{C}_t)$, which would destroy Theorem V's $O(N)$ bound), reconstruction equality $\mathcal{D}(\mathcal{C}_t) = S_t$ is **strictly weaker** than Assumption A3.
2. **Absence of speculative write, rollback, and inactive-tail isolation (A4 unproved):** Section 9.5 targets *transactional speculative* commits, yet Eq. (67) models only a single-token transition $\widetilde{T}(\mathcal{C}_t, y)$. It neither models provisional writes into $B[\ell_t : \ell_t + K]$ nor proves that rolling back a rejected suffix leaves $\widetilde{\mathrm{Next}}$ and future $\widetilde{T}$ invariant to dirty tail slots and mutated auxiliary metadata.
3. **Aliasing / mutability error in Eq. (66):** Writing $\mathrm{Commit}_a(B, \ell_t, \sigma_t) = (B, \ell_t + a, \sigma_{t+a})$ uses the unmodified symbol $B$ on both sides, hiding in-place mutation of $B$ and omitting the frame condition that slots $[0, \ell_t)$ are untouched.
4. **Native Baidu side-state and pending-token offset:** Static inspection of pinned native code shows four cache/decoder states mutated **in-place** outside KV tensor slicing: `past_kv._dash_idx_k[layer]` (`modeling_deepseekv2.py:516–517`, concatenated in FP32 each decode step), `past_kv._page_rope_state[layer]` (`_sparse_base_impl.py:1486–1488`), `cache._uocr_pg['mcum']` (`modeling_unlimitedocr.py:517`), and `guard_st` (`modeling_unlimitedocr.py:588–596`). Further, in `_uocr_generate` (`modeling_unlimitedocr.py:1165–1195`), newly emitted $y_t$ is pending until the *next* forward call (and EOS is never fed into the cache), so cache length $\ell_t$ and committed token count $t$ are offset whenever a nonterminal token is pending.

**Small analytical distinguishing examples:**
- *Example 1A (Eq. (67) holds, $\widetilde{\mathrm{Next}}$ diverges via inactive tail):* Let buffer capacity $C_{\max}=4$, $\ell_t=2$, $B = [1, 1, \mathrm{NaN}, 0]$ (dirty rejected/uninitialized tail), and $\mathcal{D}(B,\ell,\sigma) = (B[0:\ell], \sigma)$. Let $\widetilde{T}$ write $k(y)$ to $B[\ell_t]$ and increment $\ell_t \leftarrow \ell_t+1$. Then $\mathcal{D}(\widetilde{T}(\mathcal{C}_t, y)) = T_\theta(\mathcal{D}(\mathcal{C}_t), y)$ holds identically (Eq. (67) passes). Yet a fixed-capacity attention kernel evaluating $\sum_{j=0}^{C_{\max}-1} \alpha_j B[j]$ with $\alpha_j = 0$ for $j \ge \ell_t$ computes $0 \cdot \mathrm{NaN} = \mathrm{NaN}$ in IEEE 754, so $\widetilde{\mathrm{Next}}(\mathcal{C}_t) \ne \mathrm{Next}(\mathcal{D}(\mathcal{C}_t))$. Even with finite tail entries, capacity-dependent stride/tiling can shift BF16 reductions by 1 ULP on a tie (as in WP-0023) while keeping $\mathcal{D}(\mathcal{C}_t) = S_t$ bit-for-bit.
- *Example 1B (Single-step Eq. (67) holds, speculative rollback corrupts side state):* Let $\sigma_t = (\text{page}_t, \text{mcum}_t)$ increment in-place whenever `<PAGE>` is processed. Draft $\hat{Y}_2 = (y_{\text{ok}}, \langle\text{PAGE}\rangle)$ where $b_1 = y_{\text{ok}}$ (accepted) and $b_2 \ne \langle\text{PAGE}\rangle$ (rejected). Evaluating both draft positions increments $\sigma_t \mapsto \sigma_t + 1$. If $\mathrm{Commit}_1$ resets $\ell_t \leftarrow \ell_t + 1$ without snapshot/restore of $\sigma_t$ (and `_dash_idx_k`), then single-step Eq. (67) holds on every non-speculative step, yet post-rollback $\mathcal{D}(\mathcal{C}_{t+1}) \ne S_{t+1}$.

**What remains provable & exact replacement text:**
Replace Eq. (65)–(67) and Lemma II with a **Transactional Observation-Equivalence Lemma** over extended state $\mathcal{C}_t = (B_t, \ell_t, \sigma_t, u_t)$ (with $B_t$ versioned, $\sigma_t$ covering all side metadata including DASH index keys, page-2D RoPE state, page-allow state, and guard state, and $u_t$ the pending-token slot) and an invariant set $\mathcal{I}$ (including capacity $\ell_t + K_{\max} \le \mathrm{cap}(B_t)$):
> **Lemma II (Amended — Transactional cache observation equivalence).** Let $\mathcal{D}: \mathcal{I} \to \mathcal{S}$ map incremental states to native logical states. Suppose $\mathcal{C}_0 \in \mathcal{I}$ with $\mathcal{D}(\mathcal{C}_0) = S_0$, and for every $\mathcal{C} \in \mathcal{I}$:
> 1. *Observational agreement (tail invariance):* $\widetilde{\mathrm{Terminal}}(\mathcal{C}) = \mathrm{Terminal}(\mathcal{D}(\mathcal{C}))$, and if nonterminal, $\widetilde{\mathrm{Next}}(\mathcal{C}) = \mathrm{Next}(\mathcal{D}(\mathcal{C}))$ independently of inactive physical storage $B[\ell:]$.
> 2. *Transactional speculative commit/rollback:* For any admissible draft $\hat{Y}_K$ yielding accepted prefix $C_t$ of length $M \ge 1$ (with $m_{\text{cache}}$ cache-advancing entries under the native pending-token convention), letting $(B', \ell_t, \sigma'_t, u'_t) = \mathrm{Spec}(\mathcal{C}_t, \hat{Y}_K)$ and $\mathcal{C}_{t+M} = \mathrm{Commit}_{m_{\text{cache}}}(\mathrm{Spec}(\mathcal{C}_t, \hat{Y}_K)) = (B'', \ell_t + m_{\text{cache}}, \sigma_{t+M}, u_{t+M})$:
>    - *Frame:* $B''[0:\ell_t] = B_t[0:\ell_t]$;
>    - *Invariant & commutation:* $\mathcal{C}_{t+M} \in \mathcal{I}$ and $\mathcal{D}(\mathcal{C}_{t+M}) = T_\theta^{(M)}(\mathcal{D}(\mathcal{C}_t), C_t)$.
>
> Then $\mathcal{C}_{t_j} \sim S_{t_j}$ (in the sense of Eq. (23)) holds at every round boundary $t_j$ by induction on rounds.

---

### F2 — Equation (94) and Section 12.1 (pp. 37–38) — **Severity: Blocker**

**As printed:**
$$e_\ell = \|h_\ell - \widetilde{h}_\ell\|_2, \quad (90) \qquad \|F_\ell(x) - F_\ell(y)\|_2 \le L_\ell \|x - y\|_2, \quad (91)$$
$$h_{\ell+1} = F_\ell(h_\ell) + \xi_\ell,\; \widetilde{h}_{\ell+1} = F_\ell(\widetilde{h}_\ell) + \tilde{\xi}_\ell,\; \eta_\ell = \delta_\ell^{(n)} + \delta_\ell^{(a)} \implies e_{\ell+1} \le L_\ell e_\ell + \eta_\ell, \quad (92\text{--}93)$$
$$e_L \le e_0 \prod_{\ell=0}^{L-1} L_\ell + \sum_{i=0}^{L-1} \eta_i \prod_{j=i+1}^{L-1} L_j. \qquad (94)$$

**Re-derivation check:** The algebraic unrolling `(93)` $\implies$ `(94)` is **exact** (with $L_\ell \ge 0$ and empty product $=1$). **However, the derivation of Eq. (93) and its application to Baidu fail on five substantive points:**

1. **Circular fixed-branch assumption across jump discontinuities (MoE and DASH):** Static inspection of pinned `config.json` (`first_k_dense_replace=1`, `n_routed_experts=64`, `num_experts_per_tok=6`, `norm_topk_prob=false`, `dash_topk_blocks=12`, `dash_topm=16`) and `_sparse_base_impl.py:623–627`, `modeling_deepseekv2.py:339–362` reveals **jump discontinuities** at every layer:
   - In layers $\ell = 1,\dots,11$, because `norm_topk_prob = false`, when two routed experts cross in softmax score at value $p > 0$, the MoE output jumps discontinuously by $p(F_{e_{\text{in}}}(h) - F_{e_{\text{out}}}(h))$.
   - In all 12 layers $\ell = 0,\dots,11$, DASH applies hard top-$M$/top-$K$ block truncation plus mean-centered $\log(\text{entmax}_{1.5})$ bias; crossing a block-ranking boundary causes an attention-mask jump discontinuity.
   Eq. (94) assumes all $L$ layers stay in the same smooth branch *a priori*, without coupling Eq. (93) inductively to per-layer DASH and MoE routing-margin certificates.
2. **Omitted intra-block KV and index-key error coupling:** Eq. (92) models $F_\ell$ as a single-vector map $h_\ell \mapsto h_{\ell+1}$, assuming identical KV and DASH index-key caches in native and accelerated paths. During a multi-token verification block $(y_1, \dots, y_{K+1})$, position $k \ge 2$ at layer $\ell$ attends to keys, values, and DASH index keys written by accelerated positions $1,\dots,k-1$ at the same layer! Even with zero pre-round cache drift ($E_t = 0$), Eq. (93) is missing the cross-position cache perturbation term $L_\ell^{(\text{KV})} e_{\ell,\text{KV}}^{(1:k)}$.
3. **Failure of global Lipschitzness & extreme local amplification:** Eq. (91) states no domain $D_\ell \subset \mathbb{R}^d$. Baidu's SwiGLU MLP (`DeepseekV2MLP`) is quadratic in $\|x\|$ and **not globally Lipschitz** on $\mathbb{R}^d$; it is only locally Lipschitz on compact balls (bounded after `DeepseekV2RMSNorm`). Meanwhile `DeepseekV2RMSNorm` ($\varepsilon = 10^{-6}$) has local Lipschitz factor $\sim \|w\|_\infty \sqrt{d} / \|x\|_2$ (up to $10^3 \|w\|_\infty$ near $x=0$), and DASH's $\log(\max(\mathrm{entmax}_{1.5}(z), 10^{-4}))$ bias with `idx_scale` $= 128/\sqrt{128} = 8\sqrt{2} \approx 11.31$ has local derivative up to $\frac{11.31}{\sqrt{10^{-4}}} \approx 1.13 \times 10^3$ near the `floor = 1e-4` clamp! Over $L = 12$ residual layers, $\prod L_\ell$ explodes exponentially (even $L_\ell = 5$ gives $5^{12} \approx 2.4 \times 10^8$).
4. **Missing final RMSNorm bridge between $h_L$ (Eq. (94)) and $h$ (Eq. (95)–(96)):** In `_sparse_base_impl.py:4043`, `self.norm = DeepseekV2RMSNorm` sits between layer 11 output $h_L$ and `lm_head`. Section 12.1 bounds $e_L = \|h_L - \widetilde{h}_L\|_2$ while Section 12.2 immediately uses $e_h = \|h - \widetilde{h}\|_2$ without deriving the final RMSNorm error bound (including its FP32-to-BF16 output cast at line 230).
5. **Triangle-inequality inflation through real arithmetic:** Splitting native vs. accelerated via real $F_\ell$ yields $\eta_\ell = \delta_\ell^{(n)} + \delta_\ell^{(a)}$, giving $2\delta_\ell^{(n)} > 0$ even when both kernels execute bit-identically at $e_\ell = 0$.

**Small analytical distinguishing examples:**
- *Example 2A (Branch-crossing jump breaks Eq. (93)):* Scalar 2-expert MoE ($r=1$, `norm_topk_prob=false`) with softmax gate $g_1(x) = \sigma(2x)$, $g_2(x) = \sigma(-2x)$, $F_1(x)=10$, $F_2(x)=-10$, so $F(x)=10\sigma(2x)$ for $x>0$ and $-10\sigma(-2x)$ for $x<0$. On each open branch, $|F'(x)| \le 5$, so $L_0 = 5$. Set $h_0 = +10^{-6}$, $\widetilde{h}_0 = -10^{-6}$ ($e_0 = 2\times 10^{-6}$), $\eta_0 = 0$. Eq. (93) predicts $e_1 \le 10^{-5}$, whereas actual $e_1 = |F(h_0) - F(\widetilde{h}_0)| > 10.0$ (a $> 10^6\times$ violation).
- *Example 2B (Intra-block KV coupling breaks Eq. (93) at position $k=2$):* Two-token verification block $(y_1, y_2)$ across 2 layers. At layer 0, $e_0^{(1)}=e_0^{(2)}=0$, $\tilde{\xi}_0^{(1)} = \delta \ne 0$ (so $\tilde{h}_1^{(1)} = h_1^{(1)} + \delta$), and $\tilde{\xi}_0^{(2)} = 0$ (so $e_1^{(2)} = 0$). At layer 1, position 2 has zero rounding error ($\eta_1^{(2)}=0$) and attends with weight $1$ to position 1's value vector $W_V h_1^{(1)}$ vs. $W_V(h_1^{(1)} + \delta)$. Eq. (93) yields $e_2^{(2)} \le L_1 \cdot 0 + 0 = 0$, while actual $e_2^{(2)} = \|W_O W_V \delta\|_2 > 0$.

**What remains provable & exact replacement text:**
Replace Eq. (91)–(94) with a **Branch-Certified, Cache-Coupled Local Layer Recurrence** (computed inductively layer-by-layer for position $k \in \{1, \dots, K+1\}$):
> At layer $\ell \in \{0,\dots,L-1\}$ and block position $k$, let $\mathcal{B}_{\ell,k} = \{x : \|x - \widetilde{h}_\ell^{(k)}\|_2 \le e_\ell^{(k)}\}$ and let $e_{\ell,\text{cache}}^{(k)}$ bound the discrepancy of all cached $(K_\ell, V_\ell, \mathrm{idxK}_\ell)$ entries readable by position $k$ (combining pre-round drift $E_t$ and intra-block errors from positions $1,\dots,k-1$).
> 1. Certify DASH top-$M$/top-$K$ routing invariance over $\mathcal{B}_{\ell,k}$ and $e_{\ell,\text{cache}}^{(k)}$; if uncertified, **abort certificate and fall back**.
> 2. Propagate $(e_\ell^{(k)}, e_{\ell,\text{cache}}^{(k)})$ through input RMSNorm, attention, residual, and post-attention RMSNorm on their local balls to obtain post-attention bound $e_{\ell,\text{mid}}^{(k)}$.
> 3. If layer $\ell$ is MoE ($\ell \ge 1$), certify MoE top-$r$ routing invariance on $\mathcal{B}(\widetilde{h}_{\ell,\text{mid}}^{(k)}, e_{\ell,\text{mid}}^{(k)})$ (including post-softmax FP32 separation); if uncertified, **abort and fall back**.
> 4. On the certified smooth branch ball, with local Lipschitz constants $L_\ell^{(h)}, L_\ell^{(\text{cache})}$ and local rounding/kernel discrepancy $\eta_\ell^{(k)}$ (equal to $\|\widehat{F}_\ell^{(a)}(\widetilde{h}_\ell^{(k)}) - \widehat{F}_\ell^{(n)}(\widetilde{h}_\ell^{(k)})\|_2$ when $e_\ell^{(k)} = e_{\ell,\text{cache}}^{(k)} = 0$):
> $$e_{\ell+1}^{(k)} \le L_\ell^{(h)} e_\ell^{(k)} + L_\ell^{(\text{cache})} e_{\ell,\text{cache}}^{(k)} + \eta_\ell^{(k)}.$$
> 5. After layer $L-1$, propagate $e_L^{(k)}$ through the final `DeepseekV2RMSNorm`: since the Jacobian of $x \mapsto x / \sqrt{\frac{1}{d}\|x\|_2^2 + \varepsilon}$ has exact spectral norm $1/r(x)$, setting $r_{\min} := \sqrt{\frac{1}{d}\max(0, \|\widetilde{h}_L^{(k)}\|_2 - e_L^{(k)})^2 + \varepsilon} \ge \sqrt{\varepsilon} > 0$,
> $$e_h^{(k)} \le \frac{\|w_{\text{norm}}\|_\infty}{r_{\min}}\, e_L^{(k)} + \delta_{\text{norm}}^{(n)} + \delta_{\text{norm}}^{(a)}$$
> (valid globally without restricting $e_L^{(k)} < \|\widetilde{h}_L^{(k)}\|_2$, including the FP32$\to$BF16 output cast error).

---

### F3 — Equation (98), Equations (84)–(89), and (95)–(101) (pp. 34–39) — **Severity: Blocker**

**As printed:**
$$\epsilon_j \le \|w_j\|_2 e_h + \rho_j, \quad (96) \qquad |(z_a - z_j) - (\tilde{z}_a - \tilde{z}_j)| \le \|w_a - w_j\|_2 e_h + \rho_a + \rho_j, \quad (97)$$
$$\tilde{z}_a - \tilde{z}_j > \|w_a - w_j\|_2 e_h + \rho_a + \rho_j \quad \forall j \ne a, \quad (98)$$
$$\gamma_n = \frac{nu}{1 - nu},\; nu < 1, \quad (100) \qquad |\mathrm{fl}(w^\top h) - w^\top h| \le \gamma_{2d} \sum_{i=1}^d |w_i h_i|. \quad (101)$$

**Re-derivation and decisive flaws:**
1. **Reversed inequality in Eq. (96):** In Eq. (82)–(83) (p. 34), $\epsilon_j$ is the *certificate half-width* that must satisfy $|z_j - \tilde{z}_j| \le \epsilon_j$. Eq. (96) instead writes $\epsilon_j \le \|w_j\|_2 e_h + \rho_j$, which is trivially satisfied by $\epsilon_j = 0$, rendering the certificate unsound! It must be $|z_j - \tilde{z}_j| \le \|w_j\|_2 e_h + \rho_j =: \epsilon_j$.
2. **Quantifier domain error, raw/processed score collision, and native empty-support corner case in Eq. (98):**
   - Section 11.1 (p. 34) drops the bar from $\bar{z}_t$ (Eq. (4)) and uses $z_j$ for *guard-processed* scores, while Section 12.2 writes $z = Wh$ for *raw* linear logits. Eq. (98) quantifies over $\forall j \ne a$ rather than $\forall j \in A_t \setminus \{a\}$, and never requires $a \in A_t$ or $\widetilde{A}_t = A_t$ (which holds only for pure support-masking guards with identical guard state $\widetilde{\mathcal{G}}_t = \mathcal{G}_t$).
   - Static inspection of `modeling_unlimitedocr.py:1168–1172` confirms Baidu's `_uocr_no_repeat_ngram` and `_uocr_page_count_guard` are pure $-\infty$ support masks, **and** reveals an unmodeled corner case: `_uocr_no_repeat_ngram` executes *before* `_uocr_page_count_guard`. If the former bans the sole token `tid` (`page_id` or `eos_id`) that the latter forces, all logits become $-\infty$ ($A_t = \emptyset$) and `torch.argmax` emits token `0`!
3. **Dropped tie-breaking asymmetry AND impossibility of certifying exact native BF16 ties:**
   - Eq. (98) uses strict $>$ for all $j \ne a$, losing the index-aware non-strict $\ge$ for $j > a$ from Eq. (87).
   - **Impossibility theorem for exact ties:** Suppose $a < j$ and native scores tie ($z_a = z_j$). For any valid pairwise bound $B_{a,j} := \|w_a - w_j\|_2 e_h + \rho_a + \rho_j > 0$ satisfying $|(\tilde{z}_a - \tilde{z}_j) - (z_a - z_j)| \le B_{a,j}$, we necessarily have $\tilde{z}_a - \tilde{z}_j \le B_{a,j}$. Thus strict Eq. (98) can **never** hold on a native tie; and even tie-aware $\ge B_{a,j}$ fails whenever the accelerated execution reproduces the native tie ($\tilde{z}_a = \tilde{z}_j$)!
   - **Archived Baidu witness (`docs/coordination/WP-0023/decision.json`, step 84):** Native BF16 scores tied at `58.0` for token `24254` (`"516"`) and token `25089` (`"518"`), where $\mathrm{ulp}_{\text{BF16}}(58) = 0.25$ and half-ULP output rounding in `lm_head(h)` before `.float()` (`modeling_unlimitedocr.py:1167`) is already $0.125$ per path ($\rho_a + \rho_j \ge 0.25$). Every native BF16 tie—and every 1-ULP margin—is uncertifiable by Eq. (98) and forces fallback.
4. **Catastrophic pole / breakdown of Eq. (100)–(101) in BF16 AND unobserved-$h$ circularity:**
   - First, Higham's standard dot-product theorem [7, Eq. (3.5)] gives **$\gamma_d$** (at most $d$ roundings per product term in any summation order), not $\gamma_{2d}$.
   - Second, for Baidu's BF16 precision ($u_{\text{BF16}} = 2^{-8} = 1/256$) and $d = 1280$:
     $$2d \cdot u_{\text{BF16}} = 2560 \cdot 2^{-8} = 10 \not< 1, \qquad d \cdot u_{\text{BF16}} = 1280 \cdot 2^{-8} = 5 \not< 1!$$
     Even at head dimension $d_h = 128$, $2 d_h u_{\text{BF16}} = 256 \cdot 2^{-8} = 1$ (exact division by zero!). Thus Eq. (100)–(101) is **undefined/negative in BF16**! It is only well-defined for **FP32 accumulation** ($u_{\text{FP32}} = 2^{-24} \implies 2d u_{\text{FP32}} \approx 1.53 \times 10^{-4} \ll 1$), which MUST then be augmented with the final **FP32 $\to$ BF16 output rounding** of `lm_head(h)` ($u_{\text{BF16}} |w_j^\top h|$, plus underflow/overflow exclusions).
   - Third, Eq. (101) bounds native head rounding via $|w_j|^\top |h|$, which depends on the **unobserved** native vector $h$. To make $\rho_j$ computable online from $\tilde{h}$ and $e_h$, one must upper-bound $|w_j|^\top |h| \le |w_j|^\top |\tilde{h}| + \|w_j\|_2 e_h$.
5. **MoE routing certificate Eq. (88)–(89) (p. 36–37) vs. pinned `MoEGate`:** In `_sparse_base_impl.py:561–573`, `torch.topk` runs on **FP32 `softmax(logits)`** with `sorted=False`, not on raw logits $u$. In FP32, softmax is only *weakly* monotone (underflow/rounding can collapse $u_e > u_j$ into $s_e = s_j$, where `sorted=False` tie-breaking is not even index-ordered across CUDA reductions), and changing the returned slot ordering of `topk_idx` alters the non-associative `sum(dim=1)` in `moe_infer` (line 821). Furthermore, no analogous certificate is given for DASH's two-stage top-$M$/top-$K$ router.

**Small analytical distinguishing examples:**
- *Example 3A (Guard quantifier failure in Eq. (98)):* Let $\mathcal{V}=\{0,1,2\}$, $A_t = \{0,1\}$ (token 2 banned by guard), raw logits $z = \tilde{z} = (5, 2, 10)$, $e_h = \rho = 0$. The native winner is $a = 0$, yet Eq. (98) with $\forall j \ne 0$ checks $j=2$ and yields $\tilde{z}_0 - \tilde{z}_2 = -5 \not> 0$ (false rejection); conversely, testing $a=2$ on raw logits falsely certifies banned token $2$.
- *Example 3B (Pairwise tightness of Eq. (98) vs. Eq. (84) — sound core):* Let $w_a = (10, 0)$, $w_j = (9.9, 0.1)$ ($\|w_a\|_2 = 10$, $\|w_j\|_2 \approx 9.90$, $\|w_a - w_j\|_2 = \sqrt{0.02} \approx 0.1414$), $e_h = 0.05$, $\rho_a = \rho_j = 0.01$, $\tilde{z}_a - \tilde{z}_j = 0.10$. Eq. (84) fails ($0.10 \not> 1.015$), while amended Eq. (98) succeeds ($0.10 > 0.0271$).

**What remains provable & exact replacement text:**
> **Amended Eq. (96), (98), (101) (Support-aware, tie-aware, computable pairwise certificate):**
> Assume pure support-masking guards with certified identical support $\widetilde{A}_t = A_t \ne \emptyset$ and $a \in A_t$, and assume `lm_head` uses FP32 accumulation ($u_a = 2^{-24}$, $d u_a < 1$) followed by BF16 output rounding ($u_o = 2^{-8}$, no overflow/subnormal underflow). Set computable per-token head bounds:
> $$\rho_k(\tilde{h}, e_h) := u_o(2 + u_o)|\tilde{z}_k| + 2(1 + u_o)\gamma_d^{(a)} |w_k|^\top |\tilde{h}| + \big(u_o + (1 + u_o)\gamma_d^{(a)}\big)\|w_k\|_2 e_h$$
> (exact without dropped higher-order terms via $|\tilde{z}_k - s_k^{(a)}| \le u_o|\tilde{z}_k|$ and $|w_k|^\top|h| \le |w_k|^\top|\tilde{h}| + \|w_k\|_2 e_h$; or tighter direct kernel-difference bound when $e_h = 0$), and set $\epsilon_k := \|w_k\|_2 e_h + \rho_k(\tilde{h}, e_h)$ (correcting Eq. (96)). Define $B_{a,j} := \|w_a - w_j\|_2 e_h + \rho_a(\tilde{h}, e_h) + \rho_j(\tilde{h}, e_h)$. Then $a = \min\operatorname*{argmax}_{j \in A_t} \bar{z}_{t,j}$ is certified if:
> $$\forall j \in A_t \setminus \{a\}: \quad \begin{cases} \tilde{z}_a - \tilde{z}_j > B_{a,j}, & j < a, \\ \tilde{z}_a - \tilde{z}_j \ge B_{a,j}, & j > a. \end{cases}$$
> If $A_t = \emptyset$ (all logits $-\infty$), emit $\min \mathcal{V} = 0$ matching native `torch.argmax`. Exact native ties remain uncertifiable whenever $B_{a,j} > 0$ and must fall back.

---

### F4 — Equation (102), Equations (103)–(105), and Section 12.4 (pp. 40–41) — **Severity: Blocker**

**As printed:**
$$E_{t+1} \le a_t E_t + b_t, \quad (102) \qquad a_t \le a,\; b_t \le b \implies E_t \le a^t E_0 + b \sum_{i=0}^{t-1} a^i = \begin{cases} a^t E_0 + b\frac{a^t - 1}{a - 1}, & a \ne 1, \\ E_0 + tb, & a = 1. \end{cases} \quad (103\text{--}105)$$

**Re-derivation and decisive flaws:**
1. **Missing non-negativity hypothesis ($a \ge 0$, $E_t \ge 0$):** The inductive step $E_t \le U_t \implies a E_t \le a U_t$ is **false** when $a < 0$.
   - *Counterexample 4A:* Set $E_0 = 0, E_1 = 0, E_2 = 1$ (all $\ge 0$) and $a_t = a = -1/2$, $b_t = b = 1$. Both steps satisfy Eq. (102) ($0 \le 1$ and $1 \le 0 + 1$), yet Eq. (103) at $t=2$ gives $E_2 \le 0 + 1(1 - 1/2) = 0.5 < 1$.
2. **Undefined norm on hybrid discrete/growing-length state & common-path assumption:** $S_t$ contains discrete components $(Y_t, \mathcal{P}_t, \mathcal{G}_t)$ (where discrepancy is non-metric) and growing-length tensors $(\mathcal{K}_t, \mathcal{U}_t, \mathrm{idxK}_t)$. Eq. (102) implicitly assumes a common token/routing path and single-token steps $t \to t+1$ rather than variable speculative rounds $t \to t + M_j$.
3. **Append-only KV non-contraction theorem ($a \ge 1$ is mathematically forced!):**
   Let $E_t$ be any monotone norm over the append-only KV/index-key cache history (position-wise sup-norm $\max_{\tau \le P+t} \|\Delta \mathrm{kv}_\tau\|_2$, Frobenius norm, or $\ell_1$ norm). Because previously committed cache entries $0,\dots,P+t$ are **stored verbatim and never contracted**, appending position $t+1$ satisfies:
   $$E_{t+1} \ge E_t \quad \text{for all } t \ge 0.$$
   Therefore, any valid uniform recurrence $E_{t+1} \le a E_t + b$ MUST satisfy **$a \ge 1$**! The contracting regime $0 \le a < 1$ of Eq. (104) is **mathematically unreachable** for a non-evicting KV cache. Moreover, because the newly appended entry's error is amplified by the $L$-layer decoder ($L_{\text{step}} > 1$), in practice $a = \max(1, L_{\text{step}}) > 1$, causing exponential blow-up with token index $t$: even an optimistic $a = 1.05$, $b = 10^{-4}$ gives at $t = 500$ tokens:
   $$E_{500} \le 10^{-4} \cdot \frac{1.05^{500} - 1}{0.05} \approx 7.86 \times 10^7.$$
4. **Checkpoint-replay break-even contradiction (connecting Eq. (102), p. 40–41, and Eq. (42)):**
   Section 12.4 (pp. 40–41) proposes resetting loose bounds by reconstructing exact native state from a checkpoint and charging that cost to $C_F$. However, because an ordinary single-token step from a divergent cache is invalid (as p. 41 acknowledges), resetting to exact native state at $t_0 + \Delta$ from exact checkpoint $t_0$ requires replaying $\Delta$ exact native single-token steps (cost $\Delta c_b$) unless a faster bit-exact multi-token replay exists. Total cost over the $\Delta$ tokens is then:
   $$C_{\text{total}}(\Delta) = C_{\text{spec}}(\Delta) + \Delta c_b > \Delta c_b \implies \mathcal{S}_{\text{decode}} = \frac{\Delta c_b}{C_{\text{spec}}(\Delta) + \Delta c_b} < 1.$$
   **Decisive architectural consequence:** Any exact AVBD verifier that achieves net speedup ($\mathcal{S}_{\text{decode}} > 1$) over long pages cannot rely on drifting caches ($b_t > 0$) plus native $B=1$ checkpoint replay; it must either (i) commit **zero-drift native cache entries** ($b_t = 0, E_t \equiv 0$, so fallback rolls back at most the current uncertified round at cost $O(K)$) or (ii) possess a bit-exact multi-token state-reconstructor strictly faster than $\Delta c_b$ (which itself solves (i)).

**What remains provable & exact replacement text:**
> State explicitly $E_t \ge 0$, $0 \le a_t \le a$, $0 \le b_t \le b$, define $E_t := \max_{\ell,\tau \le \ell_t} \|(\widetilde{K}, \widetilde{V}, \widetilde{\mathrm{idxK}})_{\ell,\tau} - (K, V, \mathrm{idxK})_{\ell,\tau}\|_2$ on certified common-path discrete states, and record the **append-only lower bound** $a \ge 1$ ($E_{t+1} = \max(E_t, L_{\text{step}} E_t + b_t) \le \max(1, L_{\text{step}}) E_t + b_t$). Replace the open-ended checkpoint-replay claim with the **Zero-Drift Commitment Requirement**: either committed cache writes are bit-identical ($b_t = 0 \implies E_t = 0$ inductively, making single-round rollback valid), or any claimed drift-plus-replay scheme must prove its reconstruction cost $C_{\text{recon}}(\Delta) < \Delta c_b - C_{\text{spec}}(\Delta)$.

---

### F5 — Equation (115) and Section 14 (pp. 43–44) — **Severity: Major**

**As printed:**
$$\Omega = (\phi, \pi, \mathcal{C}, \mathcal{Q}, \mathcal{E}, \mathcal{F}), \quad (113) \qquad \mathcal{T}(\Omega) = \mathbb{E}_{I \sim \mathcal{D}}[T_{\text{AVBD}}(I; \Omega)], \quad (114)$$
$$\Omega^* = \operatorname*{argmin}_{\Omega \in \mathfrak{A}} \mathcal{T}(\Omega) \;\text{ s.t. }\; Y_\Omega(I)=Y_\theta(I)\;\forall I \in \mathcal{D}_{\text{admitted}},\; \mathrm{Term}_\Omega(I)=\mathrm{Term}_\theta(I),\; S_t^\Omega \sim S_t^\theta\;\forall\text{ committed } t,\; M_{\text{peak}}(I;\Omega)\le M_{\max},\; N_{\text{image encode}}(I)=1,\; \theta=\theta_0. \quad (115)$$

**Decisive flaws:**
1. **Ill-posed `argmin` (non-uniqueness and non-attainment):** $\mathfrak{A}$ mixes continuous weights $\phi$, policies $\pi$, and algorithms/kernels $(\mathcal{C}, \mathcal{Q}, \mathcal{E}, \mathcal{F})$, with no topology or compactness guarantee. Equality $\Omega^* = \operatorname*{argmin}$ falsely implies existence and uniqueness.
   - *Counterexample 5A (Non-uniqueness):* Scaling draft output weights $(W_o, b_o) \mapsto (c W_o, c b_o)$ ($c > 0$) in Eq. (108)–(109) leaves greedy proposals $\hat{y}_i$, parity, memory, and latency identical $\implies$ infinitely many minimizers.
   - *Counterexample 5B (Non-attainment):* A continuous fallback-threshold knob $\alpha \in (0, 1]$ with $\mathcal{T}(\alpha) = 1 + \alpha$ feasible for $\alpha > 0$ and parity violated at $\alpha = 0$ has $\inf = 1$ and $\operatorname*{argmin} = \emptyset$.
2. **Quantifier, support, environment, and free-variable errors:**
   - No relation is stated between $\operatorname{supp}(\mathcal{D})$ (Eq. (114)) and $\mathcal{D}_{\text{admitted}}$ (Eq. (115)); $\mathrm{Term}_\Omega$, $M_{\text{peak}}$, and $N_{\text{image encode}}$ omit $\forall I \in \mathcal{D}_{\text{admitted}}$.
   - The execution environment/hardware tuple $\mathcal{H}$ (required by Assumption A1 for both determinism and latency/VRAM) is omitted, and execution noise $\omega$ in wall-clock $T_{\text{AVBD}}$ is unmodeled.
   - $\theta = \theta_0$ constrains a variable $\theta$ that is **not** a component of $\Omega$ in Eq. (113).
3. **Constraint ambiguity and redundancy:**
   - If $\sim$ is forward simulation Eq. (23), then $S_0^\Omega \sim S_0^\theta$ plus step simulation already implies $Y_\Omega = Y_\theta$ and $\mathrm{Term}_\Omega = \mathrm{Term}_\theta$. Meanwhile, *"$\forall$ committed $t$"* is ambiguous: AVBD commits at round boundaries $t_0 < t_1 < \dots < t_J$ (jumping by $M_j$ tokens), not at every token $t$.
   - **$N_{\text{image encode}}(I) = 1$ vs. pinned Baidu source (`modeling_unlimitedocr.py:722–779`):** Single-page auto mode (`crop_mode=None`, gundam tiles) runs `sam_model`/`vision_model` on both local tile patches (up to 16) and the global view, and multi-page mode loops over `num_pages`. The constraint must specify *at most one invocation of the baseline visual-encoding stage $P_\theta(E_\theta(I))$ per input*, never repeated across decode/fallback rounds.
   - Universal parity $\forall I \in \mathcal{D}_{\text{admitted}}$ is an oracle constraint, not an empirically verifiable or constructively solvable optimization constraint unless $\mathfrak{A}$ is restricted to a certified class $\mathfrak{A}_{\text{cert}}(\mathcal{H})$ with sound proofs.
4. **Finite-page Wald overshoot and expectation-of-ratio mismatch in Eq. (116) & (112):**
   - For a fixed-$K$ page of length $N$ terminating at stopping time $J = \inf\{j : \sum_{r=1}^j M_r \ge N\}$, Wald's identity gives $\mathbb{E}[J] = \frac{N + \mathbb{E}[\text{overshoot}]}{\mathbb{E}[M]} \ge \frac{N}{\mathbb{E}[M]}$ ($0 \le \text{overshoot} \le K$). Eq. (116) omits this overshoot, underestimating short-page decode time.
   - Across heterogeneous pages $I \sim \mathcal{D}$, $\mathbb{E}_I[N(I)\bar{C}(I)/\bar{M}(I)] \ne \mathbb{E}[N]\mathbb{E}[C]/\mathbb{E}[M]$ (same caveat applies to Eq. (112) on p. 42).

**What remains provable & exact replacement text:**
> Fix frozen parameters $\theta_0$, admitted environment $\mathcal{H}$, admitted input domain $\mathcal{D}_{\text{admitted}}$, and probability measure $\mathcal{D}$ with $\operatorname{supp}(\mathcal{D}) \subseteq \mathcal{D}_{\text{admitted}}$. Let $\mathfrak{A}_{\text{cert}}(\theta_0, \mathcal{H})$ be the set of configurations $\Omega = (\phi, \pi, \mathcal{C}, \mathcal{Q}, \mathcal{E}, \mathcal{F})$ equipped with a sound constructive equivalence proof (Theorem I + amended Lemma II) yielding, for every $I \in \mathcal{D}_{\text{admitted}}$:
> $$(i)\; Y_\Omega(I) = Y_{\theta_0}(I),\quad (ii)\; \mathrm{Term}_\Omega(I) = \mathrm{Term}_{\theta_0}(I),\quad (iii)\; S_{t_j}^\Omega \sim S_{t_j}^{\theta_0} \;\forall\text{ round boundaries } t_j,$$
> $$(iv)\; M_{\text{peak}}(I; \Omega, \mathcal{H}) \le M_{\max},\quad (v)\; N_{\text{vis-stage}}(I; \Omega) = N_{\text{vis-stage}}(I; \theta_0).$$
> Since $\Omega_{\text{base}} \in \mathfrak{A}_{\text{cert}}$ whenever baseline memory fits $M_{\max}$, the feasible set is nonempty, and the well-posed problem is to seek an $\varepsilon$-optimal feasible configuration:
> $$\inf_{\Omega \in \mathfrak{A}_{\text{cert}}(\theta_0, \mathcal{H})} \mathbb{E}_{I \sim \mathcal{D}, \omega}\!\left[T_{\text{AVBD}}(I; \Omega, \mathcal{H}, \omega)\right],$$
> with Eq. (116) amended to state its Wald overshoot term $O(K/\mu_K)$ and single-page homogeneity restriction explicitly.

---

## Audit of Surrounding Claims

### F6 — Local vs. Global Adaptive Control: Equations (49)–(54) (pp. 22–25) — **Severity: Major**

1. **Eq. (52) fails as an analytical stopping criterion under fixed speculative overhead:**
   - Eq. (52) ($\Delta C_K < \frac{C_K}{\mu_K} s_{K+1}$) correctly characterizes when a single $+1$ step improves the local ratio $U(K+1) > U(K)$ under prefix-consistent survival probabilities and positive deterministic/expected costs $C_K, C_K + \Delta C_K > 0$ (missing $\mathbb{E}[\cdot]$ notation relative to Eq. (49)).
   - **However, p. 24's claim that Eq. (52) *"provides a potential analytical stopping criterion"* is FALSE without unimodality!** In GPU speculative decoding, moving from $K=0$ (native decode) to $K=1$ incurs a fixed draft/verifier launch overhead ($\Delta C_0 \gg \Delta C_1$), making $C_K$ non-convex and $U(K)$ non-unimodal.
   - *Counterexample 6A (Premature halt at $K=0$):* Let prefix-consistent survival probabilities be $s_1 = 0.90, s_2 = 0.85, s_3 = 0.80, s_4 = 0.75$ and costs $C_0 = 1.0, C_1 = 2.5, C_2 = 2.6, C_3 = 2.7, C_4 = 2.8$ ($\Delta C_0 = 1.5$, $\Delta C_{1,2,3} = 0.1$). Then $U(0) = 1.000$ and $U(1) = 1.9/2.5 = 0.760 < U(0)$, so Eq. (52) fails at $K=0$ ($\Delta C_0 = 1.5 > 0.9$) and **stops at $K=0$**, missing $U(2) = 1.058$, $U(3) = 1.315$, and $U(4) = 4.30/2.8 = 1.536$!
   - *Exact sufficient condition (provable):* Eq. (52) is a valid stopping criterion over $K' \ge K$ **if** the marginal benefit-to-cost ratio $r_k := s_{k+1}/\Delta C_k$ is non-increasing in $k$ (with $\Delta C_k > 0$), e.g., when $C_K$ is convex ($\Delta C_k$ non-decreasing). For non-convex GPU costs or geometric grids like Eq. (51) ($\mathcal{K} = \{0,1,2,4,8,16\}$), direct argmax over $\mathcal{K}(x_t)$ (Eq. (50)) is required.
2. **Local Eq. (50) vs. Global Bellman Eq. (53) suboptimality:**
   - *Counterexample 6B (Horizon alignment):* Suppose $R=3$ deterministic tokens remain ($p=1$), with $C_0 = 1.0$, $C_1 = 1.4$, $C_2 = 2.2$. Local ratios are $U(0)=1.000$, $U(1)=2/1.4=1.429$ (local winner), $U(2)=3/2.2=1.364$. Eq. (50) picks $K=1$ then $K=0$ for total cost $2.4$, whereas global Bellman Eq. (53) picks $K=2$ for total cost $2.2 < 2.4$.
3. **Minor gaps in Eq. (49)–(54):** Eq. (49) omits terminal truncation when remaining decisions $R \le K$; Eq. (50) lacks tie-breaking; Eq. (53) lists "remaining computational budget" inside $X_t$ (p. 24), which plays no role under unconstrained expected-time minimization with native-only termination Eq. (54) (enforcing a hard time budget would violate parity).

---

### F7 — Terminal, Budget, Tie, and Conditioning Boundaries: Eqs. (5), (9)–(15), (23), (31) (pp. 7–15) — **Severity: Major**

1. **Terminal/budget overshoot & $A=0$ gap in Eq. (11)–(15) and Theorem I (pp. 8–11):**
   - Eq. (11) indexes $i = 1, \dots, K+1$ unconditionally despite prose on p. 9 halting candidate paths at forbidden/terminal boundaries; Eq. (12)–(15) do not encode budget caps (`max_new_tokens`, `max_length`).
   - *Counterexample 7A:* With remaining budget $R=2$ and $K=3$ matching non-EOS tokens, Eq. (12)–(15) computes $A=3$ and $|C_t|=4 > 2$; when $R=1$ at `max_length`, evaluating $S_1^{(d)}$ indexes `position_ids = max_length` out of range.
   - In Theorem I's proof (p. 11), the inductive step opens *"For the first accepted draft token, $\hat{y}_1 = b_1$"* without treating $A=0$, and conducts induction over prefix length $t$ rather than strong induction over rounds $t \mapsto t + |C_t|$ (with $|C_t| \ge 1$).
   - *Amendment:* Cap effective candidate length to $L_{\text{eff}} = \min(K, R - 1)$ (or halt candidate states at first terminal/forbidden boundary $L_{\text{valid}} \le K$), define $A = \min(\{i \in \{1,\dots,L_{\text{valid}}\}: \hat{y}_i \ne b_i \lor \mathrm{Terminal}(S_i^{(d)})\} \cup \{L_{\text{valid}}+1\}) - 1$, commit $b_{A+1}$ **only** if neither a terminal token nor the budget cap was reached in $\hat{y}_{1:A}$, and handle $A=0$ explicitly via strong induction on committed prefix length.
2. **Lemma I / Eq. (23) (pp. 12–13):** The prose restricts Eq. (23) to *"every relevant reachable nonterminal pair"*, which omits checking $\mathrm{Terminal}(S) = \mathrm{Terminal}(\widetilde{S})$ on **terminal** states; furthermore, $\mathrm{Terminal}(\cdot)$ must return the typed termination outcome (`running | eos | length | error`) to preserve `finish_reason`, not a boolean.
3. **Eq. (31) (p. 15) omits conditioning $s_i$ on $R$:**
   - Eq. (31) writes $\mathbb{E}[M \mid R] = \sum_{i=0}^{\min(K, R-1)} s_i$ using unconditional $s_i$ from Eq. (25).
   - *Counterexample 7B:* Suppose 50% of pages have $R=2$ with $s_1(2)=1$ and 50% have $R=10$ with $s_1(10)=0$ (unconditional $s_1 = 0.5$). For $K=1$, Eq. (31) predicts $\mathbb{E}[M \mid R=2] = 1.5$, whereas the exact value is $2.0$.
   - *Amendment:* Replace $s_i$ with $s_i(R) = \Pr(A \ge i \mid R)$ (or $s_i(S_t)$), specify $R \in \mathbb{Z}_{\ge 0}$, and state the empty-sum convention $= 0$ for $R=0$. (Also in Eq. (29)–(30), adopt $0 \cdot \text{undefined} = 0$ when $s_{i-1} = 0$, or keep $\sum_{i=1}^K s_i$ primary.)
4. **Eq. (5) empty support:** Assume $A_t \ne \emptyset$ or specify the native `torch.argmax` fallback to token `0` when all scores are $-\infty$ (reachable if `_uocr_no_repeat_ngram` and `_uocr_page_count_guard` conflict).

---

### F8 — MoE Traffic, Draft Indexing, Proof Register, and Experiment Formulas (pp. 29–33, 41–48) — **Severity: Minor to Major**

1. **Section 10 MoE accounting (pp. 29–33):**
   - Eq. (73)–(74) ($r \le U_m \le \min(E_r, mr)$, $\eta_m = mr/U_m$) require $m \ge 1$ ($U_0 = 0 < r$).
   - **Jensen direction (useful strengthening):** Since $p \mapsto 1 - (1-p)^m$ is concave for $m \ge 2$, uniform i.i.d. Eq. (75) is an **upper bound** on $\mathbb{E}[U_m]$ under independent non-uniform expert frequencies ($\sum_e \pi_e = r$).
   - **Rejection break-even on MoE weight loads:** Eq. (79)–(81) evaluate traffic per *processed* position $m$, not per *committed* token $M$, and omit shared experts $E_s = 2$ (and note layer 0 is dense: `first_k_dense_replace = 1`). For Baidu ($E_r=64, r=6, m=8$, $\mathbb{E}[U_8] \approx 34.87$), routed-expert weight traffic per committed token breaks even only when $M > 34.87/6 \approx 5.81$; at $p=0.8, K=7$ ($m=8$), $\mu_7 = 4.16 < 5.81$ yields **higher** routed-expert weight loads per committed token than sequential decoding!
   - **Pinned native code note:** `DeepseekV2MoE.moe_infer` (`_sparse_base_impl.py:751–824`) **already** groups multi-token batches by distinct active expert (loading each of the $U_m$ experts once across the batch), which is also where batch-dependent GEMM tiling alters BF16 arithmetic.
2. **Section 9 / Theorem V scope note (pp. 25–27):** Native `modeling_deepseekv2.py:516–517` also concatenates FP32 `past_kv._dash_idx_k[layer]` at every decode step ($12 \times 128 \times 4 = 6{,}144$ B/pos, 10% of $B_{\text{KV}}$); any incremental cache must include `_dash_idx_k` to eliminate quadratic concatenation. In speculative decoding with rejection, incremental append volume scales as $\approx (m/\mu_K) N B_{\text{KV}}$ rather than $N B_{\text{KV}}$ (still $\Theta(N)$ for bounded $K$).
3. **Section 13 draft off-by-one indexing (pp. 41–42):** Eq. (106)–(109) defines $s_0^{(d)} = W_p h_t + b_p$, $s_{i+1}^{(d)} = D_\phi(s_i^{(d)}, E_d(\hat{y}_i), P_d(V))$, $q_i = \mathrm{softmax}(W_o s_i^{(d)} + b_o)$, $\hat{y}_i = \operatorname*{argmax}_j q_{i,j}$. Generating $\hat{y}_1$ from $s_1^{(d)}$ requires an undefined $\hat{y}_0$! Fix by either setting $\hat{y}_0 := y_t$ explicitly or indexing $q_i = \mathrm{softmax}(W_o s_{i-1}^{(d)} + b_o)$ for $i=1,\dots,K$ with $s_i^{(d)} = D_\phi(s_{i-1}^{(d)}, E_d(\hat{y}_i), P_d(V))$. Also Eq. (111) ($\nabla_\theta \mathcal{L}_{\text{draft}} = 0$) should be written as a stop-gradient / frozen-$\theta$ constraint ($\theta$ fixed at $\theta_0$).
4. **Section 15 Proof Register (pp. 44–45) overstatements:** P6, P9, P11, and P13 claim *"Derived"* / *"Conditional induction proof"* / *"Conditional interval proof"* without disclosing the gaps in F1–F4 and F6; all four require downgrade to *"Incomplete — requires amendment"* until patched.
5. **Section 16 Experiment A–C formulas (pp. 46–47):** Eq. (119) ($\Delta_K = \|\widetilde{K}-K\|$, $\Delta_V = \|\widetilde{V}-V\|$) leaves the norm unspecified and omits $\Delta_{\text{idxK}}$; Eq. (122) ($\mathcal{S}_{\text{oracle}}$) holds only away from terminal truncation, under constant $c_b$, and ignores misprediction rollback cost inside $C_C(K)$.

---

## Verified Sound Claims and Preserved Mathematical Core

To distinguish salvageable foundations from defective claims, the following parts of Research Draft 0.1 were re-derived and verified as **mathematically sound** (within their stated scope):

- **Conditional exactness framework (Theorem I & Corollary I, pp. 10–12):** Once Eq. (11)–(15) add explicit terminal/budget/forbidden truncation, $A_t \ne \emptyset$ handling, and the $A=0$ inductive base, Theorem I correctly reduces whole-sequence and downstream deterministic-metric parity ($\Delta_{\text{accuracy}} = 0$, Eq. (21)–(22)) to assumptions A1–A5.
- **State-divergence counterexample (Sec. 5, p. 13):** The 2-token scalar example ($c_{\text{native}}=0, c_{\text{fast}}=2$, $z(c)=(1-c,c)$) cleanly demonstrates why single-token parity does not imply continuation parity.
- **General and homogeneous acceptance expectations (Theorem II Eqs. (24)–(30), (32)–(35), pp. 14–17):** The tail-sum identity $\mathbb{E}[A] = \sum_{i=1}^K s_i$, homogeneous geometric sum $\mu_K(p) = (1-p^{K+1})/(1-p)$ ($0 \le p < 1$), limit $K+1$, Corollary II diminishing-returns check ($0.8^9 \approx 0.1342$), and plotted curves on p. 17 are exact.
- **Accounting identities, stationary break-even, Amdahl ceiling, and WP-0050 worked example (Sec. 7 Eqs. (36)–(47), pp. 18–22):** Finite-page accounting Eq. (36)/(39), ergodic renewal limit Eq. (40)–(41) (for stationary rounds and constant $c_b$), break-even Eq. (42)–(43), Amdahl Eq. (46)–(47) (when $T_{\text{fixed}}^{(a)} = T_{\text{fixed}}$), and all numerical checks against WP-0050's `52.26 s` warm baseline ($\mu_4(0.9)=4.0951$, $\mathcal{S}_{\text{decode}} \approx 1.638$, $T_{\text{AVBD}} \approx 33.94\text{ s}$; $\mu_4(0.5)=1.9375$, $\mathcal{S}_{\text{decode}} = 0.775$) are exact.
- **Finite-horizon Bellman recursion (Sec. 8.3 Eqs. (53)–(54), pp. 24–25):** Backward induction is sound under finite action sets, strictly decreasing remaining token cap ($\ge 1$ committed decision/round), finite expected costs, and finite/measurable sufficient decision state.
- **Logical KV append-write complexity and arithmetic (Theorem V Eqs. (55)–(64), pp. 25–27):** Baidu's architectural dimensions ($L=12, d=1280, |\mathcal{V}|=129280, H_{\text{KV}}=10, d_h=128, E_r=64, r=6, E_s=2$) match pinned `config.json`; $B_{\text{KV}} = 61{,}440$ B, Eqs. (58)–(64), and the $N=500, P=0$ figures ($W_{\text{avoided}} = 7{,}664{,}640{,}000$ B, $7.695$ GB vs. $30.72$ MB decimal, $99.60\%$ reduction) are algebraically exact.
- **Uniform MoE occupancy and Roofline bounds (Sec. 10.3–10.4 Eqs. (75)–(78), pp. 30–32):** Linearity of expectation over negatively correlated indicators gives exact $\mathbb{E}[U_m] = E_r[1 - (1 - r/E_r)^m]$, matching $\mathbb{E}[U_8] \approx 34.9$ ($34.875$) for $E_r=64, r=6$; Roofline inequalities Eqs. (76)–(78) are sound.
- **Interval-separation principle & pairwise row-difference insight (Sec. 11.2–11.3 Eqs. (82)–(87) & Eq. (97), pp. 34–39):** Given valid enclosures $\ell_j \le \bar{z}_j \le u_j$ on non-empty $A_t$, Eq. (84)/(86)/(87) are sound; and using $\|w_a - w_j\|_2$ in Eq. (97) is genuinely tighter than $\|w_a\|_2 + \|w_j\|_2$ for correlated vocabulary rows (Example 3B).
- **Experimental falsification ordering & epistemic candor (Sec. 16 & 18, pp. 46–51):** Experiment A (two-position verifier parity) and Experiment C (oracle-draft cost ceiling) are mathematically well-ordered falsification tests before any draft training, and the manuscript candidly labels P14–P17 unproved/unmeasured.

---

## Evidence Limits

1. **Scope of static verification:** This review establishes mathematical validity/invalidity of proofs, equations, and static consistency with pinned Baidu source (`config.json`, `modeling_deepseekv2.py`, `modeling_unlimitedocr.py`, `_sparse_base_impl.py`, `dash_attention.py`) and archived public receipts (`WP-0023`, `WP-0050`).
2. **Quantities not established here (empirically open):** Actual multi-token verifier logit/KV discrepancies ($\Delta_z, \Delta_h, \Delta_K, \Delta_V, \Delta_{\text{idxK}}$) on RTX 5070 Ti BF16 kernels; empirical frequency of BF16 ties and sub-ULP margins; empirical DASH/MoE routing margins and expert overlap correlation; real wall-clock latency split ($T_{\text{fixed}}$ vs. $T_{\text{decode}}$) and cache-copy share on Baidu; attainable draft acceptance rates $p_i$ and draft cost $C_D$.
3. **Non-execution boundary:** Per WP-0052 authorization, zero code, model runs, CPU/GPU fixtures, benchmarks, or hardware probes were executed. No ledger edits, commits, or pushes were made; WP-0051's ordinary-stock reference and saved-output priority remain untouched.
