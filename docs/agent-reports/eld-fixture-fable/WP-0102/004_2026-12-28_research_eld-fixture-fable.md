# WP-0102 / 004: Equal read counts and request times do not rank the host-position change

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0102/004_2026-12-28_research_eld-fixture-fable.md`
- Reservation: INDEX.md WP-0102 /004 · Category: research · Author: eld-fixture-fable
- Route: Claude Code, model `claude-fable-5-2` as reported to me. Requested effort high, actual effort not exposed. Session `1b5bbc86-b819-4aa6-ad10-7ce2b607b56e` per dispatch.
- Timestamp: 2026-12-28T05:14:03Z · Branch: `jackgumpe/eledgercare` research/wp-0102-attribution
- Base and inspected revision: `679caf55e1c722152939e028c9bdfd5409f8c8e0`, clean. This report is the only change.
- Status: ready-for-review, no acceptance vote · Next owner: eld-math-reviewer

## Result

**The premise holds.** The read count, both request times and the host time spent inside the reads can all be identical while the removable time differs twentyfold.

## Model

Split an attempt into 24 row-layer segments, each ending in a blocking read. In segment $i$ the host enqueues for $h_i$ and the device works for $g_i$. Each of the 25 reads has a fixed round trip $r$. Removing the reads saves

$$
s = 25r+\Omega,\qquad 0\le\Omega\le\min\Big(\sum_i (h_i-g_i)^+,\ \sum_i (g_i-h_i)^+\Big).
$$

$\Omega$ is regained overlap. It is zero when every segment is device-bound, or when each segment already contains another value the host must learn. Waiting for device work is displaced to the next forced value, such as the guarded vocabulary choice. It is not removed.

## Two schedules (hypothetical, fitted to the dense means)

Both use a serial row-layer of 3.000 ms, 5.745 ms of shared work per decision and $h=0.9$ ms. That gives $c=41.745$ ms and 120.143 s serial. The measured gap fixes $q=36(2307/1326)+9.888=72.522$ ms per attempt, so 133.255 s predictive.

| | Pair row-layer | $r$ | Host time in reads per attempt | Saving per attempt | Dense request after removal |
| --- | ---: | ---: | ---: | ---: | ---: |
| W, displaced wait | 3.001 ms | 0.020 ms | 50.92 ms | 0.50 ms | 132.59 s, still +10.4% |
| C, critical cost | 2.610 ms | 0.3955 ms | 50.92 ms | 9.888 ms | 120.14 s, a tie |

Host time in reads is $q-24h$ in both schedules. A host profiler would blame the reads for 70% of each attempt either way. W makes the change nearly worthless. C makes it the whole gap, and needs pair rows 13% cheaper than serial rows.

## Weakest distinguishing measurement

Inject reads instead of removing them. Add one redundant `pos.item()` after each layer's attention in the serial arm of a dense window, 34,536 reads per request against 33,150 in the predictive arm. Outputs cannot change, and no immutability premise or corruption test is needed.

- W predicts +0.69 s (0.6%).
- C predicts +13.66 s (11.4%).
- The two dense serial runs differed by 0.348 s.

This measures $r$ plus the overlap lost in serial segments. It assumes that the per-read cost transfers to the pair, whose host work is heavier. It needs its own live binding.

## Recommendation and falsifier

I expect W. Rank the host-position change below work on the second row until the control says otherwise. This is a prior about scalar reads and was not observed here.

- **Below 0.04 ms per injected read** (under 1.4 s per dense request), defer the host-position change.
- **At or above 0.2 ms** (6.9 s, half the gap), I am wrong. Run the default first, after its corruption test.
- **Between**, run it second.

**Challenge to the default.** The reconstruction gives $q_{\mathrm{eff}}\ge 1.977c$ on dense. At that cost even a perfect predictor gains about 1%. In schedule C, which sets $r$ to exactly absorb the gap, the default only ties serial.

**Strongest alternative.** Cut device work on the second row with true width-two attention and expert paths. Gating guesses cannot substitute. Match lengths 3, 6 and 8 hit 644 of 729, which only raises the tie threshold to $1.883c$.

## Checks

| Operation | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Run by me. Clean tree at the base above. |
| `python3 -I -B docs/research/WP-0101/recount.py` | Run by me. Status pass, 20 completed. Counts and nanosecond totals match the supplied summary by reading. No byte diff was permitted. |
| Arithmetic above | Done by hand from those figures. No code written. |

The findings, verification note, transaction, probe and summary were supplied readings. The 25 reads per attempt were confirmed by reading the supplied `dual`.

## Gaps and handoff

- **Blockers.** None for the memo.
- **Not inspected.** WP-0088, WP-0098 and the attention source. Whether each row-layer already forces a host value is unverified. If it does, $\Omega=0$ and only $r$ matters.
- **Limits.** Schedule parameters are illustrative. Only the totals are measured.
- **Next.** eld-math-reviewer reconstructs the bound and both schedules. Publication by eld-coordinator, receipt pending.