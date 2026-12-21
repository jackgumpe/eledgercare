# WP-0070 / 001: Independent review of the native Linux router diagnostic and one-layer replay

- Report path: `docs/agent-reports/eld-owner-probe/WP-0070/001_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0070 table, row 1
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-5. The high effort was requested, and the session does not expose the effort setting.
- Execution environment: Claude Code CLI, session 79ea64a8-a170-4341-b93b-09d942370c9b
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-21T23:45:36Z, from `date -u`
- Repository / branch: jackgumpe/eledgercare · review/wp-0070-runtime · worktree w070-claude
- Base and inspected revision: 0371ee8e306f1ef8dd675a21d7858475fa8c459e
- Status: accepted for launch preparation, with chair-side conditions
- Next owner: eld-coordinator

## Summary

This is an independent source and release-gate review. I did not author any of the reviewed code. I found no material blocker in the source. The design may proceed to the chair's separate binding of pins, model, hardware and sole lease. The outcome needs a separate review by Neon afterward.

## Supplied versus performed

The dispatch supplied these files: routing, the reservation, the assignment, the plan, the README, positions.py, router_worker.py, router_lease.py, bench.py, report.py and check.py. It also supplied the claim that the CPU torch mode passed. I did not reproduce that claim.

I performed these operations myself:

- `git status --short --branch` reported a clean worktree on review/wp-0070-runtime.
- `git rev-parse HEAD` returned 0371ee8e306f1ef8dd675a21d7858475fa8c459e.
- `python3 -I -B docs/research/WP-0070/check.py` passed. The WP-0069 regression lines printed, followed by "Anchor, capture, partition, order, negative fixtures and clocks passed".
- I read these lines with native tools:
  - hf-modeling_deepseekv2 lines 120–144 and 339–531
  - hf-dash_attention lines 760–804
  - hf-modeling_unlimitedocr lines 1160–1189
  - WP-0067 paired_observer.py

## Findings

**Anchors.** Each anchor sits on a statement that runs exactly once per call. These are 132, 367, 372, 353–355, 462, 486, 516, 520 and 521. Line 1177 runs before the EOS test. That gives 364 choice events and 363 decode forwards at positions S+step. So P=279 depends on a prompt length of 279, which `inspect_rows` checks against `qp`. A mismatch stops the run loudly. It cannot produce a silently wrong row.

**Capture identity.** Every captured name is already bound at its anchor line.
- `k_bar` and `chunk_valid` are bound before line 411.
- All consumer arguments are bound at line 462.

The captured score is the same object that line 520 passes to line 527. Line 516 builds router keys with a fresh `torch.cat` on every step. The history check compares each prefix byte for byte with the previous one. Prefill leaves `pos` at −1, so it never triggers a capture. Slots 1–8 return DISABLE on lines 520 and 346. The fixture still captured all rows in slot 9 because removing and re-adding the local events re-arms them. My check run reproduced this on the same synthetic code objects.

**Exactness.** I compared the research `build`, `score`, `entmax` and `select` against the native lines one operation at a time. They keep the padding, mask and reduction order. They also keep the clamp, sentinels, fallback, `cat` and `bias.float()`.
- The rank view `(-1,1,1).transpose(0,-1)` matches `_make_ix_like` for a 3-D input.
- The `pad==0` branch is safe because n·32 = p+1 there.

The stale current column in the summaries arm is always masked, and the column comparison skips it. The earlier local columns b−1 to b−3 are complete and are checked. The counts of 13 builds and 21 ranges match widths 9–21 and top-M windows 9–16. Byte equality catches −0 against +0.

**Bounds and failure paths.** Every guard in the plan is enforced in code. The disk and run-size limits, log cap, startup time, per-slot time, replay time, suite time and wall-clock time all have checks. Only the owned process group is signalled. The terminal file always records attempted, valid and unstarted slots. A failure inside a callback ends that read, and the record is retained.

**Paired estimands.** The order design was verified mechanically. Each arm takes each position twice, and every directed adjacent pair occurs twice. The interval includes the shared native attention step. The native arm also pays for the decorators. The README states both points.

## Optional limitations, not blockers

1. The saving in the vectors arm is about 705 skipped small `arange` launches, against a sequence total that is probably hundreds of milliseconds. The all-eight-positive rule may therefore fail to show it. That would be a valid null result, not a defect.
2. Retaining `k_all` and `v_all` for 363 steps uses memory that grows with the sum of positions. Nobody has measured this. The 12 GiB checks stop the run if it overflows.
3. cuBLAS may pick different kernels in the replay because the memory layout differs. That would show up as a mismatch that stops the comparison. It would waste the lease without corrupting the evidence.
4. My authorized commands could not show which interpreter version ran check.py. The worker relies on CPython 3.12.10.

## Chair conditions before launch

These are release conditions, not source corrections.
- Bind `release.json` so that it pins this source revision, the review, the preflight hash and the GPU identity.
- Supply the 4,200 s outer watchdog and the sleep inhibitor outside this source. router_lease.py does not contain them.
- Confirm that the Witness monitoring tool ID is not 3. WP-0069 used the same pairing without a collision.

## Denials and gaps

- I did not run the CPU torch mode, report.py, the device, the model, any installation, or any external source.
- I did not run a version query.
- I made no edits apart from this report.

## Handoff

Disposition: proceed to chair binding and a supervised sole lease. No source changes are required. Neon reviews the outcome before disposition.