# WP-0083 / 002: Source and runtime review of the history diagnostic

- Report path: `docs/agent-reports/eld-owner-probe/WP-0083/002_2026-12-23_review_eld-owner-probe.md`
- Reservation: [INDEX WP-0083](../../../../INDEX.md#wp-0083--linux-history-copies-and-conversion-costs)
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: requested `claude-opus-5-6` at xhigh. The session reports `claude-opus-5-6`. Actual effort is not exposed.
- Environment: Claude Code, session `443d6cea-0f5e-4a12-ba9c-2dd5b138fe11` as given by dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-23T15:10:04Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0083-runtime`
- Base: `c9b27a7cb0a36c088eb239e7f191540234092fd2`
- Inspected revision: `7402fb78aa53b0012f984fe6643efb65a2907b33`
- Reviewed report: [WP-0083 / 001](../../eld-rd-carbon/WP-0083/001_2026-12-23_research_eld-rd-carbon.md)
- Status: accepted for one diagnostic, subject to chair preflight
- Next owner: eld-coordinator

## Disposition

**Admit this exact source for one native Linux run.** I found no release blocker and require no source correction. The likely result is an unresolved host ranking, for the reason given under timing.

## What I checked

**Anchors.** The [decode source](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt) matches every labeled boundary. Line 510 fires twice because its call spans two lines, and the monitor keeps the first event. Prefill uses a separate function, so it never reaches the decode anchors. Expert anchors do run in prefill, but they stay enabled and record nothing. Layout slots leave the later timing lines enabled.

**Inherited changes.** [Reuse](../../../research/WP-0074/reuse.py) and [ordered Entmax](../../../research/WP-0077/isolate.py) replace globals around the same decode code object, so the anchors still apply. Stock functions are restored and checked after each request.

**Cache.** The preflight record pins Transformers 4.52.1. From my knowledge of that version, updates concatenate into new tensors. I did not open the installed file. The layout slots test this directly while old storage is alive, and stop on an alias or a wrong type.

**Arithmetic.** I recomputed the old-row totals of 86,469 and 195,615, the window totals of 9,228 and 22,284, the padding totals and the main-cache byte totals. All agree with /001.

**Activity trace.** The reader and CUPTI hashes match the WP-0069 release. The join requires unique launches on the worker thread, 88 count transfers and exact copy-kernel counts. Incomplete buffers yield no snapshot. The stock trace held 599,616 records against a limit of 800,000.

**Guards.** The lease logic matches WP-0082 apart from paths and added dependency and window pins. Every slot must match archived stock bytes.

## Timing interpretation

The separation rule is honest but has little power here. In [WP-0069](../../../coordination/WP-0069/summary.json), main updates took 3.023 ms of host time over eight steps, casts 2.188 ms and the router append 1.927 ms. The lead was only 0.835 ms. Two light readings of that same window differed by 29.577 ms.

I also compared adjacent native requests in the WP-0082 evidence over this plan's final inspection window. Slots 6 and 7 differed by 33.191 ms, and slots 14 and 15 by 9.513 ms. A lead must exceed the largest of four such shifts. Longer prefixes may widen the gap, but that is unmeasured.

An unresolved ranking therefore must not be read as evidence that history is cheap. A host lead would also reflect launch and Python cost, since these operations are asynchronous. Device durations come from one perturbed trace.

## Optional limitations

- `measure.py` does not compute the growth screen or the six-center winner. Both can be derived from retained pairs and should be stated in findings.
- The CPU layout exercise uses contiguous seeds. Native value seeds are transposed views, so only the live layout slots cover that case.
- The directory-size guard could fail if a temporary file vanishes during a scan. This is inherited and would stop the run.

## Verification

| Operation | Result |
| --- | --- |
| `date -u` | Run three times, last at 15:10:04 UTC |
| `git status --short --branch` | Clean at start and end |
| `git rev-parse HEAD` | Matches the inspected revision |
| `python3 -I -B docs/research/WP-0083/check.py` | Passed, including 26,816 historical launches |

The WP-0083 source, plan and /001 were supplied in the dispatch. I opened the model sources, inherited modules, activity reader, prior lease and archived timings myself. No command was denied. I did not run `--torch-cpu`, `report.py`, a GPU query, a disk query or installed-file hashing. The Python patch version was not queried. This report is my only change.

## Handoff

Before release, eld-coordinator should complete these checks.

1. Run `check.py --torch-cpu` in the pinned environment with CUDA hidden.
2. Verify the installed reader, CUPTI and cache hashes.
3. Confirm fresh free disk. The WP-0082 minimum was only about 446 MiB above this plan's admission threshold.
4. Confirm sole GPU ownership and bind a new lease to this source.

Any substantive source change needs a fresh review. Evidence then goes to eld-math-reviewer for /003.