# WP-0106 / 006 · Independent math review of competing Triton kernel designs

| Field | Value |
| --- | --- |
| Report | `docs/agent-reports/eld-math-reviewer/WP-0106/006_2026-12-28_review_eld-math-reviewer.md`, reservation INDEX.md WP-0106 /006 |
| Role | `review`, author `eld-math-reviewer`, independent review |
| Route | Requested `gemini-4-neon-xhigh` at `xhigh` via Antigravity CLI, model Gemini Neon, effort requested only (not exposed), session `d698b0bf-c488-48fe-990f-6bbe31ada4d0` (chair receipt confirms return) |
| UTC | `2026-12-28T09:19:36Z` (`date -u`) |
| Checkout | `jackgumpe/eledgercare`, `review/wp-0106-outcomes`, `w106-gemini`, clean `f921551d5ee5f71c00b9856482312e300f4aa25a` (parent `42fab53b5948114a5dab4c5e1129ee532471e655`) |
| Related | WP-0106 /001, /002, /003, /004, /008 |
| Disposition | `accepted`, next owner `eld-coordinator`, publication receipt pending |

## Summary

**Accepted with no release blockers.** [README.md](../../../research/WP-0106/README.md) and [check.py](../../../research/WP-0106/check.py) accurately reconstruct WP-0105 evidence and use corrected bounds rather than adopting /004 or /008 wholesale. No material correction is needed for accepted offline claims. GPU runs and serial integration stay on hold.

## Reconstructed claims

- **290 versus 331 down failures.** Across 2,070 real rounds (3,469 rows), 1,661 failed at gate or up, 409 matched all four early stages, and 290 failed at down (16 at final output, 274 hidden). Under /003's product-clean screen, 471 matched at product and 331 failed at down (145 singletons, 623 words). The 41 extra rounds erased early mismatches at product, confirmed in `trial-6.json` on `w02-1001` (`[1,0,1,0,2,0,0]`). Fresh down word rates ($1.15\text{–}1.72\times10^{-4}$) match gate ($8.96\times10^{-5}$) and up ($9.59\times10^{-5}$), so 31,535 w02 down mismatches reflect upstream fan-out plus fresh faults.
- **Signatures and subsets.** Hand checks verified all 11 signatures over 12 probes at $K=896$ and $1280$, minimum distance 2, and 18 five-probe separating sets starting at `[1,5,6,8,9]`. No four-probe set works because `{Rev, Tree, S128, Exact}` forces two probes from `{6,9,11}`, leaving `S32` and `Far32` tied.
- **Fallback and costs.** `README.md` correctly uses Fréchet bounds $\max q_i \le p \le \min(1,\sum q_i)$, the `0.9951787` long-witness ratio to $\gamma_{1279}A$, and exact w02 gate bounds (`1,041..1,552` of `19,338`). Pooled whole-round retry ceilings for the unchanged grid (`90/671` = 13.41% singletons, `29/1399` = 2.07% pairs) are exact, dropping to 1.89% (`25/1326`) on w02 pairs.
- **Reuse.** Layer 1 within-pair overlap is `540/16,788` (3.22%, 973 of 1,399 disjoint) versus 5.38% over 11 layers (`9,939/184,668`). Permuted temporal retention hits `240/4,026` (5.96%) on singletons and `2,257/16,788` (13.44%) on pairs, missing 86.56% of paired visits.

## Challenges and caveats

1. **Panel blindness above column 255 (minimal future-probe addition).** All 12 probes stay in `0..255`, so `S256`, `C256`, and half-split-K at `K/2` collide identically with `Tree` or `L`. Require shifts crossing `256` and `K/2` (`448`, `640`) in the next release.
2. **Retention scaling (caveat to /001).** Flat `a = 15 µs` per call yields `+780 µs` on dense pairs, yet linear per-row scaling (`2a = 30 µs`) flips that to a `19,110 µs` loss.
3. **Archived /004 and /008 caveats (excluded by README.md).** /004's depth-11 independence rate is 13.96%, below 14%. /008's marker dyadic claim fails on `down` (`SiLU(g)` is non-integer at small `g` and $A$ reaches 524,288, exact only via one nonzero column), omits exponent bounds (`-149 <= q <= 103`), and treats all 18 projections as `(896,1280)` though 6 `down` projections are `(1280,896)` ($\gamma_{895}\approx5.33\times10^{-5}$).

## Next comparison

- **Preferred first experiment.** Run the width-1 base-128 address control, dense signed control, `2×2` down-product cross $D_i(P_j)$, and 12-probe panel with shifts past `256` and `K/2` at both shapes before writing custom reductions.
- **Strongest rival.** Direct-copy hybrid transport (eight 8-tensor groups, 24 fixed launches, no retention first) against packed-copy and gather, keeping native arithmetic without the 420 MiB bank.

## Checks and gaps

Supplied readings covered the routing/reporting files, `assignment.md`, `slot.py`, `resident.py`, `findings.md`, `README.md`, `check.py`, `transport.md`, `reduction.md`, `isolation.md`, /004 and /008. Independently I inspected /001–/003, `crosscheck.py`, `recount.py`, `challenge105.py`, `fixtures.py`, `protocol105.py`, `plan.md`, `crosscheck.txt`, and `trial-6.json` head records, and ran `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `crosscheck.py` (matched all 14 lines of `crosscheck.txt`), `check.py`, and `recount.py` (all exited zero). No writes, denials, delegation, or hardware runs occurred. Native order, compiler lowering, and live latency remain unmeasured.
