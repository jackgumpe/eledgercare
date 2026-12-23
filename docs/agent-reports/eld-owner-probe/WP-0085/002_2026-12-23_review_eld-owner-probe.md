# WP-0085 / 002 · Source and runtime review of the twelve-page comparison

- Report path `docs/agent-reports/eld-owner-probe/WP-0085/002_2026-12-23_review_eld-owner-probe.md`
- Review · eld-owner-probe · 2026-12-23T20:30:46Z · **accepted for one release**
- Requested route `claude-opus-5-6` at xhigh through Claude Code, session `a6d40814-9fd1-490c-b03b-d9e0470a327d` as supplied. The environment names `claude-opus-5-6`. Applied effort is not exposed to me.
- jackgumpe/eledgercare · `review/wp-0085-runtime` · w085-claude
- Packet base `2c720589b602dd795bec45a83ad2675f15d1d960`
- Inspected revision `4a1b6945ecdb5664729dc223620722a741d8d039`
- Reviewed [/001](../../eld-rd-carbon/WP-0085/001_2026-12-23_research_eld-rd-carbon.md). Independent of its author and the chair.

## Disposition

**Admit the 65-slot series at this exact revision, under the chair's later release only.** I found no launch blocker. No correction is required for safety or validity. One inherited supervisor race deserves a small fix if the chair is willing to refreeze.

## What I checked

**Paths.** The worker resolves the WP-0085 schedule, inputs and lease, the WP-0074 reuse and the WP-0077 ordered path. Stock slots receive no substitution. B copies the decode globals, replaces scoring and selection, then restores the originals. Prefill stays native in both arms.

**Equivalence.** Native eligibility stops four blocks before the query block, so the stale final summary is always masked. Reuse rebuilds at 827 and at each multiple of 32. Selection receives descending top-16 values, and the later shift and halving preserve their order. This supports equality but does not prove it on new long outputs. Every B call must therefore match the first stock record byte for byte.

**Natural stop.** The page guard blocks stop until three markers appear. Both arms keep the 24,000-ID budget. The stock length only bounds B's scoring calls, so a longer B output fails the run.

**Clocks.** The choice anchor at line 1177 fires once per choice, including stop. Lines 540 and 580 each run once per request. Document time includes all four windows, the checks between them and durable assembly.

**Truth.** Scoring uses frozen source strings and runs after the first document clock closes. Duplicate, empty and misplaced pages fail. A truth failure withholds the award without stopping the run.

**/001.** Its position counts, 28 builds at 840 IDs, budget arithmetic and mixed-window counterexample are correct. Its raster memory figure uses a nominal 3,300-pixel width. The frozen width is 3,301, giving 151,515,900 bytes. The difference is immaterial.

## Runtime envelope

WP-0083 calls took about 10.5 seconds for 210 IDs. At that rate an 840-ID request needs about 42 seconds and the scored series about 28 minutes. The suite limit leaves room for roughly 2,700 IDs per dense request. These are projections.

WP-0083 opened with 15.23 GiB free against the 14.5 GiB admission floor. The chair must observe disk and GPU ownership again. The 4,900-second watchdog, 8-second unit stop and sleep inhibition are absent from the source, so the release must bind them.

## Recommended, not required

`volume()` in `page_lease.py` can list a temporary record that the worker removes before it is sized. The supervisor would then stop a healthy run. This cannot create a false win, but no retry is allowed. From about 430 writes, 2 ms per archived write and a 2-second scan interval, I estimate at most 0.5 expected collisions and probably far fewer. WP-0083 saw none in 125 samples. Ignoring `FileNotFoundError` for a vanished file fixes it. That edit needs a new freeze and a short review.

## Limits on claims

- Enlarged pages reach the model with text about 35% smaller, because each page is fitted to 1,024 pixels. Canvas and legibility change together, and truth may fail there.
- Dense requests may miss 840 IDs. The code then withholds the claim across all windows.
- Percentages include observers, raster hashing and integrity checks in both arms. They are not product latency.
- A pass covers this fixture and the joint change only.

## Operations

| Exact command | Result |
| --- | --- |
| `date -u` | Start 20:27:27, last 20:30:46 |
| `git status --short --branch` | Clean at each check |
| `git rev-parse HEAD` | Inspected revision, unchanged |
| `python3 -I -B docs/research/WP-0085/check.py` | Passed with 12 pages, 1,183 words and 64 timed slot fixtures |

The dispatch supplied the routing files, plan, /001 and WP-0085 source. I separately read the inherited WP-0066, 0067, 0070, 0074 and 0077 modules, the worker observer and protocol, archived model source and selected WP-0081 and WP-0083 evidence. No request was denied.

I did not run the optional render check, evidence replay, Torch or any device work. I did not compare the archived model source with the installed checkpoint. The worker verifies that checkpoint at launch.

## Handoff

This report is the only addition. Publication and its receipt are pending. Next owner is eld-coordinator, for the exact release or the optional refreeze. After the run, eld-math-reviewer reconstructs the evidence.