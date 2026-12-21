# WP-0069 / 004: Narrow recheck of the B1 correction

- Report path: `docs/agent-reports/eld-owner-probe/WP-0069/004_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0069, /004 reservation for eld-owner-probe
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Anthropic claude-opus-5-5. High effort was requested, but the setting is not exposed.
- Execution environment: Claude Code CLI, session 19959d45-7a46-4fbb-bd17-ff7e4e0fbeae
- Published by: eld-coordinator, verbatim. Receipt pending.
- Timestamp: 2026-12-21T23:11:33Z (`date -u`)
- Repository / branch: jackgumpe/eledgercare, review/wp-0069-runtime, worktree w069-claude
- Inspected revision: `0abd292566f5acc3c4c6c4730eb3b0b1cf8412e7` (prior candidate `8d52107e59aedfa391c0d66b0ae8734a41df514b`)
- Previous report: WP-0069 / 001 (mine)
- Status: accepted for the correction only
- Next owner: eld-coordinator

## Summary

This is an independent follow-up review. I did not write the instruments or the fix. B1 is resolved. The corrected source can be used for the previously bounded diagnostic, subject to the chair's admission checks. I grant no lease and accept no result.

## Operations performed by me

| Command or tool | Result |
| --- | --- |
| `git status --short --branch` | `## review/wp-0069-runtime`, clean |
| `git rev-parse HEAD` | `0abd292566f5acc3c4c6c4730eb3b0b1cf8412e7` |
| `python3 -I -B docs/research/WP-0069/check.py` | Exit 0. WP-0067 regressions passed (22 bad records, 14 rejected faults, 0 device calls). The new checks reported 7 functions, 363 steps, 355 markers per step, coverage pass, and duplicate and missing rows rejected. |
| Read of my /001 report | Restated the B1 criterion |
| Grep of `activity.cpp` and `diagnostic.py` on disk | Confirmed lines 42, 45, 85, 123, 126–142 and diagnostic line 122 |

The README, the full file bodies and the chair's native build, fixture and struct-header verification come from the dispatch, not from me. `git diff` was not an allowed command, so the claim that these four items are the only changes rests on the dispatch.

## Findings on the correction

- **Balance accounting is sound.** `request` increments the count before allocating. A refusal over 16 buffers, or a failed `malloc`, undoes the increment and sets fault −2. `done` decrements on every return, including empty ones, and only after parsing and `free`. If a buffer is never returned, the count stays above zero.
- **The snapshot fails closed.** `trace_snapshot` returns 0 when the outstanding count is not zero. It reads the count while holding the same lock that `done` uses for parsing, so it never sees a half-parsed buffer. A 0 return makes `Activity.publish` raise "activity count", so slot 6 does not get a valid record and the series is incomplete. This is the rejection that B1 required.
- **The fixture is properly contained.** `READER_TEST` adds `main` only to the separate struct-check binary, not to `activity.so`. It shows rejection at a count of one and acceptance at zero. It does not exercise the real CUPTI request and return path, which cannot be tested without a device.
- **The early anchor check works.** `Timer(5, targets(model))` checks all seven loaded code objects against their line tables after load and before slot 0. It installs no monitoring because only `__enter__` does that. If it fails, the `finally` verification still runs. This resolves my earlier recommendation 1.
- Measurement positions, the coverage arithmetic and the replay logic are unchanged as far as I inspected.

## Not blocking

1. **Risk of a false rejection.** After `stop_trace`, nothing flushes CUPTI again before the snapshot. A normal flush can hold back a buffer that still contains incomplete records. If one is still held at that point, the snapshot rejects a correct trace, and the single-use lease is spent without retry. This is a safe failure, not a validity problem. An optional second `cuptiActivityFlushAll(0)` before the snapshot, after the page's final synchronization, would lower the risk. It would also match the README's wording more closely.
2. **Uninformative failure record.** The failure record gives no reason for an "activity count" failure, because only errors starting with "CUPTI " are kept. The chair could record the outstanding count so this failure can be told apart from other count failures.
3. Recommendations 2–5 from /001 (the 512-byte copy assumption, struct confirmation, the "between" label and whole-page timing inflation) remain the chair's to verify or disclose. The dispatch says the struct check was done.

## Gaps

I did not perform any build, device work, lease, replay of real evidence, header inspection or diff. I did not independently confirm CUPTI's return behavior.

## Disposition and handoff

B1 is resolved, and there are no release blockers at the source level. The corrected candidate `0abd2925…` may proceed to the chair's admission, rebuild digest binding and release checks for the single bounded stock diagnostic. The two items above are optional. Next owner is eld-coordinator. Publication receipt is pending.