# WP-0135 / 002 Mathematical Review of Liquid Network Research Plan

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0135/002_2026-12-31_review_eld-math-reviewer.md`
- Reservation: `INDEX.md#wp-0135--liquid-network-research-council`
- Category: review
- Author: eld-math-reviewer
- Route: Gemini 4 Neon, Antigravity CLI, xhigh requested, actual model and effort not exposed
- Session: `5d3a42dc-34f9-493b-9cb3-201e47016c39` (chair records receipt)
- UTC: `2026-12-31T06:00:27Z`
- Branch: `jackgumpe/eledgercare`, `review/wp-0135-math`, `/home/eledgercare/dev/eledgercare-worktrees/w135-gemini` (clean)
- Inspected base: `c16f4cc3c7feee3598049290654fc9fea2f10145`
- Related reports: `WP-0135 /004`–`/006`, `WP-0134 /001`–`/003`
- Disposition: accepted (discussion and charter only, zero release blockers, no experiment released)
- Next owner: eld-coordinator (verbatim publication pending remote receipt)

## Summary and checks

Disposition is **accept** for the WP-0135 discussion and staged charter with zero release blockers and no corrections needed to close this packet. No code, data collection, or training is released. Supplied readings covered `START_HERE.md`, `AGENTS.md`, `CURRENT.md`, the `INDEX.md` row, reporting guide, template, assignment, and six WP-0135 research files. Independently, I read those six files, `brief.typ`, `brief.pdf` text, reports `/004`–`/006`, `INDEX.md`, `WP-0128` `state.md` and `spatial.md`, and `WP-0134` `findings.md` plus `/001`–`/003` in the worktree (`WP-0135 /003` is absent at this pin). Separate `date -u`, `git status --short --branch`, and `git rev-parse HEAD` confirmed `2026-12-31T06:00:27Z`, clean `review/wp-0135-math`, and `c16f4cc3c7feee3598049290654fc9fea2f10145`. No commands were denied, and no code checks, experiments, web access, or writes occurred.

## Independent reconstruction

All derivations and hand checks verify. Rewriting `-λh+q(A-h)=-a(h-m)` with `a=λ+q` and `m=qA/a` gives convex gate weights `z_G=aδ/(1+aδ)=σ(log(aδ))` and `z_E=1-exp(-aδ)`, keeping `[-1,1]` invariant for `λ>0` and `q>=0`. Held composition `E(E(h,s),t)=E(h,s+t)`, `K`-step held fused decay `m+(h0-m)(1+aδ)^(-K)`, zero denominator at `(λ,q,d)=(1,-2,1)`, CfC non-identity at `d=0`, and finite-`K` discrete gate equivalence all hold.

Pure-leak fused steps yield `1/2`, `4/9`, and `256/625=0.4096` against exact `exp(-1)≈0.3679`, crossing `0.45` without feedback. The `README.md` two-step example gives `h1=1/12`, refreshed `q=σ(ln 3)=3/4`, and endpoints `5/36≈0.1389` versus `1/6≈0.1667`, crossing `0.15`. The `dynamics.md` common-entry proof holds for `G` and `E`, bounding `|e_K|<=JMΔ^2(1-1/K)` and giving `1.275/256≈0.00498<0.005` at `Δ=1/8`.

In `geometry.md`, swapping travel `(1/2,3/2)` to `(3/2,1/2)` raises `(1-exp(-d1))exp(-d2/2)/2`, warp `φ(t)=t+sin(2πt)/(4π)` has slope in `[1/2,3/2]` and mirror symmetry `1-φ(1-t)=φ(t)`, and the telescoping split and two-pixel collision error floor `1/2` hold. In `protocol.md`, 32 four-line pages across two families, two gaps, and two grids give 64 base pages, 256 page views, 1,024 line views, 128 lines per family/gap, 128 positives per family/grid, and exact 80% floor `103/128` (`5*102<512<=5*103`). The 65-query bound, 64,000-presentation cap, worked decision counts (`g=6,0,-3` and `J=6,9`), WP-0134 figures (`761`, `372`, `389`, `13` four-digit extras, `384`, `276` to `91`), `brief.typ`/`brief.pdf` parity, and `/004`–`/006` dissent all match.

## Future-freeze obligations and limitations

These non-blocking items apply before any future execution freeze. First, `g(R,I)>=4` follows from `g(R,U)>=0` and `J(R)>=4`, and per-cell no-loss implies aggregate uniform checks. Since `C(L,I)<=256`, clearing `J(R)>=4` needs `C(R,I)+g(R,U)<=252`, so rival scores `>=253` or positive `g(R,U)` create a ceiling despite development headroom on `V`. Second, replacing travel jointly in `w` and `d` mixes an input shift in `w` with a step-size effect, so add the transition-only contrast `(V_I,w_I,d_I)` against `(V_I,w_I,d_U)`. Third, pin training grid mix for `V` and `{F,L,D}`, how 65 queries read 128 strips, fixed `(λ,Q)`, and visual-gate handling of ambiguous negatives, noting arm `D`'s `σ(r+log(d/d0))` equals a leak-free fused gate with unbounded rate `exp(r)/d0` and target `A`. Finally, external LTC and CfC quotes were not fetched online and await the paper-fidelity audit, and one seed across two correlated families remains a descriptive screen only.
