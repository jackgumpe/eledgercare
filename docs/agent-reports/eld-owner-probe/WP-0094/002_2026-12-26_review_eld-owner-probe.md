# WP-0094 / 002 · Is the isolated projection comparison ready to run?

**Accepted for one finite supervised series at `8b483514cd65ecb64ad2717dfa82596db442ef5d`.** I found no release blocker and require no correction. This is an independent source and runtime review. No device run has happened and no speed claim is accepted here.

## What I checked

**Call paths.** Arm B extracts the original nested `project` code from `Attention.bind` and binds all eleven of its free variables. Diagnostics are off and the prior count is positive, so graphs cannot be captured again inside a sweep. Layer order, stream, layout, counter, copy, replay and three clones all remain. Arm A calls the three modules inline, as the native decoder does. Both arms share one loop, one input tuple and the same release of outputs. Closure creation and count audits sit outside the clocks.

**Collection.** The wrapper copies each hidden row and its native outputs, then passes the originals onward. The request must reproduce the slot 35 digests, page coordinates and cache appends. The saved copies use a new hash format with no direct earlier oracle. The A parity pass closes that gap by recomputing every saved output from its saved input, byte for byte.

**Stale results.** Parity holds the actual returned tensors. It rechecks the last B1 triple of each layer after the first and second rounds of B2 writes, then rechecks all of B1. The first two rows must differ in every column, so a borrowed output cannot pass by returning to its old value. The count of 32,808 distinct allocations is correct.

**Streams and retirement.** Capture drains the device first and uses the existing side stream. Replays run serially on the consumer stream. WP-0093 traces show new pool labels after reacquisition, which supports the disjoint pool check. Parity references leave scope before timing. Sixty weak references must be live before disposal and dead afterward. The request observers close before local work starts.

**Decision.** The rule requires seven wins, three per order, four positive balanced savings and a margin above both spread and order effects. Controls can veto. A local win uses completion time and also needs positive total and preceding-A savings. Setup and disposal are charged separately.

**Bounds.** Slot 35 previously took 11.96 s and reserved 7.77 GB. The saved rows add 25.8 MB and parity outputs add 58.1 MB. The 180 s and 12 GiB limits leave ample room. A failed local stage cannot produce a valid slot or a complete report.

## Optional limitations

1. The supervisor runs three `nvidia-smi` queries about every two seconds, including during timed sweeps. One disturbed control pair can raise the repeat floor and hide a real gain. This mainly costs sensitivity. Findings should mention it, and an unresolved result should not be described as proof of no gain.
2. Arm A submits 7,560 projection calls without a barrier. Host issue time may include queue waiting and is not pure CPU cost. The README already says this.
3. Isolated completion does not predict request latency. The README keeps that boundary.

## Verification

| Operation | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0094/check.py` | Passed all three groups covering sources and bounds, clocks and decisions, and closure guards |
| `git rev-parse HEAD` | Exact assigned base |
| `git status --short --branch` at start and end | Clean on `review/wp-0094-runtime` |
| Native read and search tools | Inspected the WP-0094 check, WP-0091 replay and allocator, WP-0093 experiment, worker and part of its reader, WP-0086 decision rule, WP-0087 references, native decoder and selected slot 35 and 36 evidence |

The WP-0094 worker, sweeps, reader, supervisor and WP-0093 `attention.py` were reviewed from the supplied readings at this base. I did not run the `--torch-cpu` or `--render` checks because they were outside my permitted commands. The chair should record both passing before release. I did not inspect the observer base class exit code or the installed Torch source. One search failed on glob syntax and I replaced it with narrower searches. No command was denied.

## Record

- Path `docs/agent-reports/eld-owner-probe/WP-0094/002_2026-12-26_review_eld-owner-probe.md`
- Category review · author `eld-owner-probe` · 2026-12-26T08:27:54Z · status accepted
- Claude Code CLI · session `0319dcdd-ff41-426d-ac7b-61a57a8b13ca` as supplied by dispatch · runtime states `claude-opus-5-6` · effort `xhigh` requested only, actual effort and usage not exposed
- Repository `jackgumpe/eledgercare` · branch `review/wp-0094-runtime` · worktree `/dev/shm/eld-wp0094-01a2949b/w094-claude`
- Inspected base and deliverable `8b483514cd65ecb64ad2717dfa82596db442ef5d`
- Reservation [INDEX](../../../../INDEX.md#wp-0094--linux-isolated-attention-projections) · related [001](../../eld-rd-carbon/WP-0094/001_2026-12-26_research_eld-rd-carbon.md) · design [README](../../../research/WP-0094/README.md)
- I did not author the reviewed design or source in this session. This report is the only change. No files written, no commit, no push and no device use.
- Publication by eld-coordinator, remote receipt pending.
- Next owner eld-coordinator for the pinned CPU checks, device admission and release of one series. Any source change after this base needs a new review. eld-math-reviewer then reconstructs the results in 003.