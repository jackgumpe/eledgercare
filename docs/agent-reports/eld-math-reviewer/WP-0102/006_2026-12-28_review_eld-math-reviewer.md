# WP-0102 / 006 · Independent reconstruction of models and decisions

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0102/006_2026-12-28_review_eld-math-reviewer.md`
- Reservation: `INDEX.md`, WP-0102 /006
- Category: review
- Author: `eld-math-reviewer`
- Route: Requested `gemini-4-neon-xhigh` at `xhigh`. Workspace exposes Gemini Neon (XHigh), backend identity and effort unattested.
- Environment: Antigravity CLI, Linux, chair-recorded session (`4da46dcc-5c3f-4991-8fd0-7cd300d779dc`)
- Timestamp: `2026-12-28T05:19:33Z`
- Repo / branch: `jackgumpe/eledgercare`, `review/wp-0102-models` (`w102-gemini`)
- Inspected base: `2750bca20bc5854e74b9ded1ee2c46ba5e18f842`
- Related: WP-0102 /001–/004, WP-0101 /003
- Status: accepted
- Next owner: `eld-coordinator` (verbatim publication pending, receipt pending)

## Disposition and choice

**Accepted** for the WP-0102 offline comparison. No blockers exist, and no implementation or GPU run is approved. I authored none of this work. **First choice** is direct host-position removal after immutability inspection and the mutation test, keeping width-two row sharing as fallback.

## Sources and executed checks

Dispatch supplied routing, assignment, `README.md`, `scale.md`, `lookup.json`, `check.py`, `lookup.py`, `order.md`, `commit.md`, `overlap.md`, and `/004`. I read `WP-0101` (`verification.md`, `summary.json`, `findings.md`, `proposal.py`, `recount.py`, `probe.py`, `/003`), `WP-0100/transaction.py`, `WP-0088/findings.md`, `WP-0098/findings.md`, and pinned config, MoE, and generator sources. Zero denials, no edits, no model or GPU calls, and raw trials checked via scripts.

All six standalone commands exited 0 on clean HEAD `2750bca20bc5854e74b9ded1ee2c46ba5e18f842`. `recount.py` matched `summary.json` (20 completed, `pass`). `check.py` passed 25 mutation, 144 toy plus one six-of-64 routing, 75 queue, and both break-even checks. Fresh `lookup.py` matched all 173 short and 1,897 dense proposals at 1.255 and 74.057 ms median wall (1.390 and 75.366 ms thread), tracking `lookup.json` (1.250 and 72.955 ms).

## Reconstruction

- **Gap algebra and lookup.** Mean signed gaps $G$ are 844.804 ms (`w09`, 4 pairs) and 13,111.974 ms (`w02`, 2 pairs). Fixed-saving $G'=G-(n_P-n_A)s$ matches all five tie points, including 0.463 and 0.396 ms per read ($25B$), 1.052 and 0.899 ms per joined count ($11B$), 22.833 and 13.366 ms per combined choice ($H$), and +981 ms dense shift per ms saved per round on both arms. Lookup sums are 0.15% (`w09`) and 0.56% (`w02`) of $G$, backing parking standalone overlap (noting Python 3.12.3 versus live 3.12.10 and unmeasured contention).
- **Schedules and hand checks.** Upstream `/001`–`/003` favor host reuse without wait data, while Fable `/004` favors wait W and serial injection. The chair adopts direct removal and preserves that dissent. By hand, Fable's overlap bound breaks in a 24-segment launch-then-execute pipeline ($h_i=0.5$, $g_i=0.6$, $r=0.01$ ms). Every segment is device-bound ($\Omega=0$, max 0.25 ms in Fable), yet pipelining cuts makespan from 26.65 to 14.90 ms (11.75 ms saved). With fixed shared work, schedule C needs pair rows at $2307/2652=0.870$ of serial rows (13.0% less) just to tie, and Fable's 644/729 length-3/6/8 sum (1.883c tie) is retrospective because gating shifts later starts. The chair's queue example (20 µs serial penalty versus 510 µs predictive saving for 10 versus 500 µs host prep) refutes transferring small serial penalties to `dual`.

## Limitation and optional refinements

No edits block WP-0102 closure. One limitation affects the A–P–C and C–P–A screen. WP-0101 predictive spread was 0.439 s (`w09`) and 2.176 s (`w02`, triple W's 0.663 s saving), while P sits mid-triple under 58 MiB per-slot peak growth. Requiring $T_C<T_P$ in both orders on both windows risks noisy `w09` false negatives yet lacks a gap-share floor against tiny gains.

Before any separate live release, add a gap-share floor on $T_P-T_C$, decouple `w09` from `w02` screening, and write "mean signed millisecond gap" in `scale.md` (replacing "mean absolute gap"). This report is my only change.
