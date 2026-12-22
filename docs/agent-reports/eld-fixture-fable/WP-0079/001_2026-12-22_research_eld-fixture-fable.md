# WP-0079 / 001: Deferred GPU work can hide history copies behind the expert count read

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0079/001_2026-12-22_research_eld-fixture-fable.md`
- Category: research (independent opening)
- Author: eld-fixture-fable
- Route: Claude Fable 5.2 (`claude-fable-5-2`) via Claude Code CLI, effort high requested and not exposed, session `0238e369-07d9-4437-87bd-c11e35be476f`
- Timestamp: 2026-12-22T18:27:11Z
- Branch and revision: `research/wp-0079-interactions`, clean at `8eb38467a0f574e21244eeda8ee6b8e80deeb77b`
- Status: ready-for-review. Next owner: eld-coordinator

## Result

**Test expert dispatch first at the measured lengths. Decide longer prefixes separately.** No other opening was seen.

**Observed.** I read the detail intervals in `docs/coordination/WP-0074/summary.json` for all six profiles.

| Interval | Sample time, ms |
| --- | ---: |
| Dispatch group | 59.22–65.24 |
| History appends (lines 509, 516) | 9.32–9.97 |
| Full-history casts (475–476) | 3.99–4.41 |
| Count read (790) | 5.31–6.63 |

Dispatch is 6.35–6.54 times history in every profile. The gap exceeds the timing shift on the short input only (49.90 against 27.57 ms). It falls below the shift on the order (50.49 against 61.93) and on three pages (52.49 against 83.88). The ordering is stable but descriptive.

**Mechanism.** These are host clocks over asynchronous GPU calls. A copy that grows with the prefix costs the host one call wherever it is issued. Its GPU time is paid at the next synchronization. The first one in the supplied path is the count read, which sits inside the dispatch group. Gate lines 522–559 were not supplied, so an earlier wait there is unchecked.

**Conditional inference at measured lengths.** The count read averages 30–38 µs if each sample holds 176 expert visits. I inferred that count from 1,200 visits per 100 IDs and the label chain. On that basis the GPU has nearly caught up when the host reads, so the host sets the pace. Removing history copies could then save at most their own call time.

A second distortion is marker density. Dispatch carries ten marked intervals per expert visit against two for history. Dropping the loop intervals labelled dispatch still leaves 45.60–50.83 ms. Neither mechanism reverses the order here.

**Strongest contrary case.** Copied rows grow linearly per step and quadratically per request. Three pages copy 195,615 rows per layer per tensor (210 steps from 827). Four times the prompt and output copies 3,131,100, sixteen times more. Host call time stays flat. Once GPU work per layer outruns the host, the wait appears at the count read. The profile would then promote dispatch when upstream work is the cause. Removing that read would move the wait to the next token choice.

**Falsifier.** At a materially longer prefix, the count read grows with length while sorting and combination stay flat. That reverses my priority for that length. A flat count read keeps history behind dispatch.

**Minimal decision experiment.** Use stock arithmetic with reuse active, order-balanced, on the three-page window and one prefix about four times longer. Time outer boundaries only for the two appends, the count read and expert inference. Run with and without inner markers at matched steps.

- **Dispatch survives:** the count read is flat and the group still leads history by more than the shift. Test dispatch.
- **Observer artifact:** the lead vanishes with fewer markers. Stop and resolve the observer.
- **GPU-bound:** the count read grows. Separate appends, casts, mask, scoring and attention before any history trial, since preallocation removes only the appends.

**Viable alternative.** Run the longer-prefix reading alone first if long documents are the priority.

## Checks and gaps

- **Run by me:** `git rev-parse HEAD`, `git status --short --branch`, `date -u` and `python3 -I -B docs/research/WP-0074/check.py`, which returned PASS. The interval arithmetic above is mine.
- **Supplied and not re-derived:** the findings, source excerpts and shares.
- **Not run:** `report.py`.
- **Unmeasured:** cache dtype, the crossover length and GPU time per copy.
- No writes, denials or external access. Receipt pending.