# WP-0069 / 001: Source and release-safety review of the stock Linux decode timing diagnostic

- Report path: `docs/agent-reports/eld-owner-probe/WP-0069/001_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0069 table, row eld-owner-probe
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Anthropic claude-opus-5-5. High effort was requested and is not exposed.
- Execution environment: Claude Code CLI, session 04bf2323-665a-4251-8e69-4a01aeba3805
- Published by: eld-coordinator, verbatim. Receipt pending.
- Timestamp: 2026-12-21T23:07:57Z (`date -u`)
- Repository / branch: jackgumpe/eledgercare, review/wp-0069-runtime, worktree w069-claude
- Base and inspected revision: `8d52107e59aedfa391c0d66b0ae8734a41df514b`
- Status: changes-requested (one small correction)
- Next owner: eld-coordinator

## Summary

This is an independent review of the frozen WP-0069 instruments before release. I had no part in writing them. The design matches the plan and fails closed in almost every path. I found one defect that could let incomplete API activity pass as complete. It needs a one-line fix before release. I grant no lease and approve no optimization.

## Operations performed by me

| Command or tool | Result |
| --- | --- |
| `git status --short --branch` | `## review/wp-0069-runtime`, clean |
| `git rev-parse HEAD` | `8d52107e59aedfa391c0d66b0ae8734a41df514b` |
| `python3 -I -B docs/research/WP-0069/check.py` | Exit 0. WP-0067 regressions passed. The new checks reported 7 functions, 363 steps, 355 markers per step, coverage pass, duplicate and missing rows rejected. |
| Read of generator lines 1160–1189 and expert lines 785–804 | Confirmed the anchor meanings (below) |
| Grep of observer tool IDs | The WP-0067 observer uses tool 4 and timing uses tool 3, so they do not collide |

The other file contents came from the dispatch. I did not inspect the installed CUPTI headers, the model config or the runtime modules.

## Confirmed points

- Line 1177 runs right after `int(torch.argmax)` at 1176. That conversion already synchronizes, so the timer adds no barrier. The locals `nxt` and `step` both exist at that line. Line 1177 also runs for the stop token before the `break`, which gives the expected 364 decision edges.
- The check ran slots 2 and 3, then 5 and 6, on the same code objects. Generator anchors that slots 2 and 3 had disabled still fired in later slots.
- Each page clock includes monitoring. Trace archiving happens after the final synchronize. The output row carries no timing fields, so byte parity with WP-0067 is unaffected.
- CUPTI timestamps and `monotonic_ns` both use CLOCK_MONOTONIC. CUPTI's system thread ID matches `threading.get_native_id`. The concurrent-kernel activity kind does not serialize kernels. The cost of enabling the trace lands in excluded step 475. The flush at step 487 follows a synchronizing host read, so device work in the analyzed steps should already be complete.
- An exception inside a callback propagates, so the worker fails. `__exit__` then removes the tool and stops the trace. The supervisor writes terminal, attempted and not-started records, plus the device return, in `finally`. The release check pins the reviewed sources.
- Replay merges overlapping intervals before measuring them and checks that each step's time adds up exactly.

## Release blocker

**B1. Undelivered activity buffers are not rejected.** After `cuptiActivityFlushAll(0)`, `stop_trace` and `trace_snapshot` never check `outstanding`. If a runtime or driver buffer is never returned, the per-step checks still pass. They only need at least one record of each API kind. API time would then be understated and "neither" overstated. The plan says incomplete activity must be rejected.

**Minimal correction.** In `stop_trace`, after the flush, call `fail(-6)` when `outstanding != 0`. Alternatively, make `trace_snapshot` return 0 in that case. Then rerun `check.py`, and have the chair rebuild and record the new digest.

## Recommended, not blocking

1. **Check deep anchors earlier.** The anchors for decode, attention and experts are first checked when the slot 5 timer is built. That is after five slots of the lease are spent. Checking all anchors right after load would make a mismatch fail before slot 0.
2. **Confirm the 512-byte count assumption.** Replay requires exactly eleven 512-byte device-to-host copies per step. That only holds if `tokens_per_expert` holds 64 int64 values. I did not verify this. The chair should confirm it from the pinned config before release. Otherwise a correct run could fail replay.
3. **Check the CUPTI record structs.** The collector reads records as `Kernel10`, `Memcpy6` and `Memset4`. The built-in test only checks the code against itself, not against what CUPTI actually emits. The chair should confirm these against the installed 13.0.85 headers at build time.
4. **Note on labels.** The residual label "between" also covers the time from each decision to layer 0 attention, which includes embedding and position setup.
5. **Note on slots 5 and 6.** Anchor callbacks fire on all 363 steps, not only the sampled ones. The analysis compares only the matched steps, which is correct, but whole-page times in these two slots are slightly inflated.

## Gaps

- I did not run the build, device, lease, replay against real evidence, or any external source, as the assignment requires.
- I did not confirm the interpreter version separately. `python3 --version` was not an allowed command, though `check.py` passing implies sys.monitoring support.
- Installed modules, headers, config and hardware remain for the chair to verify.

## Disposition and handoff

Changes requested for B1 only. Once B1 is fixed on a new frozen candidate and `check.py` passes again, I see no other source-level reason to withhold this single bounded diagnostic. Next owner is eld-coordinator. Publication receipt is pending.