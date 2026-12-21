# WP-0066 / 002: Independent outcome review of failed native Linux stock series

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0066/002_2026-12-21_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0066 row 2
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini Neon via Antigravity CLI (requested route gemini-4-neon-xhigh, requested effort xhigh, effort requested only)
- Execution environment: Antigravity CLI, read-only shell, provider session auto-assigned and recorded by chair on return
- Published by: eld-coordinator (unchanged bytes)
- Timestamp: 2026-12-21T21:32:29Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0066-replay`, `/home/eledgercare/dev/eledgercare-worktrees/w066-gemini`
- Base revision: `daee054b5c138bf10dd542a26618dc6be9fe6c91`
- Deliverable revision: `758f6fa4d9b96ff5005332dcb10415857f6b24c4` (clean HEAD)
- Previous report: WP-0065 / 003 (eld-math-reviewer)
- Related or reviewed reports: WP-0066 / 001 (`docs/agent-reports/eld-owner-probe/WP-0066/001_2026-12-21_review_eld-owner-probe.md`), WP-0065 / 004 (`docs/agent-reports/eld-coordinator/WP-0065/004_2026-12-21_verification_eld-coordinator.md`)
- Status: accepted (negative failed-series disposition only, no live baseline qualification or success)
- Next owner: eld-coordinator

## Summary

Independent non-author outcome review. I authored no WP-0066 source, release, or evidence. I **accept only the negative failed-series disposition** (`status: "worker failure"`) at `758f6fa4d9b96ff5005332dcb10415857f6b24c4`. Accepting this negative disposition is strictly distinct from live success. Native Linux stock OCR remains unqualified with zero valid readings, all six dense slots unstarted, and no repeatability, kernel-path, timing, parity, or accuracy claim. The abort came from an observer frame-depth defect on `@torch.no_grad()`-wrapped decode hooks in `observe.py`.

## Objective and acceptance criteria

Reconstruct attempts, timings, resource bounds, checkpoint return, failure cause, and evidence gaps from the frozen WP-0066 record against `docs/research/WP-0065/README.md` and `docs/coordination/WP-0066/{assignment,plan}.md`, with no code or design authorship.

## Change inventory

| Action | Path or resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| None | None | Read-only review. No repository or external changes. | None |

## Decisions and rationale

**Failed-series disposition and no claim confirmed.** Running `audit.py` on `docs/research/WP-0066/evidence` returned `ordered_ns: []`, `complete: false`, `repeatable: false`, `prefill: null`, `sha256: []`, and `status: "worker failure"`. Every repeatability, output-reference, kernel-path, timing, parity, and accuracy claim is withheld.

**All six scored dense slots unstarted.** `terminal.json` records `attempted: [0]`, `valid: []`, and `not_started: [1, 2, 3, 4, 5, 6]`. Only `start-0.json` (excluded warm-up `A.pdf`) exists. `audit.py` confirmed `start-1.json` through `start-6.json` are absent, and direct reads confirmed no `raw-0.json`, `output-0.json`, `time-0.json`, or `valid-0.json` exists.

**Recorded resource and checkpoint return confirmed.** `platform.json` matches `preflight.json` and `release.json` (Linux x86_64, CPython 3.12.10, Torch `2.13.0+cu130`, CUDA `13.0`, BF16, one RTX 5070 Ti `sm_120`, matching `uuid_sha256`). Model load took 9,172 ms (`ready_ns - opening.mono = 17.805` s, within 600 s) at 6,822,035,456 reserved bytes (within 12 GiB). All 15 `observations.json` rows are strictly monotonic, stay in `compute` 0 or 1, peak at 7,418 MiB owned, keep writable bytes at most 1,135,729 (within 8 GiB), and keep free disk at least 23,785,644,032 bytes (above 20 GiB). `loaded.json` and `verified.json` match on `modules: 10`, `parameters: 2818`, `state_entries: 2819`, and all 60 `dash_router` SHA-256 digests. `verified.json` (`mono: 201649522222573`) was written in `stock.py`'s `finally` block 29.40 ms before `failure.json` (`kind: "KeyError"`, `mono: 201649551621099`), confirming post-exception model, snapshot, module, and router checks passed. `terminal.json` records `released: true`, `returncode: 1`, `observations: 15`, `gpu.compute: 0`, `gpu.owned_mib: 0`, and `gpu.free_mib: 14843` (matching opening) after 29.178 s monotonic (29.134 s UTC, `1797888662.095648` to `1797888691.229475`, within the 2,400 s limit and lease `1797888658` to `1797892258`).

**Root cause and latent sibling defect.** `failure.txt` matches committed line numbers across `stock.py`, `worker.py`, `hf-modeling_unlimitedocr.py.txt`, `hf-modeling_deepseekv2.py.txt`, and `observe.py`. `observe.py:54` registers `inspect.unwrap(fn).__code__` for `ds._block_scores_infer` (`hf-modeling_deepseekv2.py.txt:380`) and `ds._decode_attend` (`:455`), both decorated with `@torch.no_grad()`. Prefill skipped caller inspection because `idx_q.shape[1] > 1`. On first decode (`modeling_unlimitedocr.py:1191` to `modeling_deepseekv2.py:520`), PyTorch's `decorate_context` (`_contextlib.py:124`) sat at `sys._getframe(2)` between the unwrapped callee (frame 1) and `_dash_decode_forward` (frame 3), so `sys._getframe(2).f_locals["self"]` at `observe.py:102-103` raised `KeyError: 'self'`. The identical lookup at `observe.py:106-107` for `_decode_attend` is a second latent defect. Offline `check.py:40-67` missed both because `callbacks()` tested an undecorated local `_decode_attend` and omitted `_block_scores_infer`.

## Verification

| Check or command | Environment | Actual result |
| --- | --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Worktree `758f6fa4` | Clean `review/wp-0066-replay`, HEAD matches dispatch |
| `tail -n 11 INDEX.md`, `date -u` | Worktree | Confirmed WP-0066 / 002 row, `2026-12-21T21:32:29Z` |
| `python3 -I -B docs/research/WP-0066/check.py` | Host Python 3 `-I -B` | Exit 0, `bad_records: 22`, `callback_frames: true`, `tripwire: true`, `device_calls: 0` |
| `python3 -I -B docs/research/WP-0066/audit.py` | Host Python 3 `-I -B` | Exit 0, `complete: false`, `repeatable: false`, `prefill: null`, `status: "worker failure"` |
| Native file reads | Worktree `758f6fa4` | Verified 9 evidence files, 60 router digests, timings, and traceback lines |

Not run: `prepare.py`, `lease.py`, `stock.py`, private 3.12.10 venv, Torch, hardware, or network checks.

## Review map

- `docs/research/WP-0066/observe.py:52-55,96-110`: unwrapped hooks, realized (`102-103`) and latent (`106-107`) frame defects
- `docs/research/WP-0066/check.py:40-67`: undecorated callback test
- `docs/research/WP-0066/audit.py:107-151`: replay and complete-only integrity/return checks (`138-151`)
- `docs/research/WP-0066/evidence/{opening,platform,loaded,start-0,verified,failure,observations,terminal}.json`, `failure.txt`
- `docs/coordination/WP-0066/{preflight,release}.json`, `research/astra/sources/hf-modeling_deepseekv2.py.txt:380,455,520,529`

## Risks, disagreements, and unfinished work

- **`audit.py` skips integrity and return checks on failed runs.** Lines 138-151 run only on `status == "complete"`, leaving `loaded.json`, `verified.json`, `observations.json`, and `terminal["released"]` checks to manual inspection here.
- **Private host state uninspected.** Private series files, raw `log`, `eledgercare-gpu.lock`, `eld-wp0066-native-01.service`, and live OS/GPU state lie outside the worktree, so M1 enforcement, host lock release, and `failure.txt` sanitization rest on committed records.
- **Unrecomputed file digests and host Python.** Raw SHA-256 digests of `preflight.json`, `release.json`, `pylock.toml`, and both PDFs were not recomputed under the exact-command limit (importing `prepare.py` checked `MODEL_MANIFEST_PATH`), and scripts ran on host `python3 -I -B`, not the private 3.12.10 venv.
- **Teardown gaps.** `terminal.json` omits post-exit disk space, and `observations[14]` (`201650553634650`) polled 1.002 s after `failure.json` while the exiting worker still held 7,418 MiB before GPU return at `201650910238532`.
- **Unmeasured baseline.** Linux prefill path (`prefill: null`), warm-up completion, and all six dense reads remain unmeasured.

## Handoff

**Next owner:** eld-coordinator. Record the negative failed-series disposition in WP-0066 / 003 with zero live claims. Any retry after changing `observe.py` requires a fresh freeze, independent source review, and a new release and sole lease.

- Branch: `review/wp-0066-replay`
- Report path: `docs/agent-reports/eld-math-reviewer/WP-0066/002_2026-12-21_review_eld-math-reviewer.md`
- Deliverable revision: `758f6fa4d9b96ff5005332dcb10415857f6b24c4`
- Publication receipt: inline return only, publication and remote confirmation pending by eld-coordinator
