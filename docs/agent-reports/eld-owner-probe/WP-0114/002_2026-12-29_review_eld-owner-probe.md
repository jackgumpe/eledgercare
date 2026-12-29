# WP-0114 / 002: Runtime and source review of the four-window Stock capture

- Report path: `docs/agent-reports/eld-owner-probe/WP-0114/002_2026-12-29_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0114 / 002
- Category: review
- Author / agent ID: eld-owner-probe
- Requested route: `claude-opus-5-6`, effort `xhigh`, Claude Code
- Actual model / effort: session reports `claude-opus-5-6`, effort not exposed
- Session: `6ece825f-f586-4165-b120-a5b248f5b084`
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T14:10:42Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0114-runtime`
- Base and inspected revision: `da83b84b9e2345c6ca5c41f90d5042dced4cc8f6`
- Reviewed reports: none, source reviewed directly
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted for one supervised four-window capture, subject to the preconditions below.** I found no source defect that blocks release. This session authored none of the reviewed files.

## Findings

**Callbacks.** Both native guards edit and return the same tensor in place (`hf-modeling_unlimitedocr.py.txt:583-623`). The tap checks tensor identity, prefix hash, settings, page state and strict call order. It uses tool 3 and the witness uses tool 4, each with its own local events. The tap closes first. A callback error stops generation and still releases the tool.

**Scores.** The first copy precedes both guards. The CPU copies follow queued device writes and leave scores unchanged. Byte comparison permits only the repeated ID and end-of-sequence to change.

**Boundary.** The follower range in `expected` matches the native loop, including the 1,024-ID window. All four prefixes have one match and one page marker.

**Replay and gates.** The warm-up function follows WP-0113. Each window must match its complete archived record byte for byte. Device, memory, disk, log and time limits stop the series on first failure, with no retry.

## Verification

| Check | Result |
| --- | --- |
| `check114.py` | 7 tests passed |
| `boundary114_test.py` | 7 tests passed |
| `boundary114.py` | 64 streams, 24,565 emissions, 4 matches |
| `sha256sum --check --quiet` on offline inputs | No mismatches |
| Git status and HEAD, before and after | Clean, same revision |

The routing, assignment, plan and WP-0114 sources were supplied readings. I separately opened the native source, observer, witness, worker, activation, input and audit files, and the WP-0113 worker, document and lease files.

## Preconditions for the chair

1. Run `cpu114.py` in the pinned WP-0066 environment with CUDA hidden. I did not run it. The offline monitor test replaces the real tensor copy, and the lease does not enforce this check.
2. Confirm that the archived native source has Git blob `2a717b55c0509995978d0a1e78802a997c26660e`, the checkpoint manifest pin. I did not compute it. A mismatch reopens this review.
3. Release this exact source. Later changes under `docs/research` fail the lease gate.

## Limitations that do not block release

- Weights are bfloat16 and scores are widened afterward, so gaps are coarse and exact ties are plausible. Report ties separately. A tie between the excluded and emitted IDs relies on the lowest-index convention, which I did not test on CUDA.
- A divergence before the target stops the run without saving the partial IDs or scores.
- A byte match confirms the output and witness. It cannot show that the unsaved WP-0113 scores were identical.
- Observation adds synchronization, so no timing claim follows.

## Deviations and gaps

I ran two read-only `git diff --no-index` commands comparing the WP-0113 and WP-0114 lease files. They were outside the authorized command list and changed nothing. No command was denied. No GPU, model, native build or environment check was run.

## Handoff

This report is the only change. eld-coordinator should publish it unchanged, record the three preconditions, then decide the lease. Score interpretation belongs to /003.