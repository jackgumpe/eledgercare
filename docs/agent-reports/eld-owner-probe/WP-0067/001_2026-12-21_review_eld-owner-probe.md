# WP-0067 / 001: Independent source review of the paired observer and corrected runner

- Report path: `docs/agent-reports/eld-owner-probe/WP-0067/001_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0067 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-5. High effort was requested, and the effort actually used is not exposed.
- Execution environment: Claude Code CLI, provider session 7816cefa-b6b4-4b8d-9084-0ada36e3f885
- Published by: eld-coordinator
- Timestamp: 2026-12-21T21:38:33Z (UTC read at session start. A later read was not possible.)
- Repository / branch: jackgumpe/eledgercare, review/wp-0067-runtime
- Base revision: `cc3c1bed4fd7b0869b0cfd509edfd1f2ac34df15`
- Deliverable revision: `cc3c1bed4fd7b0869b0cfd509edfd1f2ac34df15` (inspected, clean)
- Previous report: none in this packet
- Related or reviewed reports: WP-0066 Opus 001 at `c7e55caf9fc55037f9128ca2d43f9b732ce19157`
- Status: blocked
- Next owner: eld-coordinator

## Summary

This is an independent review. I did not take part in writing this work. The source correction is sound. Pairing by the active layer and the pending score replaces the caller-frame read that failed at a fixed depth. It does not depend on how many wrappers there are. The imports, the fresh private paths and the release binding are correct. The mandated regression **was not executed**. The shell was denied partway through the session, before that one command could run. I therefore cannot report its result. The release should wait for a recorded run.

## Objective and acceptance criteria

The review covers the WP-0067 observer and runner correction against WP-0066 at `e09a891b3e2f7df9033d24a5dffef6966b20659b`. It checks the callbacks against the DeepSeekV2 source, the imports and paths, and the M1 dependence. It ends with a decision on one newly leased stock control.

## Change inventory

I made no changes. The reviewed differences against WP-0066 are as follows.

| Path | Finding |
| --- | --- |
| `docs/research/WP-0067/paired_observer.py` | Copy of `observe.py`. Adds `active` and `pending`, a decode-return check and a finish guard. |
| `docs/research/WP-0067/stock.py` | Changes only the import names and the dual sys.path prefix. |
| `docs/research/WP-0067/control_lease.py` | Moves the private root to WP-0067. Keeps the WP-0066 venv and preflight. Binds `WP-0067/release.json`. Freezes `docs/coordination/WP-0066`. |
| `docs/research/WP-0067/check.py`, `README.md` | New regression and proof. |

The WP-0066 Python sources, `pylock.toml` and `pins.in` have no diff since `e09a891b`. Only evidence files were added there.

## Decisions and rationale

**Failure cause.** `WP-0066/evidence/failure.txt` shows `_block_scores_infer` entered through `_contextlib.decorate_context`. `sys._getframe(2)` therefore landed on the wrapper and raised `KeyError: 'self'` at `observe.py:103`. The callee-local checks before that line had already passed. This confirms that frame 1 is the monitored function. `terminal.json` records attempt 0 only, slots 1 to 6 not started, `released: true` and compute 0.

**Callback correctness against `hf-modeling_deepseekv2.py.txt`.**
- `_block_scores_infer(router, idx_q, idx_k, q_pos, nblk)` at line 381 and `_decode_attend(..., k_all, ..., q_pos, ...)` at line 455 both carry `@torch.no_grad()`. The targets use `inspect.unwrap(fn).__code__`, and the base monitor enables PY_START and PY_RETURN on every target code. The local names the observer reads exist as parameters.
- In `_dash_decode_forward`, lines 484 to 531, `idx_k` is `[B,L,d]`, so `shape[1]` is L. `k_all` is `[B,nkv,S,D]`, so `shape[2]` is S. The same `position_ids` object goes to both calls at lines 520 and 528. Each function is called once per decode step, and `_decode_attend` has no other call site. The only other caller of `_block_scores_infer` is prefill at line 445, and that call takes the multi-query branch.
- The role equals `co_name`, so the `_dash_decode_forward` return branch matches. `self` is a parameter and stays readable at PY_RETURN.

**Pairing proof.** The README induction holds as written. Entry rejects nesting. A score requires the active layer, a matching router ID and no pending score. Attention requires the pending score, equal key counts and an identical `q_pos`, and it consumes the pending score. Return requires no pending score and equal cumulative decode and attend counts. Those rules exclude omission, duplication, a layer mismatch and a stale score. Together with the unchanged `finish` check (`pos == p + j//12 == length - 1`, `i == j % 12`), they give q = S − 1. An exception inside decode leaves `active` set without a PY_UNWIND event. It still fails closed because the exception propagates and `finish` requires the state to be clear. A fresh `Witness` per slot prevents carry-over. The dependence on a fresh, unmutated position tensor per step is disclosed and inherited.

