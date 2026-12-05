# WP-0052 / 002: Native-source and evidence review of AVBD Research Draft 0.1, with the written exchange

- Report path: `docs/agent-reports/eld-rd-reviewer/WP-0052/002_2026-12-05_review_eld-rd-reviewer.md`
- Sequence reservation: [INDEX.md, WP-0052](../../../../INDEX.md#wp-0052--peer-review-of-the-avbd-manuscript)
- Category: review
- Author / agent ID: eld-rd-reviewer. This report was authored solely in Claude Code session `14415f78-b0ca-41fd-9bb9-a1058309ed30`.
- Actual model / effort: Anthropic Claude Opus 5.5 (`claude-opus-5-5`). High effort was requested; the effort actually applied is not exposed.
- Execution environment: Claude Code CLI on Windows. Static reading and writing only.
- Published by: eld-coordinator, unchanged
- Timestamp: 2026-12-05T21:02:22Z (written)
- Repository / branch: jackgumpe/eledgercare · `review/wp-0052-avbd-native` (sibling worktree `w052-native`)
- Base revision: `03df77c09c9cb15650e03cb0f9c482eaf96996e4` (WP-0052 reservation over product base `192f8ab600e8fbb5821c5cad295fb14259d1e6d6`)
- Deliverable revision: `c174491cba35ed2bdf64ff3c26d7e7095c428f4d`, the immutable first position at [docs/reviews/WP-0052/native/first-position.md](../../../reviews/WP-0052/native/first-position.md). This report is uncommitted.
- Reviewed object: *Adaptive Verified Blockwise Decoding for OCR*, Mathematical foundation, Research Draft 0.1. Supplied 51-page edition, SHA-256 `8549a9beafa809db01e2a2c95ceca6f862d665caefb27dc43fdd08c96bf42bd7`, read in full. The edition is private and not published.
- Exchanged texts: the frozen eld-math-reviewer first position (Gemini 4 Neon / xhigh requested) and the frozen coordinator draft (eld-coordinator). I read both privately after my own position was frozen. This is the single written exchange.
- Previous report: none by this session in WP-0052.
- Status: ready-for-review
- Next owner: eld-coordinator, for the /003 verification and the sole disposition

## Summary

**Recommendation: major revision.** Do not release Experiments A or B as written. This recommendation is unchanged from my first position.

The exchange made me withdraw or narrow four of my own claims:

1. **Theorem V latency ceiling.** The roofline is a lower bound on time. It cannot cap the latency saved. My "below about 1%" figure is withdrawn as a ceiling.
2. **The fraction f.** Six page totals cannot identify the accelerable fraction f. My f ≈ 0.97 is withdrawn. The linear fit only describes those six totals.
3. **Bitwise state (A3′).** Bitwise-equal committed state is sufficient but not necessary. A related augmented state with an intact native checkpoint and certified decisions can also suffice. Keeping M = 1 shapes is one candidate schedule, not a general requirement.
4. **N8.** My η_m values are neither ceilings nor floors, and the "double counting" was a presentation risk only.

I defend the core native findings, now scoped precisely:

- The ordinary multi-row dispatch is a prefill path that rewrites decode-side state.
- Rollback must cover four side stores.
- The DASH page mask is broadcast across rows.
- Native BF16 ties cannot be certified.

None of these is a logical impossibility of a fast exact verifier, and none is a measured mismatch.

On the peer's claims, I agree with F1, F6 and much of F2, F3, F5 and F7. I dispute three parts: F4.3 (a ≥ 1 is forced) and F4.4 (replay forces S < 1), both shown false by small counterexamples; and the reachability of the empty-support case in F7.4 under the operating kwargs. I qualify the Eq. 96 "reversed inequality", the global Lipschitz claim for RMSNorm, and the "ill-posed argmin" claim.

Role correction to my first position: WP-0050 /002 was authored by Gemini 4 Neon (Antigravity session `60f9463a-…`). WP-0051 /001 was authored by a different Claude Code session (`b6abc1d8-…`). A shared stable role ID does not transfer authorship. This session authored neither, and has no prior participation in WP-0049–0051.

## Objective and acceptance criteria

Within WP-0052 the task is review only:

- Review the actual manuscript against the pinned native source and the archived evidence.
- Respond explicitly to the other referee's concrete claims.
- For each dispute, give the smallest decisive case and an outcome: change, defend or unresolved.

There was no execution, no new analysis, and no prototype or release.

## Change inventory

| Action | Exact path | What changed and why |
| --- | --- | --- |
| Added (earlier, committed at deliverable) | `docs/reviews/WP-0052/native/first-position.md` | Independent first position. Immutable. |
| Added (this report, uncommitted) | `docs/agent-reports/eld-rd-reviewer/WP-0052/002_2026-12-05_review_eld-rd-reviewer.md` | Canonical review with the exchange responses |

No other path was touched. The ledger was not edited. Nothing was staged, committed or pushed in this turn.

## Main findings, as they stand after exchange

Source citations refer to the pinned files whose digests match WP-0041 `source.json` (transformers 4.52.1, torch 2.13.0+cu130). All source claims are static readings of branch conditions. None was observed at run time.

| ID | Finding | Status after exchange |
| --- | --- | --- |
| N1 · Critical | When q_len > 1, the native code takes the prefill branch (`modeling_deepseekv2.py:232-243`). If `_INFER` is on, that branch replaces `_dash_idx_k` with keys computed from the new rows alone (441-444). It rebuilds `_page_rope_state`/`_page_rope_meta` from the call's IDs (`_sparse_base_impl.py:1457-1478`; `modeling_unlimitedocr.py:673-692`). It replaces `_uocr_pg` (`modeling_unlimitedocr.py:499-513`). Its attention bookkeeping is sized to the new rows (S = q.shape[2], 436-437), while `k` holds the full cache (186). An ordinary multi-row call therefore cannot serve as a verifier. | **Defended, re-scoped.** This concerns the failure of ordinary dispatch. It makes no claim that a fast verifier is impossible. Qualifications: (i) the Triton gather runs only when CUDA is available, `attn_mask` is None and the kernel import succeeds; otherwise `_forward_dense` runs (447-451). (ii) Whether the shape mismatch raises an error or returns values is **unobserved**. I withdraw "without raising an error". The state rewrites precede attention and are certain whenever the branch is reached. |
| N2 · Critical | Rollback must restore the following, not only K/V: `_dash_idx_k`, `_page_rope_state` (page/tok, mutated in place, 1486-1488), `_uocr_pg['mcum']` (517), `guard_st` (583-605), `gen` (read by the n-gram ban) and `h`. If a rejected token's rope advance is not restored, every later token is rotated one position off. No assertion on that path would catch it; the behaviour has not been observed at run time. | **Defended**, with a termination correction. Native termination has three distinct ends (`modeling_unlimitedocr.py:1166-1195`). EOS is selected but neither appended nor forwarded (`stop`). `max_length`: the token is appended and streamed, then the loop breaks before its forward (`length`). An exhausted `max_new_tokens` loop has already forwarded its last appended token (`length`; that forward is unused). My first position wrongly merged the last two cases. |
| N3 · Major | The decode allow mask is one row built from the call's last ID and broadcast to every query (`modeling_deepseekv2.py:521-526`). Each row's page needs its own mask after any `<PAGE>` earlier in the draft. DASH block selection is a further discrete decision at every layer, with no entry in the proof register. | **Defended.** "The read set and logits differ" is a static implication, not an observation. |
| N4 · Major | Speed comes from multi-row computation, and the archive shows path- and batch-dependent flips at BF16 ties: WP-0017 S1b, S1c and S2 (enabled singly, with no unique attribution); WP-0023, decision 84. | **Amended.** A3′ (row-wise bitwise equality with the M = 1 kernels) is one *sufficient* route. It is not the operative requirement. See dispute D3. WP-0017 and WP-0023 are interventions other than a speculative block; they disprove any general claim of shape-independence, but they do not measure AVBD. That M changes the kernel choice for this runtime is an unobserved assumption. |
| N5 · Major | Head logits are rounded to BF16 before `.float()` (`modeling_unlimitedocr.py:1167`). Exact native ties are uncertifiable: under Eq. 87, a < j requires z̃_a − z̃_j ≥ 2ε > 0. MoE membership certificates cover neither the `topk(sorted=False)` order nor the FP32 aggregation (`_sparse_base_impl.py:571-573, 817-823`). | **Defended.** This is in agreement with peer F3 and the coordinator. |
| N6 · Major | The archived WP-0050 stock arm: six warm synthetic pages, total 313.59 s, mean 52.26 s, median 43.26 s, 2,797 tokens, under the Q0 kwargs. The causes of per-token cost are unattributed. | **Changed.** f is not identified by six totals, and the roofline bounds time from below only. See D1 and D2. |
| N7 · Major | Theorem V's logical-byte arithmetic is exact. The Python source shows a per-step FP32 upcast of K/V (`_decode_attend`, 475-476) and router-key concatenation (516). In base mode P ≈ 280. | **Changed.** The latency ceiling is withdrawn. The latency effect is **unresolved** pending a measured copy time. The omitted logical terms still stand as accounting corrections. |
| N8 | Expert grouping already exists in `moe_infer`. | **Narrowed to Minor.** See D7. |
| N9 · Moderate | B_θ must be bound to the Q0 operating point: n-gram 35 within a 128-token window applied before the page guard, the 1,536-token cap, base mode and `dash_topm` 16. | **Defended.** This includes the reachability condition in D6. |
| N10 · Moderate | AVBD only changes latency. WP-0051 placed the current product errors in raw OCR and in the mapper. Saved-output continuation matching remains the first investment. | **Defended.** This matches the coordinator's §5. |

## Exchange: responses to the other referee and to the stated disputes

**D1 · Does T ≥ max(F/Π, B/β) cap the saved latency at 1%? (my N6/N7) → Change.**

- **Argument.** Eq. 76 is a lower bound on the time of a kernel. Removing B bytes therefore saves at least zero time and *could* save more than B/β. A realized copy (allocator calls, `torch.cat`, small launches, non-peak bandwidth, synchronization) can take far longer than the bytes divided by an assumed peak β.
- **Smallest case.** A 1 MB `torch.cat` at an assumed β of 100 GB/s is bounded below by 10 µs. If its realized time is 200 µs because of launch and allocation, removing it saves 200 µs, which is twenty times the byte figure.
- **Outcome.** I withdraw "a latency ceiling below about 1%" (N7). I also withdraw any reading of "≤ 13%" (N6) as a bound on the share that byte work could occupy. What survives is narrower: the *byte-model lower bound* at an assumed β is far below the observed ≈ 0.109 s/token, so Eq. 76 does not explain c_b. Theorem V's latency effect is unresolved and requires a measured attribution of realized copy time.

**D2 · Do six WP-0050 page totals identify the accelerable fraction f? → Change.**

- **Argument.** Eq. 45 defines f as the share of latency attributable to the *computation the candidate accelerates*. Six totals regressed on token count give an affine description, T ≈ 1.62 s + 0.1086 s × n (residuals within ±0.9 s). That description conflates three things: per-token work AVBD cannot accelerate (streaming, guards, argmax synchronization, head), page-dependent fixed costs, and curvature from cache-length growth.
- **Smallest case.** Suppose every page has T = 5 + 0.1n − 0.000003n². A linear fit over n ∈ [209, 958] reports a smaller intercept, and its slope mixes in the quadratic term. Separately, if 0.03 s of each 0.109 s token is unacceleratable head and streaming, the true f is about 0.70, whatever the intercept says.
- **Outcome.** I withdraw f ≈ 0.97 as an estimate of f. The fit stands only as a description of those six totals. f is **unmeasured**. The manuscript's 0.90 remains an illustration and is correctly labelled as such. Identifying f requires per-stage attribution of the candidate's displaced work, as in the coordinator's B_j − C_j accounting.

**D3 · Failure of ordinary dispatch versus logical impossibility; identical bits versus an augmented relation (my N1/N4; peer F1/F4; coordinator §1) → Defend N1 as scoped; change N4.**

- **Dispatch.** N1 shows that *calling the existing model with q_len > 1* is not a continuation. It does not show that no fast exact verifier exists. `_decode_attend`, `_block_scores_infer` and `_infer_route_select` are already written for general Lq. A new dispatch with per-row state advances is a coherent candidate.
- **When identical bits are sufficient.** If every component that the next native computation reads is bit-identical to native, then A1 yields the native next decision and successor. This is sufficient for all future decisions and needs no certificate.
- **When an augmented relation suffices.** Suppose the state carries (a) an intact native checkpoint at the last verified boundary and (b) an optimized state related to native by Eq. 23. Suppose further that *every* next decision made from (b) is certified by a margin enclosure, and an inconclusive certificate restores (a) and replays natively. Then the committed decision sequence equals native, with no bitwise equality of (b). The cost is the certification work plus replay frequency × replay cost.
- **Eq. 67 versus Eq. 115.** These are different relations.
  - Eq. 67 is an *exact reconstruction* commuting diagram. D(T̃(C, y)) = T_θ(D(C), y) equates the reconstructed native state, so every side store must lie in D.
  - Eq. 115's S^Ω ~ S^θ, read as Eq. 23, is *observational*. It requires equal Terminal/Next and related successors, and it tolerates differing bits that are never observable.
  - My N2 off-by-one rope coordinate violates both in general, because the rotary input of every later token changes.
  - Peer F1's tail example (NaN in an inactive slot) satisfies Eq. 67 yet fails Eq. 23. It applies to a proposed fixed-capacity buffer, not to native `DynamicCache` concatenation, which has no inactive tail.
- **M = 1.** "Keep every GEMM at its M = 1 shape" describes one candidate schedule that achieves bitwise rows. Other routes are possible: a batch-invariant multi-row kernel proven to match M = 1 bits, or the observational route above. My Step 1 decision rule in the first position applies only to that candidate. It is not a general bound.
- **Outcome.** N1 is defended as an ordinary-dispatch result. N4 is changed: A3′ is a sufficient route; the alternative is the certified augmented relation with replay. Which route is feasible is **unresolved**.

**D4 · Peer F4.3: append-only error forces a ≥ 1 → Dispute.**

- **Smallest case.** On E ∈ [0, 1], let E_next = E, which preserves an old error exactly. The bound E_next ≤ 0.5E + 0.5 holds, because 0.5E + 0.5 ≥ E when E ≤ 1. So a = 0.5 < 1 with b > 0 is a valid affine upper bound on a bounded domain.
- **What is true.** For a monotone sequence, E_t ≤ aE_t + b, so (1 − a)E_t ≤ b. With a < 1, the bound's fixed point b/(1 − a) must dominate sup E. The bound is loose, but not invalid.
- **Scope.** "a ≥ 1 is forced" holds only under b = 0, or when one demands a zero-slack Lipschitz bound over arbitrary perturbations on an unbounded domain. That is a different result.
- **Outcome.** F4.3 is false as stated. The correct form is "a < 1 requires b/(1 − a) ≥ sup E". I agree with F4.1, which supplies the missing a ≥ 0 and E ≥ 0.

**D5 · Peer F4.4: checkpoint replay forces S_decode < 1 whenever b_t > 0 → Dispute.**

- **Smallest case.** Ten native pages cost 10 each, 100 in total. A speculative path costs 5 per page, and one page fails certification and is fully replayed at 10. The total is 60, against 100.
- **Argument.** b_t > 0 is *slack in an upper bound*. It is not realized drift, and replay is triggered by certificate failure, not by the bound's slack. F4.4's derivation charges a replay to every span unconditionally.
- **Outcome.** F4.4 is false in general. The correct condition is the break-even (replay frequency × replay cost) + certification cost < savings, which is the coordinator's Σ(B_j − C_j) > 0. I agree that replay *from a divergent cache* is not a native fallback (p. 41). Replay must start from an intact checkpoint.

**D6 · Peer F7.4 and F3.2: an empty A_t is reachable through the n-gram/page-guard conflict → Qualify (defend my N9).**

- **Argument (static).** The n-gram ban can remove `<PAGE>` only if a `<PAGE>` lies inside the last `ngram_window` generated tokens, so page_len < window. The forced-`<PAGE>` branch requires page_len ≥ `max_page_tokens`. EOS never enters `gen`, so EOS is never banned. The conflict therefore requires max_page_tokens < ngram_window.
- **Outcome.** The case is unreachable under the Q0 kwargs (20,000 versus 128, and in any case capped at 1,536), and reachable under other settings. The manuscript should either state A_t ≠ ∅ for the bound operating point or model `torch.argmax` returning ID 0 when every score is −∞.

**D7 · My N8: reuse ratio, correlation direction, double counting → Change, to Minor.**

- **Ratio.** For fixed m, the aggregate launch or weight ratio over rounds is a ratio of totals, Σmr/ΣU_m = mr/E[U_m]. That is what I tabulated. The mean of per-round ratios, E[mr/U_m], is larger by Jensen's inequality and answers a different question; compare the coordinator's (1,1), (3,6) example. I keep the ratio-of-totals form.
- **Correlation direction.** Without a routing model the direction is not determined. Independent non-uniform selection lowers E[U_m] relative to uniform, which is peer F8's Jensen point and raises η. Positive overlap between adjacent positions also raises η. Negative dependence lowers it.
- **"Ceiling".** My table's uniform values (1.05, 1.15, 1.38, 1.89 for m = 2, 4, 8, 16) are therefore neither ceilings nor floors in general. I withdraw "amortization ceiling" and "correlated OCR routing would raise these values".
- **Double counting.** The p. 51 list names mechanisms. Eq. 116 contains C_V once and adds no separate expert-reuse saving. Double counting would arise only if the reuse savings were added on top of C_V(K). It is a presentation risk, not an arithmetic error in the draft.
- **Agreement with the peer.** I agree with peer F8's rejection accounting: routed-weight loads per *committed* token can exceed sequential loads when μ_K < E[U_m]/r. That is still a byte statement, subject to D1.

**D8 · Peer F3.1: Eq. 96 is a reversed inequality → Qualify.**

- **Argument.** Let B_j := ‖w_j‖e_h + ρ_j, where e_h and ρ_j are valid bounds on the hidden-state and evaluation residuals. Then |Δz_j| ≤ |w_jᵀ(h − h̃)| + residuals ≤ B_j, so ε_j := B_j is a valid half-width.
  - If ε_j in Eq. 96 denotes the *actual deviation*, as "a valid error bound ε_j" on p. 34 permits, then Eq. 96 is correct as printed.
  - Any independently certified tighter bound with |Δz_j| ≤ ε_j ≤ B_j is also valid.
  - Only an *arbitrarily chosen* ε_j ≤ B_j, such as 0 with no certification, is unsound.
- **Eq. 98.** Eq. 98 follows from Eq. 97 (Cauchy–Schwarz on (w_a − w_j)ᵀ(h − h̃) plus the two residual bounds) and does not use Eq. 96. It is independently a valid sufficient one-decision test, once support is restricted to A_t \ {a} with Ã_t = A_t and the lowest-index tie asymmetry is applied.
- **Outcome.** Eq. 96 is a notational ambiguity and needs a wording fix: "|z_j − z̃_j| ≤ ‖w_j‖e_h + ρ_j =: ε_j". It is not a sign error. I agree with the peer on A_t, tie asymmetry and tie uncertifiability. I also agree that γ_{2d} with BF16 unit roundoff violates nu < 1. Whether the actual head kernel accumulates in FP32 is not established by the Python source; kernel dispatch is unobserved.

**D9 · Peer F2: Lipschitz premises; cross-KV coupling → Qualify in part; agree in part.**

- **RMSNorm.** With fixed ε > 0, x ↦ w ⊙ x/√(‖x‖²/d + ε) has a finite *global* Lipschitz bound of order ‖w‖∞/√ε. The peer's own r_min ≥ √ε shows this. The claim "not globally Lipschitz" is wrong for RMSNorm.
- **SwiGLU.** Unconstrained SwiGLU is not globally Lipschitz. It follows a normalization, so it is Lipschitz on the bounded image. The real problem is looseness (√ε = 10⁻³ gives a factor of order 10³), not nonexistence.
- **Jumps.** The routing jump (Example 2A) is genuine. It exists whether or not `norm_topk_prob` is set; only its magnitude depends on renormalization.
- **Example 2B (cross-position K/V inside a verification block).** This is decisive for Eq. 94 applied to any multi-row verifier, and it reinforces my N1/N4.
- **Outcome.** RMSNorm qualified; jump and coupling agreed.

**D10 · Peer F5.1: an ill-posed argmin in Eq. 115 → Qualify.**

- **Argument.** argmin denotes a *set*. Non-uniqueness (Example 5A) does not make it ill-posed; it calls for "Ω* ∈ argmin". Non-attainment over a continuous knob (Example 5B) is a real gap. Over a finite candidate set the argmin is nonempty, and native-only is feasible when its memory fits.
- **Outcome.** Partial agreement. F5.2–5.4 (quantifiers, hardware tuple, θ outside Ω, Wald overshoot) are agreed.

**D11 · Peer F1, pending-token convention → Correct the peer.**

- **Argument.** In `_uocr_generate` the chosen non-EOS token is forwarded *in the same iteration* (`modeling_unlimitedocr.py:1191-1195`). What carries over to the next decision is `h`, not a pending token. The cache-length and committed-count offset arises only at the three ends listed under N2.
- **Outcome.** The rest of F1 is agreed: the commit is common-path only, rollback is unproved, side stores mutate in place, and Commit aliases. The amended transactional Lemma II is a sound target.

**D12 · Other peer claims → Agreed.**

- **F6.** Eq. 52 is not a stopping rule when setup cost makes the cost curve non-convex. Local Eq. 50 versus global Eq. 53: agreed.
- **F7.** Budget truncation and the A = 0 base case: agreed. Eq. 31 must use s_i(R). I correct my first position's "sound" for Eq. 31; it holds only with conditioning on R. The coordinator makes the same point.
- **F8.** The draft index shift and the stop-gradient reading of Eq. 111: agreed.

## Decisions and rationale

The changes in D1, D2, D4, D5 and D7 follow from the direction of the inequalities and from identification, not from new data. I did not re-fit or recompute any numbers. Figures quoted are from the first position or from the exchanged texts. In D4–D6 and D8 I added only small constructed cases and branch-condition reasoning.

## Verification

| Check | Result |
| --- | --- |
| Read peer and coordinator frozen texts | Both read in full |
| Confirmed WP-0050 /002 authorship (report header) | Gemini 4 Neon, session `60f9463a-2a09-4ba6-8408-5d683b4e1924` |
| `git log` in owned worktree | Deliverable `c174491cba35ed2bdf64ff3c26d7e7095c428f4d` atop base `03df77c0…` |

Not run, by assignment: model, verifier, CPU or GPU fixtures, timing, regression refits, profiling.

## Review map

- [First position (full detail)](../../../reviews/WP-0052/native/first-position.md)
- Pinned source symbols:
  - `_uocr_generate`, `_uocr_dash_decode_allow`, `_uocr_page_count_guard`, `_uocr_no_repeat_ngram` (`modeling_unlimitedocr.py`)
  - `_patched_forward`, `_infer_prefill_attend`, `_decode_attend`, `_dash_decode_forward` (`modeling_deepseekv2.py`)
  - `MoEGate`, `moe_infer`, `_main_rope_coords` (`_sparse_base_impl.py`)
- Archive:
  - [WP-0050 native costs](../../../coordination/WP-0050/native-costs.json)
  - [WP-0017 A1 findings](../../../coordination/WP-0017/a1-initial-findings.md)
  - [WP-0023 decision](../../../coordination/WP-0023/decision.json)
  - [WP-0051 field audit](../../../coordination/WP-0051/field-audit.md)

## Risks, disagreements, and unfinished work

**Open disagreements with the peer:** D4 (a ≥ 1), D5 (replay forces S < 1), D6 (reachability under Q0), D8 (Eq. 96 notation), D9 (RMSNorm Lipschitz) and D10 (argmin). Each has a smallest case above. I propose that the coordinator reconcile them on those cases.

**Unresolved and unmeasured:** f; the realized copy time; the decomposition of c_b; which exactness route (bitwise or certified-augmented) is feasible; tie and fallback frequency on the population; and real routing overlap.

**Suggested smallest discriminators** (recommendations only, unreleased):

1. Compute acceptance offline from saved native token IDs for history-only drafts.
2. Attribute per-stage time on one stock page, including realized copy and upcast time, with output IDs unchanged.
3. Only then build a candidate verifier and run a K = 1 identity or certified-relation test.

## Handoff

- Next owner: eld-coordinator (/003 verification and disposition).
- Branch: `review/wp-0052-avbd-native`.
- Report path: `docs/agent-reports/eld-rd-reviewer/WP-0052/002_2026-12-05_review_eld-rd-reviewer.md`, uncommitted. The coordinator publishes it unchanged with author attribution.
- Deliverable: `c174491cba35ed2bdf64ff3c26d7e7095c428f4d`.
- Remote confirmation is pending and belongs to the publisher.
