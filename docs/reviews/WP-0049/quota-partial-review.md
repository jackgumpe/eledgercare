# WP-0049 Quota-Partial Candidate Readiness Review (`233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9`)

- **Reviewer:** `eld-rd-reviewer` (independent non-author & held-out custodian; Gemini 4 Neon, extra-high effort)
- **Reviewed candidate:** `233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9` (`review/inputs/quota-partial`, 12/12 files verified)
- **Delta vs first candidate (`3d4b119cb6386dc528f9001ebdcc7f4460c07e6f`):** **Only 2 files changed** (`gate.py`, `native.py`). All 10 other files (`cli.py`, `sidecar.py`, `depth.py`, `common.py`, `fixtures.py`, `scorer.py`, `protocol.json`, `README.md`, `commitments/fixtures.json`, `tests/test_cpu.py`) are byte-identical.
- **Outer supervision commit:** `93a48710b52be3ea2b0869d1893335f32167f32c` (immutable execution worktree `w049-native` at same commit; ordinary-user Q0 venv)
- **Native execution status:** **None.** All checks below are static or CPU-only (`CUDA_VISIBLE_DEVICES=-1`, `torch.cuda.is_initialized() == False`, zero access to `author/` scratch or sealed held-out pixels/truth).
- **Measured CPU artifact:** `docs/reviews/WP-0049/quota-partial-checks.json` (via `docs/reviews/WP-0049/verify_quota_partial_cpu.py`)

---

## 1. Distinct STOP / READY Table at Exact Commit `233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9`

| Lane / Phase | Exact Commit `233dec5d...` Decision | Exact Entry & Args (in `w049-native`) | Why STOP at `233dec5d...` | Minimum Exact Fix to Reach READY |
|---|---|---|---|---|
| **1. Dev Smoke (`smoke`, 2 passes max, diagnostic only, no held-out)** | **STOP** | `<Q0_VENV_PY> -B -s docs/research/WP-0049/cli.py plan smoke --attempt 1` then `launch smoke --attempt 1` | **Guaranteed crash in `Worker.load()` before pass 1:** `native.py:263` calls `sidecar.tensor_sha(torch, lm)` on `bfloat16` `lm_head.weight`; unchanged `sidecar.py:78` raises `TypeError: Got unsupported ScalarType BFloat16`. | **1-line fix in `sidecar.py:78`** (`.view(torch.uint8).numpy().tobytes()`). Once applied & CPU-verified, **`smoke` is READY immediately** — does **not** wait on `cli.py`, `depth.py`, `protocol.json`, or `predict`. |
| **2. Stock Qualification (`qualify-stock`, 9 passes)** | **STOP** | `... cli.py plan qualify-stock --attempt 1` then `launch qualify-stock --attempt 1` | **Same single 1-line crash** (`sidecar.py:78` called at `native.py:263` inside `Worker.load()`). | **Same 1-line fix in `sidecar.py:78`** (plus recommended 2-line determinism env preservation in `gate.py:212`, non-crashing). **READY independently** of depth/`cli.py`/`predict`. |
| **3. Ordinary Stock-Depth Fit (`fit`, 41 passes)** | **STOP** | `... cli.py plan fit --attempt 1` then `launch fit --attempt 1` (after live `qualify-stock` `G1–G4` pass) | **Same 1-line crash** (`sidecar.py:78` called at `native.py:263, 568, 583`) + live `qualify-stock` gate. **Gating note:** unchanged `cli.py` omits `plan["receipts"]`, making `native.recheck_receipts(w.plan)` (`native.py:537`) a no-op. | **Same 1-line fix in `sidecar.py:78`** + **coordinator externally verifies live `qualify-stock.json` (`G1–G4` all `true`)** before issuing the `fit` release. **READY independently** of depth/`predict`. |
| **4A. Pre-Fit Depth Qualification (`qualify-depth`, 10 passes)** | **STOP** | `... cli.py plan qualify-depth --attempt 1` then `launch qualify-depth --attempt 1` | `sidecar.py:78` crash + unchanged `depth.py` defects (`depth.py:224` vacuous `branch_equal_all`, `depth.py:149-150` stale `probe.last` on `length`, `depth.py:195-204` branch-1 logit finiteness & rollback provenance). | `sidecar.py:78` + `depth.py` fixes (`B5`, `D6` from `pre-run-review.md`). Independent of `fit`. |
| **4B. Post-Fit Depth Qualification (`qualify-fitted-depth`, 9 passes)** | **STOP** | Incomplete mid-edit (`cli.py` has no `--fit-receipt` flag) | **Hard broken mid-edit:** `native.py:530` $\to$ `fitted_ckpt()` (`native.py:465`) raises **`KeyError: 'receipts'`** on unchanged `cli.py`'s plan, plus `sidecar.py:78` & `depth.py` defects. | Complete `cli.py` `--fit-receipt` / `plan["receipts"]` plumbing + `sidecar.py:78` + `depth.py` fixes + frozen `fit.json`. |
| **4C. Held-Out Blind Inference (`predict`, ALL matrices incl. stock-only / frozen-only)** | **STOP** | Incomplete mid-edit (`cli.py` has no `--matrix` or receipt flags; hard-requires `--fitted`) | **Hard broken mid-edit:** `native.py:639` raises **`KeyError: 'matrix'`** and `native.py:465` raises **`KeyError: 'receipts'`** on unchanged `cli.py`'s plan; `cli.py:31` blocks `--fitted`-less calls; `native.py:134` `parity_summary` still accepts vacuous `n_selected == 0` (`repeat_interpretable: True`) and omits `one_entry_per_position`/`alias_restored_all`/`calls_identity`; plus `sidecar.py:78` & pre-`predict` reviewer `scorer.py` v1.1 reconciliation. | Complete `cli.py` `--matrix` + receipt-binding plumbing + `sidecar.py:78` + `cli.py:50` `fixtures-v2` label + (for depth matrices) `depth.py` + `native.py:134` non-vacuous parity + pre-`predict` reviewer scorer v1.1 sign-off. |

