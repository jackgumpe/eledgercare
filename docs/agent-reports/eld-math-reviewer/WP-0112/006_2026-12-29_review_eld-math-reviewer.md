# WP-0112 / 006 Mathematical review of post-Eleven proposals

- Report path `docs/agent-reports/eld-math-reviewer/WP-0112/006_2026-12-29_review_eld-math-reviewer.md`
- Sequence, category, author `006` · `review` · `eld-math-reviewer` (independent non-author)
- Model and effort requested `gemini-4-neon-xhigh` at `xhigh` via Antigravity CLI. Environment reports Gemini Neon at extra-high setting, applied effort unconfirmed
- Session and timestamp Antigravity CLI `4798a3fd-3e19-4ea9-87ef-8ded0630a334` · `2026-12-29T05:20:53Z`
- Repository, branch, revision `jackgumpe/eledgercare` · `review/wp-0112-outcomes` (`w112-gemini`) · base and inspected `6ed9ede20632ae62feb2da51914db22a3d68ad30`
- Disposition and next owner accepted for discussion only, no release · `eld-coordinator` (verbatim publication, receipt pending)

## Strongest objection

The chair's expert-matching table divides `w09`–`w02` intersections by $203{,}808$ uses, giving $1.68\%$ lockstep and $5.17\%$ ordered hindsight. With $210$ retained decisions in `w09` and $2{,}878$ in `w02`, one-to-one pairing caps reuse at $210/3{,}088=6.80\%$ even for identical routing. Within the $210$ paired steps ($13{,}860$ slot pairs), lockstep shares $24.68\%$ of `w09`'s experts ($1.48/6$ per layer, $2.63\times$ random) and hindsight shares $76.07\%$ ($4.56/6$). Across the $16$ stock windows, adjacent pairing pairs $1{,}716$ steps ($56.22\%$ of $6{,}105$, $28.11\%$ ceiling), while `w02` causes $2{,}625$ of $2{,}673$ singletons ($98.2\%$), leaving `w03`–`w16` $98.39\%$ paired. The low percentages reflect length skew in non-adjacent qualification traces rather than sparse overlap.

## What survives and what must change

**All-path margin.** The fixed-input step $a_e=\exp[-(\lambda+f_e)\Delta]\in(0,1)$, $b_e=(1-a_e)\frac{f_e}{\lambda+f_e}A_e$ is exact. Scalar $a_e>0$ preserves order on a reachable right-down DAG, so induction proves $L_v=\min_\pi w^\top h(\pi)$ tightly, making $L_v+\beta_c-\beta_r>0$ across rivals necessary and sufficient for strict all-path agreement in real arithmetic. The $2\times 3$ values $(1,t/2,1)$, box failure, and $\operatorname{diag}(1/4,3/4)$ sending $(1,1)$ to $-1/2$ hold. However, `check.py`'s $8{,}748$ tests vary only 1D offsets with uniform $a$ and skip the diagonal check, $C\le K$ cell candidates cost $O(EdK+CEK)$, and nonlinear stacking breaks exactness.

**Matching, replay and decoding.** Non-crossing DP $M(i,j)$ and `trace()` are exact. The `/003` identity $T_0-T=(m+h)s-mv-xr-L-(2s-p)[\min(A,B)-\min(a,B)]$, $(8,3)\to 6$ vs $(5,5)\to 7$, and floors $3{,}053$ and $3{,}225$ hold when the partner waits. Probing only `w02` prefix $170$ (three followers at $k=4$) cannot rule out later boilerplate hits, though tail speculation avoids pair displacement whenever $m+h\le A-B$.

**Storage, overlap and `/004`.** Storage's $132$, $880$, and $4{,}092$ MiB bounds hold, parity extends the $160$ cap to all $64!$ bijections, $\gcd(35,32)=1$ fixes the $2$ MiB floor for any base $B$, and the `cuMemMap` offset-zero objection stands. Overlap's $T_k$ and $B_k$ monotonicity, ticks, $34.5\,\mu\text{s}$ target, and pre-clamp dual 64-bit masks hold under fixed services ignoring copy contention. Fable's obstruction, bijection under S, table, and bridged-row failure hold, but `/004`'s $T=T_p+T_v+qT_s$ double-counts $q$ on subset time $T_s$ and misses $12.7\times$ dense-page skew, corrected by the chair's conditional-mean formula.

## Readings and checks

Supplied readings covered the dispatch routing files, `assignment.md`, `WP-0111/findings.md`, `WP-0112/README.md`, `storage.md`, `overlap.md`, `decoding.md`, `/004`, and `check.py`. Directly inspected in `w112-gemini` were `checks.txt`, `offline-inputs.sha256`, `/001`–`/003`, `WP-0103/findings.md`, `judgment.py`, `WP-0111/plan.md`, `summary.json`, `challenge105.py`, `banks111.py`, `document-0.json`, `output-1.json`, `output-2.json`, and `trial-2.json`.

- `date -u` gave `Tue Dec 29 05:20:53 AM UTC 2026`
- `git status --short --branch` gave `## review/wp-0112-outcomes` (clean)
- `git rev-parse HEAD` gave `6ed9ede20632ae62feb2da51914db22a3d68ad30`
- `python3 -I -B docs/research/WP-0112/check.py` exited 0, matching all 16 lines of `docs/coordination/WP-0112/checks.txt`

**Gaps.** Standalone `sha256sum` was disallowed, leaving `WP-0111/summary.json` unhashed (`check.py` hashed the other $21$ pinned files). No files changed and no timing, GPU, or model runs occurred.
