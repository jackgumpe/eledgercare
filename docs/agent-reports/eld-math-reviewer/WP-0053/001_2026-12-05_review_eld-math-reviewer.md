# WP-0053 / 001: Final Referee Vote on AVBD Commentary

- **Role / Session / Model:** `eld-math-reviewer` · session `9332267c-0e28-494d-9f19-1d4c96684bc3` · requested Gemini 4 Neon / `xhigh` · actual Antigravity CLI, Gemini 4 Neon (`XHigh` selected; backend effort unexposed).
- **Bindings:** WP-0052 close base `666f896ab0308cff9b72e29fe3ac40a488ffc8a6` · WP-0053 reservation `00b317433e08ea41869577514905942d8e38d23d` · 10-page commentary SHA-256 `81049fc819dccb5c481c5d4e3e5a044e96669f6b069daa776899cac033c627a8` (all 10 rendered pages read) · prior review [WP-0052 / 001](../WP-0052/001_2026-12-05_review_eld-math-reviewer.md) · `2026-12-05T23:45:00Z` · chair/next owner `eld-coordinator`.
- **Final Vote:** **Conditional — Retain Conditionally / Park** (do **not** pursue AVBD now; do **not** drop permanently; do **not** write Draft 0.2).

## Technical Assessment

The commentary delivers clear **specification improvements**, while the **mechanism** and **empirical value** remain open:

1. **Commit/abort and terminal cases (pp. 3–4):** Expanding $S_t$ to $h_t$, KV, DASH index history $D_t$, rotary/page metadata, guards, and phase—with checkpoint/journal/private-buffer state $\widetilde{S}_t$ and the exact three-way stop table (`EOS`: no append/forward; `max_length`: append/no forward; exhausted `max_new_tokens`: append and forward)—remedies WP-0052's core state omissions. However, `Abort` states only $\sim$ without proving non-interference on $S_c^{\text{native}}$ and mutable native side stores (`_dash_idx_k`, `_page_rope_state`, `_uocr_pg`, `guard_st`), and commits must buffer output streaming until certified.
2. **Causal cache enclosure (p. 5):** Adding $c_{\ell,k}$ and $L_{\ell,k}^{(c)}$ fixes Eq. (94)'s cross-position KV blind spot, but leaves $\|\cdot\|_\mathcal{C}$, concrete Baidu constants, and inductive per-layer branch certification across discontinuous DASH and MoE (`norm_topk_prob=false`) routers unconstructed.
3. **RMSNorm, head rounding, support, ties, and BF16 (pp. 6–7):** Adding final RMSNorm ($L_R \le \|w\|_\infty/\sqrt{\varepsilon}$), correcting Eq. (96) ($|z_j-\tilde{z}_j|\le B_j$, $\epsilon_j:=B_j$), restoring tie-aware Eq. (98) over permitted competitors, noting processed-score enclosures, and acknowledging BF16-before-FP32 head rounding are sound. Still missing are a computable Baidu $\rho_j$ (resolving Eq. (101)'s BF16 $2du=10$ pole and unobserved-$h$ dependence) and `sorted=False` MoE summation-order handling; exact BF16 ties stay uncertifiable under positive $B_{a,j}$.
4. **Set-valued step and checkpoint recovery (pp. 7–8):** Enforcing $S_t^{\text{native}}\in\mathcal{U}_t$ with recovery from intact $S_c^{\text{native}}+J_{c:t}$ before any uncertain publication is logically valid yet **non-constructive**: no Baidu abstract-transfer operator is supplied, publication buffering is essential so rollback cannot retract streamed tokens, and tightness remains unproved.
5. **Displaced work vs. critical path (pp. 8–9):** $\Delta T = \Delta T_{\text{fixed}} + \sum_{j=1}^J[B_j - V_j - D_j - O_j - R_j] > 0$ properly replaces uniform-$c_b$ and six-page OLS-$f$ claims, provided serial sums become realized critical-path wall time under stage overlap over a candidate-independent corpus denominator.

## Product Priority, Paper Value, and Reopen / Stop Gates

**Judgment and opportunity cost:** Neither an unmeasured $f$, nor BF16 ties, nor occasional replay alone refutes AVBD, so permanent dropping is premature. Yet **product opportunity cost** is decisive: WP-0051 ([field audit](../../../coordination/WP-0051/field-audit.md)) showed 2/9 target invoice fields were already emitted accurately by stock OCR and lost at the continuation-table mapper, while 3/9 were raw OCR errors that exact acceleration preserves unchanged. Historical WP-0050 timing (`52.26 s` mean across six warm synthetic base-mode pages) supplies a baseline comparator only, not $f$ or verifier costs. eLedgerCare should prioritize **saved-output continuation-table field matching** and retain ordinary stock as reference.

**Further paper drafting:** **Not worthwhile now.** Specification gaps are diagnosed; writing Draft 0.2 before measuring Baidu's latency breakdown and kernel behavior adds prose without retiring feasibility risk.

**Concrete conditions to reopen (only after continuation-table matching and an explicit latency priority) or stop:**
- **Gate 1 — Offline CPU draft ceiling:** On archived stock traces under Q0 guards, reach $\mu_4 \ge 2.0$ with a lightweight draft; **stop** if $\mu_4 < 1.5$.
- **Gate 2 — Stock timing attribution:** Profile single-page stock inference to separate $T_{\text{fixed}}$, device kernels, copy/allocator time, and host/sync overhead; **stop** if amortizable time cannot support $\ge 1.2\times$ end-to-end speedup even under oracle acceptance.
- **Gate 3 — Parity & net value:** Implement a dedicated multi-query decode path with buffered publication and intact rollback, pass **100% exact token/state/stop parity** on archived and held-out pages with zero uncertified commits, and realize $\Delta T > 0$ ($\ge 20\%$ end-to-end speedup including $D_j, O_j, R_j$); **stop** on any uncertified mismatch or oracle $\Delta T \le 0$.

*Compliance:* Static inspection only; zero code, model, benchmark, or hardware execution; no commits or edits elsewhere; returned to `eld-coordinator` for unchanged publication.
