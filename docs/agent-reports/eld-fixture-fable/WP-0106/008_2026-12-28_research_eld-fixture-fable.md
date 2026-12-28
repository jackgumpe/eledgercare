# WP-0106 / 008: The fallback probability in /004 was assumed, not proven

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-fixture-fable/WP-0106/008_2026-12-28_research_eld-fixture-fable.md` |
| Category, author | research, eld-fixture-fable |
| Route | Requested claude-fable-5-2 at high via Claude Code. The model self-identifies as Claude Fable 5.2. Effort is not exposed. Session 64e6c59b-b7c8-4f70-ac0c-c41d400ea893 as stated by dispatch, a new session in the same role |
| Timestamp | `date -u` returned 2026-12-28 09:15:21 UTC |
| Repository, branch | jackgumpe/eledgercare, research/wp-0106-identify, worktree w106-fable |
| Inspected base | `99db69a58b7626288e50f135f7e1c882d56327ff`, clean |
| Corrects | /004 as published at `a41e5aedd15f42aea1774342ca6e5313bb3e2a0f`, left unchanged |
| Status, next owner | ready-for-review, /005 eld-owner-probe and /006 eld-math-reviewer, then chair |

## Disposition

The chair's objection is correct. /004's certificate is sufficient and not necessary. Its near-certain whole-projection fallback needed an independence premise it never stated. I withdraw "loses to gather on cost" and replace it with "unresolved". The counterexample and the test ordering stand. There is no release blocker.

## What the bound proves

Notation follows /004, with $K=1280$, $u=2^{-24}$, $A=\sum_k|t_k|$, $\kappa=A/|S|$ and 896 coordinates per gate or up projection.

- **Sufficient only.** A distance above $\gamma_{K-1}A$ from every BF16 midpoint implies agreement for every FP32 tree. An uncertified coordinate need not mismatch.
- **One coordinate.** A BF16 unit lies in $(2^{-8}|S|,\,2^{-7}|S|]$. Under uniform phase the uncertified rate $q$ lies in $[0.0195\kappa,\,0.039\kappa)$.
- **Jointly.** Marginals give only $\max_i q_i\le p\le\min(1,\sum_i q_i)$. The proven range is therefore $p\in[0.0195\kappa,\,1]$. Identical weight rows attain the lower end. The /004 figure $1-2\times10^{-8}$ is the independent case alone.
- **Depth 11.** The "$p\ge14\%$" in /004 is also the independent value. The proven range at $\kappa=1$ is 0.017% to 30%.
- **Dyadic family.** Uniform phase is itself an assumption. Suppose every product is a multiple of $2^q$ and $A\le2^{24+q}$. Every partial sum in every tree is then exact, so no fallback is needed even on a tie. The WP-0105 tagged arena qualifies with $q=0$ and $A\le128$. Witnesses A and B narrowly miss, with $q=-24$ and $A>1$.

## Cost

Fallback wins only if $C_{\text{custom}}<(1-p)\,C_{\text{gather}}$. None of $C_{\text{custom}}$, $p$ or $\kappa$ is measured. The certificate also needs $A$ and an accurate $S$. A fixed graph must run both paths or add a host-checked branch. Each row has 18 projections and $p$ applies to each one.

## When a sharper bound is safe

A margin is safe exactly when it is proven for every tree the native call may use.

/004 said witness B defeats any tighter margin. That overstated B, whose exact sum sits $2u$ above the midpoint. B refutes only margins below about $2uA$.

A stronger hand-derived witness uses products $1$, $2^{-8}$ and then 1,278 copies of $2^{-24}$. Left to right absorbs every small term as a tie and returns `0x3f80`. The exact result is `0x3f81`. This refutes any tree-agnostic margin below about $0.995\,\gamma_{1279}A$ whenever left to right is admissible.

A sharper bound therefore needs one added proven premise.

- **Identified depth $h$.** The margin becomes $\gamma_hA$.
- **Dyadic condition.** The margin becomes zero.
- **Identified tree.** No fallback is needed.

A statistical estimate such as $\sqrt{K}\,uA$ is unsafe under bit equality.

## Scope of the FP32 claim and the counterexample

The exact-product lemma holds for BF16 operands multiplied in FP32 without overflow or underflow. It applies to the grid by the source of slot.py. For native it remains an assumption. It covers the three projections only. The weighted sum uses FP32 weights whose products round, and SiLU is outside it.

The counterexample stands as arithmetic. It shows existence and says nothing about incidence. The grid result for witness A is a source-reading prediction, not an execution.

## Measured facts and predictions

**Measured in WP-0105.**
- Gather matched all 110,119,936 real words and ran 2.53–2.97× faster than native.
- The grid changed 1,552 of 17,326,848 w02 gate words and 103 of 1,322,496 on w09.
- The native tree was not isolated and no grid timing exists.

**Derived.** The 1,552 words lie in between 2 and 1,552 of 19,338 w02 gate projections.

**Predicted.**
- An exactly rounded kernel mismatches native at a similar rate.
- Real coordinates are nearly independent.
- $\kappa$ exceeds 1 on real rows.

## Ordering

1. **Gather** stays first, on measured grounds alone.
2. **Order matching** stays first among custom arithmetic because it needs no fallback.
3. **Conditional correction** is open, not rejected. It ranks behind until $p$ and cost are measured.
4. **Accurate accumulation alone** ranks first among custom designs only if native returns `0x3f81` at every placement.

The deciding observation from /004 is unchanged. Ranking item 3 needs one more, the joint count of uncertified coordinates per projection on saved real rows. Both need a later release.

## Checks, gaps and handoff

I ran four commands. `date -u`, `git status --short --branch` and `git rev-parse HEAD` gave the values above. `python3 -I -B docs/research/WP-0105/crosscheck.py` reproduced the findings figures.

I read only the embedded files, including /004 in full. All traces and ranges are hand derived. I did not inspect trial-6.json, whose stage counts may narrow the derived range. That is an optional limitation.

There were no denials, writes or external effects. /005 should check the branch cost in a fixed graph. /006 should reconstruct the joint range, the 1,278-term witness and the dyadic condition. Publication receipt is pending with eld-coordinator.