---

## 2. What `233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9` Genuinely Fixed (Verified Live on CPU)

Independent CPU testing (`verify_quota_partial_cpu.py`) against the real `Q0/venv/Scripts/python.exe` confirms that the author's partial edits to `gate.py` and `native.py` **cleanly resolved our prior BLOCKER-2 (Windows venv redirector WDDM ownership & worker identity)** and substantially strengthened stock qualification:

1. **Windows venv redirector ownership (`gate.py:51-110, 220-305`, `native.py:140-158, 659-665`):**
   - `gate.base_interpreter()` parses `Q0/venv/pyvenv.cfg` (`home`) and matches `docs/research/WP-0041/source.json["python_sha256"]` (`4d6f5f81...`) (`base_interpreter_sha256_matches_wp0041: true`).
   - Live launch through `Q0_VENV_PY` produced `popen_stub_pid = 12536` $\to$ `worker_pid = 23272` (`worker_ppid = 12536`, `worker_venv_relation = "launcher-parent"`).
   - `gate.snapshot_tree()` + `gate.classify()` admitted both `[12536, 23272]` into `owned` (`worker_pid_in_owned: true`) and excluded `C:\Windows\System32\conhost.exe` (`rejected_count: 1`, logged harmlessly in `receipt["observations"]` without aborting).
   - `gate.verify_worker_identity(ident, owned, interp)` returned **`(True, "ok")`**, matching exact `(pid, create_time, exe)` and verified owned `ppid` with zero PID-name approximation.
   - Negative controls all passed: foreign exe (`cmd.exe`) rejected, earlier `create_time` (recycled PID spoof) rejected, unowned `ppid` rejected (`neg_*_rejected: true`).
   - `gate.supervise()` now passes `owned=[o["pid"] for o in owned]` to `device_census()`, sums host RSS across all `owned` processes, and kills owned descendants in reverse order before `proc.kill()`.
