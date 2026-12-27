# WP-0097 / 005 · Mathematical review

- Path · `docs/agent-reports/eld-math-reviewer/WP-0097/005_2026-12-27_review_eld-math-reviewer.md` · `review` · `eld-math-reviewer`
- Reservation · WP-0097/005 (`INDEX.md`) · UTC `2026-12-27T06:59:57Z`
- Route · Requested `gemini-4-neon-xhigh` (`xhigh`) via Antigravity CLI, exposed Gemini Neon (XHigh), backend effort unverified, session `1dfe9644-a8f0-4b10-962a-50230c4255b7` (chair ID pending)
- Checkout · `jackgumpe/eledgercare` · `review/wp-0097-math` (`w097-gemini`) · base `1c397b5a5c4b539e00f45feec5fe387a015228ee` · clean, no writes
- Disposition · `accepted` (offline discussion only) · next `eld-coordinator` (verbatim publication and remote receipt pending)

## Scope and checks

Dispatch supplied routing docs, `README.md`, `check.py`, `discussion.md`, `proposals/*`, and WP-0088/WP-0092 excerpts. I independently read `controls.md`, `verifier/README.md`, `verifier/check.py`, and reports 001–003 (004 absent). On `1c397b5a5c4b539e00f45feec5fe387a015228ee` I ran `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0097/check.py`, `python3 -I -B docs/research/WP-0097/verifier/check.py`, and `python3 -I -B docs/research/WP-0097/proposals/probe.py`. All exited zero, reproducing `results.txt`, `59049` cases `[45927,10206,2916]`, and the `w09` witness. No model, GPU, or timing ran.

## Reconstruction

Under exact causal `F_i(z)=g(p z_{<i})`, induction fixes at least one token per Jacobi sweep, making serial `y` the unique fixed point in at most `b` sweeps (tight on copy chains, `b+1` under equality-only stopping). Non-causal coupling, stale guards, budget limits, or numerical drift break this proof. At `b=2`, shift-on-commit draft-and-verify strictly dominates unshifted Jacobi since misses skip recomputing row zero.

In `check.py`, `3^7*3^3=59049` cases split analytically as `7/9, 14/81, 4/81`, giving `45927, 10206, 2916`. In `probe.py`, `R=S+B`, `B=X+H`, `D=R+H` partition 6,105 decode decisions (`all` `R=4477, B=2445, H=1628, H/B=0.666`, `ex_w02` `0.578`, `w09` `0.507`, `Z=0`, `repeat` `M=H=0`). Uniform break-even `A(v-c)+L<Hc` gives `v/c<1+H/A-L/(Ac)`, matching `1.4c` and ceilings `1.666`, `1.578`, `1.507`. In `verifier/`, 209 starts and remote ceiling `32*floor(j/32)-97<=j-97<j` preserve causality, and forcing a marker at `w09` `t=69` drifts state from `(1,343)` to `(2,274)` at equal length. `controls.md` matches `4.325` versus `4.300` ms.

## Disproved inferences and disposition

Two inferences fail. First, the `probe.py` gate `R<min(D,R_repeat)` is vacuous because `R=D-H` and zero adjacent duplicate tokens make `R_repeat=D`, letting 1 hit in 6,105 attempts pass. Second, unweighted `v/c<1+H/B` fails when step costs vary or singletons add overhead (such as losing router replay), and `controls.md` cannot derive `I-H=(C-H)-(C-I)` from separate pair medians.

These gaps are optional limitations here, not discussion blockers, and no runtime release follows. Keep helper controls first, then the `w09` parity-and-rollback witness, then drafters. Minimal fixes before any live gate are a 1-ID bigram control with a hit-rate threshold, unified `A`/`B` naming, and matched-block timing.
