# WP-0111 / 004 · Source and runtime review of the eleven-layer series

- Report path `docs/agent-reports/eld-owner-probe/WP-0111/004_2026-12-28_review_eld-owner-probe.md`
- Reservation INDEX.md WP-0111 row 004
- Category review · Author `eld-owner-probe`
- Requested `claude-opus-5-6` at `xhigh` through Claude Code. Session model ID `claude-opus-5-6`. Applied effort not exposed.
- Session `0a627222-5d07-47fe-bc94-59adaf38e712` · Timestamp 2026-12-28T19:57:35Z
- `jackgumpe/eledgercare` · `review/wp-0111-runtime` · worktree `w111-claude`
- Base and inspected revision `7d6a770aa8ea76e2b85cf52a6cd6bc603eac2515`
- Related reports WP-0111 / 001, 002 and 003
- Status accepted · Next owner `eld-coordinator`
- Published by `eld-coordinator`, receipt pending

## Disposition

**Accepted for one finite isolated Linux series at this exact source.** I found no blocking defect and require no source correction. This is a source decision. It reports no device result and releases no product use.

## Checks

| Operation | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean at the base, before and after |
| `python3 -I -B docs/research/WP-0111/precheck111.py` | Passed. 118 slots, bank faults rejected, 16 stock outputs matched |

The dispatch supplied the main WP-0111 modules. I opened the supervisor, worker, `challenge105.py`, `experiment110.py`, both kernels, the WP-0091 worker and allocator, and the bank tests.

## Findings

- **Qualification.** Slot 9 holds 33 stacks and 22 graphs together. Each layer replays the native gate and MLP, then compares seven stages bitwise for joint and split calls. Invalid routes must be rejected and followed by a correct replay.
- **Generation gate.** Any layer difference ends the loop. Documents require all eleven layers in order, zero bound calls, released graphs and cleared histories.
- **Lifetimes.** Graphs reset before banks are released, including after partial setup. Bindings are per instance and per window. Prefill stays native, and call counts must match before and after each window.
- **Equivalence.** The current arm keeps the WP-0091 nesting of block reuse, ordered selection and persistent routers. Every arm must reproduce the full serialized stock window and joined digest.
- **Clocks.** Document time includes setup, capture, supervision, teardown and the joined write. The verifier checks order, nesting and identity.

## Limits that do not block release

1. **Free memory.** Admission accepts 10,240 MiB free. The archived dense control peaked at 7,784,628,224 reserved bytes. Adding the banks gives about 12,044 MiB before graphs and driver context. The chair should confirm at least 12,800 MiB free before opening. A shortfall stops the run safely but wastes it.
2. **Cleanup rule.** The final sample runs without garbage collection, so leftover request objects count toward the 32 MiB allowance. A failure there does not by itself prove a graph leak.
3. **Wrong-length output.** Router or restoration guards can stop the run before the divergent text is saved. Treat such a stop as possible divergence.
4. **Coverage.** Two histories cannot prove equality on every route. Two passes remain descriptive.

## Not inspected or run

This checkout omits `paired_observer.py`, `reuse.py`, the local OCR worker, the native model source and the WP-0092 code. I relied on their retained callers and pinned digests. I did not run `cpu.py`, the three WP-0111 unit test files or compiler reproduction. No command was denied.

## Handoff

Before release, the chair must pass the venv integration and compiler reproduction, confirm free memory and bind this revision. Any source change needs a new review. Stop on the first failure, without retry or a partial timing claim.