2. **Stock `smoke`, EOS & `stock_gates` improvements (`native.py:49-80, 471-502`):**
   - `smoke` uses at most **2 passes** (1 cold stock decode on `T1-p0` + 1 teacher-forced replay `w.replay` checking `theta0_logits_equal` and observed `EOS`), verifies file sizes + non-weight hashes before load, and SHA-256-verifies both `.safetensors` weight shards immediately after via `w.verify_weights_after()`. Non-stop decode degrades cleanly (1 pass, no crash).
   - `stock_gates` now explicitly checks `ok_stop(ref)`, observed `w.eos == EOS_ID`, `target[-1] == eos`, `steps[-1][1] == eos`.
   - `gate.within_packet()` tracks cumulative passes and wall time across `RUNS/*` against `PACKET_CAPS = {passes: 120, wall_s: 14400}`.

---

## 3. Preserved 12/13 CPU Suite Failure & Real Gating Implications

Running `quota-partial`'s unmodified 13-test suite (`tests/test_cpu.py`, isolated temp fixtures, zero `author/` access) reproduced **12 passed / 1 failed**:
- **Exact failure:** `PlanAndGate.test_plan_digest_and_refusal_without_release` (`tests/test_cpu.py:361`), where unchanged `protocol.json` still lists the old 4-phase budget (`97` passes; `qualify-depth` `1800` s; `fit` `5400` s) whereas updated `gate.PHASES` has 6 phases (`smoke` 2/600 s, `qualify-stock` 9/1800 s, `qualify-depth` 10/1500 s, `fit` 41/4800 s, `qualify-fitted-depth` 9/1500 s, `predict` 37/3600 s).
- **Real gating implications:**
  1. **Packet ceilings are NOT breached:** `sum(passes) = 108 <= 120` and `sum(wall_s) = 13,800 s (3.83 h) <= 14,400 s (4.00 h)`, and `gate.within_packet()` reads `gate.PHASES` / `PACKET_CAPS` directly (not `protocol.json`). Thus this failure does **not** invalidate `smoke`, `qualify-stock`, or `fit` ceilings.
  2. **It IS a real signal of mid-edit incompleteness:** `cli.py`, `sidecar.py`, `depth.py`, and `protocol.json` were not updated yet, which is why `sidecar.py:78` still crashes all 6 phases and `qualify-fitted-depth`/`predict` crash with `KeyError` on `cli.py`'s plan. `protocol.json` should be updated alongside the next patch to restore 13/13 green (not required to validate the 1-line `smoke` fix itself if documented explicitly).

---

## 4. Outer Supervisor (`supervise.py`) vs Inner Gates (`gate.py` / `native.py`) & Required JSON Fields

Tracing the exact nested execution path in immutable `w049-native` at `233dec5d...`:

1. **Lock, Job Object, and VRAM/Disk caps:**
   - Outer `supervise.py` (`93a48710...`) holds `device_lock(UUID.lock)`, wraps `cli.py launch` in a Windows Job Object (`limits.job`, `KILL_ON_JOB_CLOSE | JOB_MEMORY`), and monitors VRAM (`>= 2048 MiB`), disk (`>= 2 GiB`), wall clock, and compute clients every 2 s via `job_member()`.
   - Inner `gate.py` (`233dec5d...`) takes **no device lock** (no deadlock) and spawns `cli.py _worker` **without job breakaway** (so outer `job_member()` covers both `cli.py launch` and `cli.py _worker`, already proven in `pre-run-checks.json`). Inner `gate.py` additionally enforces cumulative packet caps (`120` passes / `4 h`), per-phase output bytes (`64 MiB` smoke / `256 MiB` qual / `1 GiB` fit), host RSS (`15 GiB` across `owned`), and `nvidia-smi` census every 10 s on `owned`.