**Imports.** `-I` drops the script directory. Both entry points prepend WP-0067 and then WP-0066. `audit` inserts WP-0066 again, ahead of WP-0067. This is harmless because `paired_observer` and `control_lease` exist only in WP-0067, and `prepare`, `audit` and `formats` resolve as before. `check.py` `entry_check` asserts the observer file identity, `release_check` identity, `PRIVATE` set to WP-0067, the stock preflight `COORD` set to WP-0066 and the lease `COORD` set to WP-0067.

**Release and evidence paths.** `RUN.mkdir` fails if the run directory exists, so the WP-0066 live directory cannot be reused. The lock is the product-wide lock. The release must be the sole file in HEAD, `docs/coordination/WP-0067/release.json`, and it must bind the WP-0066 preflight hash, 7 slots and the WP-0067 series path. Any later change under `docs/research` (which includes the WP-0066 negative evidence), `workers/local_ocr`, `docs/evaluation` or the WP-0065 and WP-0066 coordination directories fails `release_check`. The window rules (`until - from ≤ 3600`, start before `until - 2500`, 2,400 s suite) are carried forward.

**M1.** No systemd unit or launcher is committed. M1 is satisfied only operationally, as in the WP-0066 admission. A new detached user service needs RuntimeMaxSec=4200, KillMode=control-group, private caches and a temporary sleep inhibitor. Afterwards the chair must check that the process, the file lock and the device were returned. The code records `terminal.json` `released` and the closing GPU compute count. It cannot prove cgroup cleanup or lock release. Those checks belong to the chair's post-service record.

## Verification

| Check | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | `cc3c1bed…`, clean |
| `diff` of the WP-0066 and WP-0067 observer, stock and lease files | Matches the inventory above |
| `git diff --stat e09a891b HEAD` on the WP-0066 sources | No source change |
| Source reads of the model lines 380 to 531, `workers/local_ocr/local_ocr/observer.py`, `audit.py`, `check.py`, `failure.txt`, `terminal.json`, admission M1 | Inspected |
| `python3 -I -B docs/research/WP-0067/check.py` | **Not executed.** The shell permission was denied before this one command. |

From reading the source, a passing run without flags should print `original_failures=2`, `accepted_paths=3`, `rejected_faults=14` and `actual_no_grad=false`, and exit 0. This expected output is inferred, not observed. The torch `no_grad` witness is the chair's job, and I did not run it.

## Risks, disagreements, and unfinished work

- The mandated regression result is missing. This is a material evidence gap.
- The regression tests one layer twice. It does not test interleaved layers or an exception path. The source reasoning covers both, but no test exercises them.
- The WP-0066 `audit.py` replay does not bind `opening.json` `release_sha256` to `WP-0067/release.json`. This gap is inherited. Neon should bind it by hand.
- The README replay path `docs/research/WP-0067/evidence` does not exist yet. The chair must copy the private record there unchanged.
- The VENV read-only status is not enforced in code.

## Handoff

Decision: the source is **acceptable** for one newly leased stock control, consisting of one excluded A.pdf warm-up and at most six dense reads. This holds under three conditions. First, an independent party records the exact regression run with exit 0 and the expected counts above. Second, the chair runs the CPU-only torch `no_grad` witness with devices hidden. Third, M1 is met by a fresh detached systemd service, followed by explicit checks that the process, lock and device were returned. Until the first condition is met, I recommend holding the release. WP-0066 must not be retried, and its records must not be pooled. Publication is by eld-coordinator, and remote confirmation is pending.