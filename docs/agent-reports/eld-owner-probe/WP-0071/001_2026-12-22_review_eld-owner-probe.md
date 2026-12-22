# WP-0071 / 001: Independent review of the native Linux summary reuse page worker before release

- Report path: `docs/agent-reports/eld-owner-probe/WP-0071/001_2026-12-22_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0071 table, eld-owner-probe row
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Anthropic Claude Opus 5.5 (`claude-opus-5-5`) through Claude Code. High effort was requested, but the session does not expose the effort it actually used.
- Session: 05d5a5f9-0cf3-4d32-9b6f-39d3adaa16c8
- Execution environment: CLI, worktree `eledgercare-worktrees/w071-claude`
- Published by: eld-coordinator (pending)
- Timestamp: 2026-12-22T00:32:04Z (checks run)
- Repository / branch: jackgumpe/eledgercare, review/wp-0071-runtime
- Base and inspected revision: 0bfa4a020a512161616eb85f0bcbe8713c7e8f9e
- Status: accepted for release, with limitations
- Next owner: eld-coordinator

## Summary

This is an independent source review. I did not write or run any of the reviewed code beyond the authorized offline check. **Disposition: the source is accepted for release. No corrections are required before launch.** The limitations below are about interpretation and diagnostics. None of them blocks release.

## Operations performed

| Command or tool operation | Result |
| --- | --- |
| `git rev-parse HEAD` | 0bfa4a020a512161616eb85f0bcbe8713c7e8f9e |
| `git status --short --branch` | clean on review/wp-0071-runtime |
| `date -u` | Tue Dec 22 00:32:04 UTC 2026 |
| `python3 -I -B docs/research/WP-0071/check.py` | Passed. It printed the WP-0071 pairing, guard, cutoff, lifecycle, gate and decision line, plus four lines from the predecessor WP-0070 check. No error was raised. |

I did not run the `--torch-cpu` mode, any GPU operation or any model call. The chair's report of 4356 matched synthetic visits came with the dispatch and is a supplied reading only. I did not reproduce it.

Inspected directly:
- Pinned `hf-modeling_deepseekv2.py.txt` lines 215–246 and 339–531
- `WP-0070/bench.py` (`Engine`, `same`)
- `WP-0067/paired_observer.py` (`Witness`)
- How `run_infer_multi` resets peak memory in `workers/local_ocr/local_ocr/worker.py`

Everything else was read from the dispatch.

## Findings

**Live substitution.** `_patched_forward` looks up `_dash_decode_forward` as a module global at line 241. Rebinding the module attribute therefore reaches every decode call. The replacement function reuses the same code object, so the Witness still fires on it. It also uses a copied globals dictionary that differs only in `_block_scores_infer`. `Witness` watches code objects and never rebinds module names, so the copied dictionary cannot miss an observer wrapper. Prefill goes through `_infer_prefill_attend`, which reads the unchanged module globals, so prefill stays native. Selection and attention stay native too, because they resolve through the same unchanged globals.

**Score equivalence.** `Engine.build` and `Engine.score` match the native lines 385–417 in padding, masking, row maximum, division order, `nan_to_num`, scale, clamp and the final single-chunk `cat`. With one query, `iq[:,0:1]` is the same as the native chunk loop. The refresh rule `table.shape[1] != width` produces exactly the rebuild positions in `REFRESH`. A stale column is always block b, which is masked. The cutoff fixture covers this case correctly. At position 641, the fresh value is 1 and the cached value is 0, yet the scores still match.

**Parity coverage.** Slot 2 compares 3 stages × 12 layers × 363 visits against slot 1. Each visit checks dtype, shape, device and exact bytes. The summaries comparison excludes only the active column. That makes the cached table between rebuilds the decisive comparison against a fresh native `k_bar`. The append-only history check confirms the premise of the proof. The `Request.score` parameter names match the Witness's locals, so both arms take the same pairing and position path. `Witness.finish` checks every decode position in both arms, including timed slots.

**Restoration.** The `finally` block restores the module attribute, clears the tables and private globals, and removes the target after `Witness.__exit__`. `read_page` rechecks all four functions by identity before any classification.

**Timing controls.** Request setup and teardown fall inside the measured interval for the treated arm only, as the plan intends. Both arms carry the same observer load. Gate copies and trace receipts fall outside the timed window. Peak memory is reset at every call. The ABBA BAAB pairing matches `PAIRS`. The decision function matches the plan's rule.

**Resources.** The guards cover:
- the per-process memory fraction at 12 GiB
- a free-memory floor at admission
- a single owned compute context
- disk and log caps
- deadlines for startup, each slot and the whole suite
- a kill of the whole process group, with terminal accounting

## Limitations (not blockers)

1. Timed slots do not recheck append-only history or stale columns. They depend on the gate, Witness positions and byte-identical outputs.
2. The real decode body is first exercised under private globals in slot 2. The CPU mode uses a stub decode. A defect would stop the run at the gate, before any timing.
3. The `native_prefill` trace field only proves that the module attribute is unchanged. Witness prefill records carry the real evidence.
4. If cleanup in `main` fails after the original exception, `failure.json` can record the cleanup error in place of the original one.
5. Four pairs on one machine with one page give a descriptive screen only. The result does not generalize to other documents or hardware.

## Handoff

The chair binds the sole lease, sleep inhibitor, outer watchdog and release.json, and verifies resource return. This review does not authorize a launch. Publication of the report has not yet been confirmed on the remote.