2. **Required JSON fields for inner `gate.admit()` (`gate.py:113-141, 185, 191, 250`):**
   - Must be committed at **`refs/heads/coordination/bootstrap:docs/coordination/WP-0049/device-release.json`** (single object, list, or `{"releases": [...]}`):
     - `owner`: `"eld-coordinator"`
     - `packet`: `"WP-0049"`
     - `uuid`: `"GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d"`
     - `phase`: exact phase name (e.g., `"smoke"`, `"qualify-stock"`, `"fit"`)
     - `plan_sha256`: exact 64-hex digest from `cli.py plan <phase> --attempt <N>` run in `w049-native`
     - `candidate`: git rev whose `docs/research/WP-0049` tree equals `HEAD` of `w049-native` (and `git status --porcelain -- docs/research/WP-0049` must be clean)
     - `lease_id`: non-empty string (checked by worker stdin handshake `native.py:662`)
     - `start_utc`, `end_utc`: ISO-8601 UTC timestamps enclosing the run
     - `observed_ownership`: `true`
     - `allowed_resident_pids`: JSON list of **integer** PIDs (not strings; `gate.py:191` subtracts `set[int]`)
     - `driver_version` (optional; if present, verified against `nvidia-smi`)
   - Note: `common.py:18-20` hardcodes `FIXTURES = ~/eLedgerCare-Speed/WP-0049/author/fixtures-v2` and `RUNS = ~/eLedgerCare-Speed/WP-0049/author/runs`; `out` (`RUNS/<phase>-<attempt:02d>`) must not already exist (`gate.py:228`).
3. **Minor non-crashing env / robustness notes:**
   - `gate.child_env()` (`gate.py:196-213`) preserves 11-entry `PATHEXT` cleanly, **but still drops** `CUBLAS_WORKSPACE_CONFIG=":4096:8"`, `OMP_NUM_THREADS="1"`, `MKL_NUM_THREADS="1"`, `OPENBLAS_NUM_THREADS="1"`, `TOKENIZERS_PARALLELISM="false"`, and `sys.base_prefix` on `PATH` set by outer `supervise.py`. Recommended 2-line addition in `gate.py:212` before `qualify-stock`/`fit` so determinism flags reach PyTorch/cuBLAS.
   - `gate.py:268` reads `worker-identity.json` immediately on `ident_file.exists()` without catching transient `JSONDecodeError` (very low probability for a ~1 KB single `write()`, worth guarding in the next pass).
   - `gate.py:266` appends `conhost.exe` into `receipt["observations"]` every 2 s (~500 KB over 4800 s, harmless).
   - Outer `supervise.py:117-128` still uses `resident_executables` name matching and `supervise.py:58` uses `""` for non-GPU `CUDA_VISIBLE_DEVICES` (prior review notes stand).

---

## 5. Smallest Exact Fix Path (Zero Unnecessary Holds)

- **To unblock `smoke` $\to$ `qualify-stock` $\to$ `fit` (independent of depth & `predict`):**
  1. **Mandatory (1 line, `docs/research/WP-0049/sidecar.py:78`):**
     ```python
     return hashlib.sha256(t.detach().to("cpu").contiguous().view(torch.uint8).numpy().tobytes()).hexdigest()
     ```
     *Deciding check:* CPU unit test hashing `torch.zeros((4, 4), dtype=torch.bfloat16)` and verifying a 64-hex digest that changes when one element changes.
  2. **Recommended alongside (2 lines, `gate.py:212`, non-blocking for `smoke`):** preserve `CUBLAS_WORKSPACE_CONFIG=":4096:8"`, `OMP/MKL/OPENBLAS_NUM_THREADS="1"`, `TOKENIZERS_PARALLELISM="false"` in `gate.child_env()`.
  3. **Optional hygiene (4 lines, `protocol.json`):** sync the 6-phase budget table (`108` passes, `13,800` s) so `tests/test_cpu.py` returns to `13/13`.
  4. **Coordinator external gate for `fit`:** until `cli.py` adds `plan["receipts"]`, verify live `qualify-stock.json` `G1–G4` all `true` before issuing the `fit` release.
- **Keep `qualify-depth`, `qualify-fitted-depth`, and `predict` at STOP** until `cli.py` (`--matrix` + receipt binding + `fixtures-v2` label), `depth.py` (non-vacuous `branch_equal_all`, truncated `length` fix, logit finiteness/rollback), `native.py:134` (`parity_summary`), and pre-`predict` reviewer `scorer.py` v1.1 reconciliation are completed and re-verified.
