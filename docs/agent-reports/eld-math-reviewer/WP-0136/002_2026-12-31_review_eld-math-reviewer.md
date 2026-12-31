# WP-0136 / 002 Independent mathematics review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0136/002_2026-12-31_review_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0136 / 002
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini Neon, xhigh requested (backend identity and effort not exposed)
- Environment / session: Antigravity CLI, `6fbb6a3f-c7f2-4ba3-bf28-346caaf2b6b6`
- Timestamp: 2026-12-31T06:57:01Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0136-math`
- Inspected base: `d14c740e51b8d5279d16412d0e09db457ee91169` (clean)
- Related reports: WP-0136 / 003, 004, 005, 006
- Status: accepted (research audit only, no experiment release)
- Next owner: eld-coordinator

## Disposition and inspection boundary

Disposition is **accepted** for WP-0136 research only, with zero blockers and no experiment release. Supplied dispatch readings were `START_HERE.md`, `AGENTS.md`, `CURRENT.md`, `INDEX.md`, reporting docs, `assignment.md`, and the six `docs/research/WP-0136` files. Self-performed checks were `date -u`, `git status --short --branch`, and `git rev-parse HEAD`, direct reads of `WP-0135/protocol.md`, `WP-0135/geometry.md`, all 25 pages of `LTCv4.pdf`, `README.md`, `ltc_model.py`, `smnist.py`, `gesture.py`, `main.m`, `ltc_def.m`, `Htanh.m`, `arclength.m`, `rnn.txt`, and `rnn_cell_impl.txt` in `WP-0136/sources`, plus hand derivations. No web access or code execution occurred.

## Reconstructed mathematics and checks

**Dynamics, timing, and reversals.** Rederived the scalar ODE, `qA/(λ+q)`, `1/(λ+q)`, fused step, `ltc_model.py` update, and positive scaling invariance. Confirmed `cm_t` plays `c=C/δ` in semi-implicit mode versus capacitance `C` at step `0.1` in RK and explicit branches, while S5 states frequency and Table S1 states period. Verified `R=QA` and the two-synapse counterexample, where equal slope fixes decay so no constant leak shift reconciles opposing drives. Verified `1/5`, `(1/5)^6`, and `(3/5)^6`, noting `k=0` lies outside initial `sigma` bounds yet is unclipped.

**Multichannel derivative and zero fixed point.** Rederived `∂h_i^+/∂h_l = [c_i 1(i=l) + (∂q_li/∂h_l)(E_li−h_i^+)]/Z_i` from per-source gating in `ltc_model.py`. Verified `F(0,1/4)=0`, `q'(0)=2`, `∂_h F=1/4`, `∂_q F=1/2`, and six-step sensitivities `1/4096`, `5461/4096`, and `15625/4096`. Continuous-time linearization at zero is `+1`, confirming local expansion inside an invariant box.

**Proof gaps versus theorem falsification.** Directly confirmed on `LTCv4.pdf` that S3 flips the drive sign, S5 drops `τ_i` (`2/3` vs `1/3`), S13 flips its inequality, explicit Euler hits `-2` at step `3`, S23 fails at `h(0)=-1`, S31–S32 differs by `W_l`, S104–S118 adds lower bounds on a difference, S106 assumes factorization, S98–S99 lacks PCA closure, and the Theorem 4–5 base tends to `σ_w/S^(1/4)`. Omitted `x_i(0)` bounds **falsify Theorem 2 as stated** (`h(0)=2` exits `[0,1]`), fixed by including `x_i(0)` as in the convex-hull proof. Other §4–5 errors are **proof gaps**, not theorem refutations, though Eq. 9 is ill-posed because S119–S120 drops expectations and divides by undefined `min(δt,L)`. Extra PDF gaps found here are inverted `τ` in S33, commuting state-dependent `τ_sys` through `γ` with dropped `W_l` in S43–S50, reversed Proposition 1 in S86, and Hadamard-norm splitting in S105.

**Counterexamples, source checks, and counts.** Verified the pooled PCA example (`diag(a^2/2,a^2/2,c^2/3)`, `1/128>1/256`, `|A_j|≤(n+4)a≤3/4<1`, doubled continuous length on continuum and 8-point grid), `Htanh.m` on `(2,0)`, `ltc_def.m` line 34, folded-normal `τ` inversion, semicircle chords (`2` vs `2√2`), the 100-entry mean over 99 intervals, `smnist.py` split (`54,000/6,000/10,000`) and print bug, `8,162` parameters (`4,192+3,584+56+330`), TF 1.14 zero-state defaults, `export_weights` omitting affine terms, epoch `1–199` eligibility, `gesture.py` 16-frame overlap and pre-split scaling, and Table 3 counts (4 of 7, `+4.98` pp Gesture, `-0.84` pp SMNIST). Also found `main.m` lines 46–49 draw weights with std `2` (variance `4`), not `N(0,σ_w^2/k)`.

## Blockers, optional corrections, and handoff

No release blockers affect WP-0136. Three optional refinements could tighten the record. Clarify in `README.md` §3 that `O(MN)` sensory work runs once per observation (not once per sequence) and `Z_i` sums sensory and recurrent gates. Optionally add the extra S3, S4, and `main.m` weight-variance discrepancies above, plus that the PCA example assumes balanced two-sign pooling rather than single-line PCA. Specify float64 for the planned CPU derivative test since `q'''(0)=-256` degrades float32 centered differences. Requiring the one-neuron check and label-free irregular-travel screen before any OCR fit is sound. Hand off verbatim to `eld-coordinator` for publication on `review/wp-0136-math`, remote receipt pending.
