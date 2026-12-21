# WP-0066 / 001: Source and operational review of the native Linux stock runner

- Report path: `docs/agent-reports/eld-owner-probe/WP-0066/001_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0066 table row 1 at `e09a891b3e2f7df9033d24a5dffef6966b20659b`
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (claude-opus-5-5). Effort "high" was requested but the harness does not expose the effort actually used.
- Execution environment: Claude Code CLI with read-only shell. The provider session ID given at dispatch was 91762370-83a4-4f6c-a806-3621dc13abab.
- Published by: eld-coordinator (unchanged bytes)
- Timestamp: 2026-12-21T19:47:45Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0066-runtime, worktree eledgercare-worktrees/w066-claude
- Base revision: `e09a891b3e2f7df9033d24a5dffef6966b20659b`
- Deliverable revision: `e09a891b3e2f7df9033d24a5dffef6966b20659b` (inspected, clean)
- Previous report: WP-0065 / 002 (eld-owner-probe), which covered protocol assumptions only
- Related or reviewed reports: WP-0065 / 002 and its obligations
- Status: accepted, with conditions
- Next owner: eld-coordinator

## Summary

This is an independent non-author review. I did not write any of the WP-0066 code. **I accept the source** in docs/research/WP-0066/ for the single bounded live baseline. The acceptance depends on the separate gates still to come: preflight, an active lease, the live proof and the post-run review. It also depends on one operational condition, M1, which the release must meet. I found no material defect in validation, observation, clocks or the evidence chain. All seven WP-0065/002 implementation obligations are implemented. The offline check passed.

## Objective and acceptance criteria

The task was to review the actual Linux preparation, guards, worker, lease and audit sources against WP-0065/README.md, the assignment, the plan and the WP-0066/002 obligations. I also had to decide whether the source can proceed to the later admission gates. Treatment and optimization were out of scope.

## Change inventory

| Action | Exact path or external resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| None | none | Read-only review. No files, git state or external resources were changed. | none |

## Decisions and rationale

**WP-0065/002 obligations.** Each one maps to a check in the code.

1. **Positions.** `Witness._on_start` requires that `q_pos is position_ids` and that `k_all.shape[2] == S`. `finish()` requires `pos == P + j//12 == length - 1`. `validate` requires 12n checked positions.
2. **Loaded weights.** `weights()` checks the full set of parameter names against the index, allowing only for `position_ids`. It also checks the set of 60 router keys, including `head_cls`, and compares them bitwise. It runs again at the end of the suite.
3. **Rotary fallback.** The code requires `bail == 0`, and `coords` and `indexer` must each equal n+1 for every layer.
4. **Decode branch.** `decode` and `attend` must each equal n for all twelve layers.
5. **Page layout.** The actual `_uocr_pg` is captured when prefill returns. I confirmed in the pinned source (`hf-modeling_unlimitedocr.py.txt:512-517`) that decode only rebinds `mcum` and does not change `bmin`, `bmax` or `pp` in place. The layout is checked against blocks rebuilt from the prompt, and the prompt prefix must be exactly `[0, PAGE] + [IMAGE]*273`.
6. **Files and clocks.** `publish` writes an exclusive temp file, fsyncs it, uses `os.link` so an existing file is never overwritten, then fsyncs the directory. All processes use the shared `monotonic_ns` clock, plus `RUSAGE_THREAD` for thread CPU time. `snapshot` checks dev, inode, size, mtime and ctime.
7. **Kernel path.** `path_of` accepts a real Triton path as well as the fallback paths, and rejects mixed counts. The first scored slot is the comparator, and slot 1 is that slot because any invalid read stops the series.

**Hook assumptions checked against the pinned model sources.**
- The functions take the argument names and caller locals the hooks read. I checked `_block_scores_infer(router, idx_q, idx_k, q_pos, nblk)` and `_dash_indexer_rope(self, idx, router, ..., coords, ...)`. I also checked that `_dash_decode_forward` binds `S` and `position_ids` before both monitored calls.
- `_forward_triton` is called only from prefill (`hf-modeling_deepseekv2.py.txt:448`), so 12 attempts per read is the right expectation.
- If a witness `require` fails inside a hook, it raises an ordinary `RuntimeError`. Model code could in principle catch that. I found no handler around the monitored functions on the inference path. Even if one existed, the failed step would leave the counts or position totals inconsistent, so validation would still fail closed.

**Runtime binding.**
- `prepare` checks CPython 3.12.10 in isolated mode and that every installed distribution in the prefix exactly matches the lock's names and versions. It also binds the worker digest, the manifest, AST safety, the PDFium build, and the 300 dpi RGB digest of both PDFs.
- `stock.setup` checks CUDA 13.0, sm_120, BF16, one visible device, the UUID, and that the torch version equals the preflight value. It caps the allocator at 12 GiB.
- The environment forces local-only HF settings, private caches and HOME, and rejects `DASH_*` variables.

