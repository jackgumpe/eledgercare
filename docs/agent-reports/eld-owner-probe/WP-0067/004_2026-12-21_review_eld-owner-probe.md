# WP-0067 / 004: Independent record of the missed offline regression

- Report path: `docs/agent-reports/eld-owner-probe/WP-0067/004_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0067 /004 reservation for eld-owner-probe
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-5. High effort was requested. The effort actually applied is not exposed.
- Execution environment: Claude Code CLI, provider session 279ed086-fd9b-4e5f-9f5a-f05f3d400d5b
- Published by: eld-coordinator
- Timestamp: 2026-12-21T21:41:39Z (UTC was 21:41:21Z at the start)
- Repository / branch: jackgumpe/eledgercare, review/wp-0067-runtime
- Base revision: `e23faaf8f0ef3d7e26e030a8e81e2b7674160bde` (clean at start and end)
- Deliverable revision: `cc3c1bed4fd7b0869b0cfd509edfd1f2ac34df15` research source, inspected at HEAD
- Previous report: WP-0067 / 001 at `015e795e8401bfa78a3a99c6b957101ed9931d09`
- Related or reviewed reports: WP-0067 / 001
- Status: accepted (the /001 regression condition only)
- Next owner: eld-coordinator

## Summary

This is a fresh independent follow-up review. I took no part in writing the source or /001. The regression that /001 could not run has now been run once exactly as mandated. It printed the expected counts, and the tool reported no error. The source is unchanged since `cc3c1bed`. The /001 pending regression condition is cleared. The chair's CPU Torch witness and M1 remain separate conditions.

## Objective and acceptance criteria

The task is to close the /001 evidence gap. The exact command must run on unchanged source and produce the counts /001 inferred: `original_failures=2`, `accepted_paths=3`, `rejected_faults=14` and `actual_no_grad=false`.

## Change inventory

I made no changes, staging or commits.

## Verification

| Check | Result |
| --- | --- |
| `git status`, `git rev-parse HEAD` | Clean, `e23faaf8…`, before and after |
| `git diff --stat cc3c1bed… HEAD -- docs/research` | Empty output, so the research source is unchanged |
| `python3 -I -B docs/research/WP-0067/check.py` (the entire single command) | Observed, see below |

The observed output came in two lines. The nested WP-0066 suite printed `bad_records 22`, `mixed_kernel 1`, `clocks 3`, `series 5`, `paths 2`, `callback_frames true`, `tripwire true` and `device_calls 0`. The WP-0067 regression printed `original_failures 2`, `accepted_paths 3`, `rejected_faults 14` and `actual_no_grad false`.

The tool reported no nonzero exit. In `check.py` the nested suite runs with `check=True`, and every `require` raises on failure. The final JSON line can only print after every assertion has passed. I therefore read the run as exit 0. The tool did not show a numeric exit code.

## Observed versus inherited

**Observed here:** The source is unchanged. The run printed the counts above. The worktree is clean. The run reproduced the old `KeyError('self')` defect under one wrapper and under two. The paired `Witness` accepted the direct path and both wrapped paths. All seven faults were rejected under each of the two decorators, which is 14 in total.

**Inspected, not re-derived:** `check.py`, `paired_observer.py` and the README pairing rules. They match the /001 description. Pairing is keyed on the active layer and the pending score, not on the depth of the caller frame.

**Inherited from /001 and not re-verified:** The callback correctness against the DeepSeekV2 source, the induction proof, the import and path identities beyond what `entry_check` asserts, the release binding and the listed residual risks. These are untested interleaved layers and exception paths, the unbound `release_sha256` in the audit replay, the absent evidence directory and the VENV read-only status, which the code does not enforce.

## Gaps

- The run used only the default decorators. The installed Torch `no_grad` witness (`--torch-cpu`) was not run and is the chair's task.
- I did not separately query the Python version.
- No live run, device, model or environment checks were made. This was by design.

## Handoff

The /001 condition requiring an independently recorded regression run is **cleared**. The source remains acceptable for one newly leased stock control, consisting of one excluded A.pdf warm-up and at most six dense reads. This holds only after two further conditions. First, the chair records the CPU-only Torch `no_grad` witness with devices hidden. Second, M1 is met by a fresh detached user service, followed by recorded checks that the process, lock and device were returned. WP-0066 must not be retried or pooled. Remote publication is pending, and it belongs to eld-coordinator.