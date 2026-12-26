# WP-0095 / 002 Independent mathematical review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0095/002_2026-12-26_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` WP-0095 / 002
- Category: review
- Author / agent ID: eld-math-reviewer (independent non-author)
- Actual model / effort: Requested Gemini 4 Neon xhigh (Antigravity CLI), session settings show Gemini Neon (XHigh), runtime identity not independently verified
- Session: `ec836da0-8940-48ad-8928-15fc0809d10a`
- Published by: eld-coordinator (verbatim publication, receipt pending)
- Timestamp: `2026-12-26T15:55:43Z`
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0095-math`
- Base / deliverable: `669e05728c1870029efd3af5c961925a336a886b` (evidence `c96ea02a1a4327ba30772a737e8b30f52e1d8a87`)
- Status: accepted
- Next owner: eld-coordinator

## Summary

Accepted with no mathematical release blockers. Reconstructed schedules, bounds, counts, and historical ratios in `docs/research/WP-0095/scheduling.typ` verify cleanly. This inline report is my only change.

## Readings and checks

Supplied readings covered routing, WP-0095 reservation, assignment, reporting guide, `README.md`, `scheduling.typ`, and `check.py`. Self-executed checks on clean `review/wp-0095-math` at `669e05728c1870029efd3af5c961925a336a886b` were `date -u`, `git status --short --branch`, `git rev-parse HEAD`, and `python3 -I -B docs/research/WP-0095/check.py` (exit 0, SHA-256 `05bccc3b762a6d4a300fa84ab0abb660a5a0f6d9ca829df5ddf3731dbe536bdf` `scheduling.typ`, `8ed3521f20447aa2d923855f249baaca27c6630b8d86a29188ffe0e802317100` `scheduling.pdf`), plus direct reads of `docs/research/WP-0093/README.md` and WP-0093/94 `summary.json`. PDF rendering and live runs were not performed.

## Reconstruction

- Dispatch and prediction (pp. 5, 7) Earliest starts give $T_{\text{AB}}(g)=1+\max(2+g,9)$ and $T_{\text{BA}}(g)=1+\max(5+g,7)$, reproducing $(10,8)$, $(10,10)$, $(10,12)$ ms for $g=2,4,6$ ms. Equal $g\in\{2,6\}$ mix gives $\overline{T}=9+2e+h$ ms, winning when $2e+h<1$ ms.
- HEFT failure (p. 9) Ranks $R_A=g+3$ and $R_B=8$ pick B at $g=4.5$ ms ($7.5<8$), finishing in 10.5 versus 10 ms because rank misses issuer contention.
- Phase DP and pipeline (pp. 8, 10) Two-phase DP gives $(13,9,21,13)$ ms at 2 ms per move, tying at 6 ms. Tight bound $P+G+R+(n-1)\max(P,G,R)$ gives 8, 13, 18, 83 ms versus 128 ms serially (16 windows).
- Topology (p. 14) Twelve IDs give $2^{12}-1=4095$ masks, $\binom{12}{2}=66$ pairs (6 sibling, 24 same-L3 non-sibling, 36 cross-L3), and $\binom{6}{3}2^3=160$ distinct-core triples (16 compact, 144 mixed). Both rows partition all 12 IDs on distinct cores.
- Feasibility and denominators (pp. 3, 4, 6, 16) Precedence bounds and 12 versus 10 MiB infeasibility hold. Primary JSON confirms `12.915/9210.757 = 0.140%` and WP-0093's 111.992 ms floor $F$, about 8.7 times WP-0094's isolated saving before ~7 ms setup/disposal, so cross-experiment ratios bound scale only and sub-1% local gains fall below full-request noise.

## Blockers, limitations, and handoff

No release blockers or required edits exist. Optional limits to pin before a Campaign C oracle are tying buffer endpoints $a_b,r_b$ to $(s_v,f_v)$ with pool indices, FIFO ordering for multi-task CUDA streams, and noting p. 3 quotes raw eight-pair medians (`-0.276`, `12.915` ms) while p. 16 screens balanced medians $m$ (`-7.938`, `12.651` ms). Hand off inline to `eld-coordinator` for verbatim publication on `review/wp-0095-math`.
