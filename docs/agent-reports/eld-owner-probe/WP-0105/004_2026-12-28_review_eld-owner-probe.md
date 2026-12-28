# WP-0105 / 004: Source and runtime review of the GPU scheduling candidate

- Report path: `docs/agent-reports/eld-owner-probe/WP-0105/004_2026-12-28_review_eld-owner-probe.md`
- Reservation: INDEX.md, WP-0105 / 004
- Category: review
- Author: eld-owner-probe
- Model: `claude-opus-5-6` per runtime disclosure. Effort xhigh requested, actual not exposed
- Environment: Claude Code CLI
- Session: dispatch names `b24b2436-87a5-472a-880d-2cb99bd577ea`. A local tool-output path showed `2381941c-2fb5-43f4-a34c-4366aa090cb6`. The coordinator should reconcile them
- Timestamp: 2026-12-28T07:25:52Z
- Branch: `review/wp-0105-runtime`
- Base and inspected revision: `c9e0a9f56840d1c48da2a7089395061e192d796b`
- Published by: eld-coordinator, receipt pending
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**ACCEPT** for one finite, isolated shadow series. I found no release blocker and require no source correction. This is not evidence of GPU exactness or speed. I authored none of the candidate.

## Findings

**Addressing.** `slot.py` clamps signed 64-bit IDs before narrowing. The largest bank offset is 73,400,319, within int32. Both grids tile their outputs exactly. `resident.py` clamps before `index_select` and uses fixed destinations.

**Replay.** Each call refills the buffers, replays on the private stream and reads one validity flag before releasing values. No schedule reads a route on the CPU. Invalid records must be rejected at both widths.

**Controls.** The reference and reduction match the checkpoint's width-one expert calls, FP32 weighting and BF16 cast. Live gate, routed and final values are checked bytewise. The tagged bank has a matrix-free oracle. The paired CPU control is judged on reduced output only.

**Stock path.** Hooks run only in P and are removed before the binding audit. Shadow work starts after all six generations, so no result can enter one.

**Limits.** Prior P peaks were 7.66 and 8.07 GB. The added bank, temporary tagged bank and graphs should fit under 12 GiB. The slot, suite, disk, foreign-process and lease guards are coherent.

## Possible empirical failures

- The Triton grid sums in a different order from the native projection, so a BF16 mismatch is plausible. That rejects the design without making the run unsafe.
- A bank oracle, gate replay or timed mismatch stops the series and withholds performance conclusions.

## Optional limitations

1. If the paired CPU control fails, `challenge105.py` drops it and still times the others. The decision can read `pass`. The plan requires withholding performance conclusions then, so check `counts_ok` first.
2. `screen` is not applied by the worker. Later analysis must use it unchanged.
3. Tagged cases do not run the split path. The real-weight audit does.
4. The closing weight check hashes router weights only. The shadow code only reads expert weights.

## Verification

| Operation | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` | Exact base, clean before and after |
| `python3 -I -B docs/research/WP-0105/check.py` | Passed. 2,070 rounds, 3,469 rows, 1,399 pairs, 16 forced and 6 invalid cases |
| `python3 -I -B docs/research/WP-0105/fixtures_test.py` | 6 tests passed |

The dispatch supplied the routing, plan and main sources. I separately read the checkpoint excerpt, WP-0103 worker, probe, judgment and lease, the WP-0100 transaction, the WP-0067 observer, both raster files and the author tests.

**Not run.** `cpu.py`, `resident_test.py` and `slot_test.py` were outside my authorized commands. I inspected them but did not reproduce their results. I did not inspect the `sources()` pin helper in full. No GPU, model or build ran, and no command was denied.

## Handoff

This report is my only change. The coordinator should publish it verbatim, record the receipt and bind one release to this source. Any change to reviewed source needs a new review.