**Lease and supervision.**
- The device is checked before the lock is taken, again after the lock, and again in the child before CUDA starts. A foreign compute context at any of these points rejects the run.
- The run directory is created with `mkdir`, so an existing directory makes the attempt fail and an attempt path cannot be reused. `killpg` targets only the child's own new session.
- The deadlines (600 s startup, 360 s per slot including final verification, 2400 s for the suite) match the plan. The final record lists attempted, valid and not-started slots.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `python3 -I -B docs/research/WP-0066/check.py` from the repository root | Host CPython 3.12.3 (not 3.12.10), `e09a891b` | Exit 0. Output: `{"bad_records": 22, "mixed_kernel": 1, "clocks": 3, "series": 5, "paths": 2, "callback_frames": true, "tripwire": true, "device_calls": 0}` | stdout |
| `git status`, `git rev-parse HEAD`, `date -u` | worktree | Clean, HEAD `e09a891b…`, 2026-12-21T19:41:33Z | stdout |
| Source inspection | prepare, lease, stock, observe, audit, check, pylock, pins, worker.py, observer.py, verify_runtime.py, pinned `research/astra/sources/hf-*` | As described above | files |

**Not run, as instructed:** prepare, lease, stock and `audit.py` main. I made no device, Torch, network or install checks.

**Evidence gaps:**
- Two compound shell reads were denied. One combined AGENTS.md and CURRENT.md, so I saw only the start of AGENTS.md. The other was a `sed` read of the WP-0065/002 report, which I then read with the file tools instead. My first check.py invocation, which had `echo` appended, was also denied. The plain command then succeeded.
- The pinned `hf-*` source copies are assumed to match the model revision, which the live AST and module checks bind at runtime.
- check.py does not test `supervise`, `stop`, the no-overwrite behaviour of `publish`, or `replay`.

## Review map

- `docs/research/WP-0066/lease.py:143-307`: `release_check`, `device`, `deadline`, `stop` and `supervise`
- `stock.py:44-134`: timed phases, `raw`, `output` and `time` records, the slot loop and final verification
- `observe.py:43-143`: `Witness` hooks and `finish`
- `audit.py:28-151`: `publish`, `path_of`, `validate`, `summary` and `replay`
- `prepare.py:34-117`: model, runtime and raster binding

## Risks, disagreements, and unfinished work

### Material, a condition of this acceptance

**M1. The child can be orphaned if the supervisor dies.**
- What happens: `lease.py` handles KeyboardInterrupt through `finally`. But SIGTERM, SIGHUP or SIGKILL sent to the supervisor (for example from a tool-call timeout in the coordinator's harness) ends it without running `finally`.
- Why it matters: the child runs in its own session, still holds the inherited lock and the GPU, and runs up to seven calls with no suite deadline of its own. It checks `getppid` only once and checks slot time only after each call returns. No `terminal.json` is written, which breaks the plan's requirements of a "named terminal record, even on timeout" and enforced time guards.
- Effect on evidence: none. Without `terminal.json` the audit fails, so the record stays fail-closed.
- Condition: the release must record that `lease.py` runs where nothing can signal it before `until`. Examples are a harness timeout above about 45 minutes, or a detached session with suspend disabled. The chair must confirm that the process and GPU have returned even if the supervisor dies abnormally.
- Fixing it in code (signal handlers in the supervisor, plus `PR_SET_PDEATHSIG` or a per-slot `getppid` check in the child) would change the source and need re-review.

### Non-blocking risks

All of these fail closed, so they can block the run but cannot produce false evidence.
- If nvidia-smi reports `used_gpu_memory` as `[N/A]`, `int()` fails and the run stops.
- The warm-up `A.pdf` must also give exactly 273 image tokens. Otherwise slot 0 fails and the series is blocked before any scored read. The CPU preflight cannot detect this.
- The child repeats the check `time.time() < until-2500`. A run started near the edge of that window would fail at startup.
- `CLOCK_MONOTONIC` does not count time while the host is suspended.
- The lease window uses the wall clock, which can be stepped.

### Improvements, not required

- Record desktop graphics contexts from the separate nvidia-smi process listing. The plan asks to "distinguish desktop contexts", but at present only the free-memory figure reflects them.
- Check installed RECORD file hashes, not just versions, against the lock.
- Bind the base interpreter's stdlib by digest.
- Add offline negative tests for `replay`, `publish` collision and `stop`.
- `Witness.finish()` stacks about 12n scalar tensors inside Tᵢ. This is disclosed, but it adds observer cost to the timed interval.

## Handoff

**Next owner:** eld-coordinator.

**Before the lease:**
- Meet M1 operationally and record that in `release.json` or the preflight notes.
- Complete wheel staging and verify the installed closure.
- Run the CPU preflight.
- Check device ownership again.

The live proof and Neon's /002 outcome review stay separate gates.

| Item | Value |
| --- | --- |
| Branch | review/wp-0066-runtime |
| Report path | as above |
| Deliverable reviewed | `e09a891b3e2f7df9033d24a5dffef6966b20659b` |
| Publication | Pending by the chair, no remote confirmation from me |