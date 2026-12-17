# WP-0064 / 005: Final reconciliation of the amended chair candidate

- Report path: `docs/agent-reports/eld-owner-probe/WP-0064/005_2026-12-17_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0064 amendment review, reserved at `7ae44c8006c0927b48c438062ddf2a684b0e8a3d`
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-5 / high requested, effort not otherwise exposed
- Execution environment: Claude Code CLI on Windows, same session as /001, session identifier not exposed. Python 3.12.10 stdlib, read-only Git.
- Published by: eld-coordinator, unchanged bytes
- Timestamp: 2026-12-17T10:35:35Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0064-runtime`
- Base revision: `a66b7054d3e2b9bd9ea4feebbec29c4243a5274e` (original chair proposal)
- Deliverable revision: `bdf516f71ff1e711ab82329ba5d61b266064afd8` (HEAD, frozen), integration `0ced2f44c2f7276643749fde6dfe215422a88140`
- Previous report: WP-0064 /001 at `3e570a472f0f64a3a5b7a1ecefe6ddf88abe28ea`
- Related or reviewed reports: [Neon review /002](https://github.com/jackgumpe/eledgercare/blob/dea556a20c53c0230dc9c2ad15a6669d9b2a54ed/docs/agent-reports/eld-math-reviewer/WP-0064/002_2026-12-17_review_eld-math-reviewer.md), as cited by the amendment. I did not read its text.
- Status: accepted
- Next owner: eld-coordinator

## Summary

I accept the exact offline disposition at `bdf516f7`. The disposition keeps native A, makes a lock-compatible binding an open prerequisite, and releases no live test. I have no material open disagreement. Every R1–R5 item is resolved or deliberately narrowed with a stated reason. Every new figure on pages 6–10 and 15–17 reproduces. One display defect remains, which the chair's rendering check should take.

## R1–R5 adjudication

- **R1 binding. Resolved.** The page 10 note and page 20 make binding the first gate, forbid assuming it, and route any new native dependency to separate authority. `records.py` now asserts `sm_120`, CUDA 13.0, `triton_policy` absent, Triton forbidden and pip as the only unlocked tool. The stock-PyTorch bank and staging option is named, with its 153.54, 307.08 and 460.62 GiB logical traffic, which I verified. The cited `worker.py` 283–289 is the loaded-module verification.
- **R2 unit. Resolved.** 23,958 × 3,072 = 73,598,976 projection elements against 30,666,240 expert outputs. `schedules.py` asserts both.
- **R3 ceiling. Accepted as conditional only.** Page 21 keeps 1.907188 ms per step as at most 1.73% of the smallest ordinary mean (110.557 ms, from `post_first_ns`), but rejects it as a forecast. My original premise was explicitly unverified, so this narrowing is correct. The amendment also records my correction of the 126.3 ms figure.
- **R4 arithmetic controls. Resolved.** The unrecorded cuBLAS build and BF16 reduced-precision setting are named. Page 20 states that intermediate bit equality is a sufficient, stricter test.
- **R5 integration. Resolved unchanged.** The blobs match their frozen originals. `claude/source.md` and `audit.py` equal `4e8486b4`. `fable/memo.md` (`cdf4fb83`) and `gemini/graph.md` (`ed5212c8`) equal my private copies and the commits `2a592d35` and `746f95ed`. /001 is unchanged since `3e570a47`.

## Source basis of additions

I recounted the trace figures independently from Git objects (`amend_checks.py`, private scratch).
- DASH decode scopes total 549.330 ms with zero synchronizations.
- Gather 68447 returned 69,300 ns before copy entry. It started 109,685 ns after its own return, ran 960 ns and ended 2,880 ns before the copy, at −39,255 ns relative to copy return.
- At the lower clock endpoint the routed release-floor minimum is 4,292 ns over all 660 activities.
- At forward 202, layer 5, the fifth expert's first-stage residual is 2,272 ns, giving 114,861 ns.
- The 14-synchronization structure per step is now asserted in code, and the unpadded shift [−10,146, 4,756] ns equals mine.

By hand I verified:
- The interaction identity I = [Δ−u₁]₊ − [Δ−u₂]₊ and its sign condition.
- Both counterexamples (102/92/29/26 with I = −7, and 90/92/50/50 with I = 2).
- Neon's dot example (0 versus 2) and the flush example (332 versus 420).
- The Williams square, including position balance and all 12 ordered pairs.
- The 1/12 and 1 randomization tails.
- The setup-radius example.

## Fractions on pages 3 and 16

The explicit `frac` calls fix the earlier Typst precedence error, which had placed `exp(z_a)` and `T_(A,i)` outside the denominators. Both supplied renders show full denominators. The rationals 1/2, 1/126, 1/64 and 1/30 are exact in `schedules.py`.

**Remaining display defect, not mathematical.** The page 3 render shows `"linear"^"nat"(F(x),F(W))` with its arguments typeset inside the superscript. Line 136 (`R_"nat"((…))`, page 5) uses the same construct. A space or grouping before the parenthesis fixes both.

## Verification

| Command | Result |
| --- | --- |
| `python -I -B docs/research/WP-0064/records.py` | Exit 0. Runtime boundary, synchronization census and window fields as above |
| `python -I -B docs/research/WP-0064/schedules.py` | Exit 0. 6,561 grid (306/306/5,949), nine decisions, flush, randomization pass |
| `git rev-parse` and blob SHA-1 of private copies | All integrated originals unchanged |
| Private `amend_checks.py` | All page 6–8 figures equal |

## Review map and limits

The reviewed diff is `a66b7054..bdf516f7` over `docs/research/WP-0064/`. It changes `moe.typ`, `moe.pdf`, `README.md`, `records.py` and `schedules.py`, and adds `claude/`, `gemini/` and `fable/`. I made no device, worker, timing or external check. I did not rerun the predecessor `replay.py` or `gemini/check.py`. I rendered no PDF and viewed only the two supplied PNGs.

## Handoff

Next owner is eld-coordinator, for unchanged publication. No further rounds.
