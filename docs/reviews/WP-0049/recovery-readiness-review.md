# WP-0049 Independent Pre-Execution Review: Recovery Candidate (`cfc96f27`) and Coordinator Supervision (`73433c71`)

- **Role & model:** `eld-rd-reviewer` (independent non-author and held-out custodian; Gemini 4 Neon, extra-high effort).
- **Author recovery candidate:** `cfc96f2708319933650b8d706fca5f46c49d9408` (`docs/research/WP-0049` tree `03fbf11e38ef471aac60760420768cee4a45ba40`, verified clean in `w049-native` and byte-identical across all 15 files to `review/inputs/recovery-source/manifest.json`).
- **Frozen experimental r4 baseline:** `001e1aa32b1c4f53839359c95a403689a46dbecd` (`docs/research/WP-0049` tree `223e448a88ee32a8d4c634e64bd11313e35179d3`).
- **Coordinator supervision & interruption evidence:** `73433c7123ec682754ee537afc2451c8704b694f` (`review/inputs/recovery-supervision`, 10/10 manifest files + `private-issuer.py` SHA-256 `dd3750c1...`), plus private control-only origin receipts `interrupt-receipt.json` (`cc55af6e...`) and `interrupt-worker-identity.json` (`4c2b2061...`).
- **Prior reviewer checkpoints (immutable):** custody/scorer freeze `aa61ce8ab40c617306d8bf9fedb9813118218362`, r4 readiness & scoring path `ed4a4998e2cbc893ad8c29c5127399488bbc4f4a`, interruption operational assessment `b09df02d9368c1977a653bd22fb6c699378b8ad1`.
- **Independent CPU verification artifacts:** [verify_recovery_cpu.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/verify_recovery_cpu.py) and SAFE aggregate evidence [recovery-readiness-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/recovery-readiness-checks.json) (SHA-256 `7e8be3109172b0783df161482b0ca0e020242affc5ec3d68b3509c7dda4d2afd`; **all 4 verification groups PASS**: Group 1 source equivalence PASS, Group 2 coordinator/origin cross-checks PASS, Group 3 `34/34` `continuation.py` CPU controls PASS, Group 4 `11/11` `resident_identity.py`/`supervise.py` controls PASS).
- **Custody & blindness statement:** Zero held-out pixels, truths, predictions, statuses, finish reasons, or token counts were opened, inspected, or printed. All checks ran CPU-only (`CUDA_VISIBLE_DEVICES=-1`, `python -B -s`), with zero GPU/torch/model/`nvidia-smi` calls and zero writes to `author/` or `sealed/`.

---

## 1. Separate Readiness Verdicts

| Track / Phase | Verdict | Exact Ceiling | Gating Preconditions |
|---|---|---|---|
| **1. `predict-resume` (`attempt 1`, suffix `pos 6..35`)** | **READY FOR BOUNDED ORDINARY-USER LEASE** | `31` native passes (`1` fresh dev warmup + `30` remaining `H` cells); `3,390 s` wall; `256 MiB` output (`112/120` packet passes max) | Clean `w049-native` at `cfc96f27`; fresh ordinary-user device census; coordinator `device-release.json` + `leases/<label>.json` binding exact `phase="predict-resume"` and deterministic `plan_sha256`; immutable `predict-01/raw.jsonl` (`41,093 B`, `f2285969...`) and `prediction-interruption.json` (`69259582...`). |
| **2. `recheck` (`attempt 1`, 1st committed opaque page `hp_33b72c98812c`, label `RC`)** | **CONDITIONALLY READY — HELD UNTIL COMBINED 36-CELL ASSEMBLY & FREEZE** | `--scope all`: `7` passes / `600 s` (`119/120` if 0 retries); `--scope stock`: `3` passes / `600 s` (`115/120` if 0 retries, `117/120` if 1 interrupted retry) | Blocked until `predict-resume` finishes all 30 remaining cells, CPU-only `continuation.py assemble` writes `RESTORED.jsonl` (exclusive create, 36 cells exact), coordinator publishes a complete combined `freeze_predictions.py` receipt binding `RESTORED.jsonl`, and a separate fresh ordinary-user lease binds `phase="recheck"` and its `plan_sha256`. |
| **3. Blind scoring / opening (`sealed/`)** | **HELD (NOT RELEASED)** | CPU-only (post-freeze) | Requires complete combined byte freeze (+ `recheck` freeze if executed) AND a pre-opening reviewer multi-segment bridge for immutable `scorer_v1_1.py` (see NB-1 below; non-blocking for `predict-resume` and `recheck` execution). |

---

## 2. Exact Invocations, Plan Options, Data Bindings, and Public Proof Obligations

All device commands run in `C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-native` (at `cfc96f27`, clean tree) under an ordinary unelevated interactive Windows token (`integrity_rid=8192`, `elevated=false`, `effective_admin=false`) via the pinned Q0 venv launcher (`PY=C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe`, SHA-256 `0b471133...` -> base CPython `3.12.10` `4d6f5f81...`):

```text
R=C:\Users\jackg\eLedgerCare-Speed\WP-0049\author\runs
K=--prior-run %R%\predict-01 --interruption C:\Users\jackg\eLedgerCare-Speed\WP-0049\author\inputs\primary-interruption-metadata.json --interruption-sha256 6925958216ce4cc00bd707b672882e4b4b3bc43797acbd3bbe6e772c6c8599ee

1) Suffix continuation (31 passes, 3,390 s; up to 3 attempts total if externally interrupted):
   %PY% -B -s docs\research\WP-0049\continuation.py plan   predict-resume --attempt 1 %K%
   %PY% -B -s docs\research\WP-0049\continuation.py launch predict-resume --attempt 1 %K%
   (Retry only if attempt 1 is interrupted externally: --attempt 2 %K% --resume-run %R%\predict-resume-01)

2) Combined stream assembly (CPU-only, exclusive create, zero scoring/content inspection):
   %PY% -B -s docs\research\WP-0049\continuation.py assemble %K% --resume-run %R%\predict-resume-01 --out <private\restored-predict.jsonl>
   -> Coordinator freezes <private\restored-predict.jsonl> via freeze_predictions.py -> <combined-freeze.json>

3) First-page independent recheck (separate lease AFTER combined byte freeze; label RC, excluded from primary):
   %PY% -B -s docs\research\WP-0049\continuation.py plan   recheck --attempt 1 %K% --resume-run %R%\predict-resume-01 --restored <private\restored-predict.jsonl> --prior-freeze <combined-freeze.json> --page hp_33b72c98812c [--scope stock]
   %PY% -B -s docs\research\WP-0049\continuation.py launch recheck --attempt 1 %K% --resume-run %R%\predict-resume-01 --restored <private\restored-predict.jsonl> --prior-freeze <combined-freeze.json> --page hp_33b72c98812c [--scope stock]
```

**Data & inheritance requirements (all enforced fail-closed by `continuation.py` and `native.main`):**
- **Frozen blind inputs:** `pages_json_sha256` and all 6 opaque page SHA-256s (`hp_33b72c98812c` .. `hp_f3d196a16e28`) must exactly match `predict-01/plan.json`.
- **Immutable prior segment:** `predict-01/raw.jsonl` must remain byte-identical (`41,093` bytes, SHA-256 `f22859693c279ab80a5746a9200b5f590b6f7b7235f0ea5878d1b916bf5d7f69`), re-checked both at `plan` time and inside `_worker` (`predict_resume`) **before** `w.load()`.
- **Source-inherited receipts:** `stock_qual` + `fit_receipt` (from `c016e92c` tree `76ac5eaf`, frozen adapter `k=8` `e66457db...`) and `depth_qual` + `fitted_depth_qual` (`D0–D7` all `True`, from `r4` tree `223e448a`) are re-admitted via `receipts.inspect(..., current_tree=R4["tree"])` and asserted equal to `predict-01/plan.json["receipts"]`, then re-hashed by `receipts.recheck` inside `_worker`.
- **Public proof artifacts required before advancing stages:**
  1. For `predict-resume`: coordinator lease (`leases/<label>.json` with full resident 4-tuples + `device-release.json` binding `phase="predict-resume"`, `plan_sha256`, `cfc96f27`), outer `receipt.json` + flushed `telemetry.jsonl`, inner `supervisor.json`, `worker.json` (verifying 18-object preflight/postflight, 8 dynamic modules, `grad_enabled_params==0`), `worker-identity.json`, `call-starts.jsonl` (31 durable start events), `predict-resume.json` (structural only, zero outcome fields), and `raw.jsonl` digest/framing proof (no outcome text/statuses/token counts).
  2. Before `recheck`: `assemble` structural manifest (`41` lines = 2 segment headers + 7 original rows + 1 `wp49-event/1` + 31 resumed rows, `36` scheduled cells exact, `6` cross-process page|checkpoint pairs) + coordinator's combined `freeze_predictions.py` receipt committed before issuing the separate `recheck` lease.

---

## 3. Source Equivalence (`cfc96f27` vs `001e1aa3`) and Non-Replay Mechanics

Verified in Group 1 of [recovery-readiness-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/recovery-readiness-checks.json):
- **11/11 frozen experimental/reading files are byte-identical to `001e1aa3`:** `native.py`, `depth.py`, `sidecar.py`, `scorer.py`, `receipts.py`, `common.py`, `fixtures.py`, `cli.py`, `protocol.json`, `commitments/fixtures.json`, and `tests/test_cpu.py` match both `r4-author` SHA-256s and pinned `r4` git blob IDs (`C.source_compat()` returns `True` on all 13 checks).
- **Exact minimal `gate.py` delta (`+25` bytes, 2 lines):** adds only `ledger=None` to `supervise(phase, plan_obj, worker_argv, out, ledger=None)` and `ok, used = (ledger or within_packet)(plan_obj)`. Unchanged `gate.within_packet` continues to charge missing-receipt runs their full plan ceiling (`37` passes / `3,600 s`).
- **Additive entry & unchanged worker wrapper:** `continuation.py` registers `native.PHASE_FN.setdefault("predict-resume", predict_resume)` and dispatches both `predict-resume` and `recheck` through unchanged `native.main` (preserving `gate.admit`, supervisor handshake, environment checks, 18-object preflight/postflight weight hashing, and `worker.json`).
- **Strict non-replay & durable start log:** `predict-resume --attempt 1` schedules strictly `plan0["schedule"][6:36]` (`6` remaining `stock` cells on pages 4–6 + all `24` `duplicate`/`repeat` cells across pages 1–6; zero overlap with completed cells `0..5`). `install_start_log` appends and `flush+fsync`s a `wp49-call-start/1` record to `call-starts.jsonl` before each `Worker.call`, and `fsync`s `raw.jsonl` after each call, so any future interruption of a continuation run is charged by exact durably logged starts (with full `3,390 s` wall cap).

---

## 4. Budget Proof, Origin Evidence, and Fallback Preservation

All origin artifacts cross-checked in Group 2 (`interrupt-receipt.json` `cc55af6e...` == `interrupted-origin.json` == `returns/predict-01-r4.json`; `interrupt-worker-identity.json` `4c2b2061...` == `interrupted-origin.json`; unsanitized primary plan canonical SHA-256 `d32cd7fb...` == `prediction-interruption.json` == `primary-schedule.json` == `device-release.json` at `b41619db`; `pre-continuation-checks.json` confirming `41,093 B`, `7` complete newline-framed rows, `call_indices 1..7`, `6` exact primary prefix cells, `18/18` model objects and `3/3` runtime files unchanged at `cfe4c32b...`, `scoring_opened=false`).

Claim C's `6/6` static premises hold on `001e1aa3`/`cfc96f27` and all `5/5` injected source falsifiers (removed flush, removed bump, extra `_blind` loop, `import threading`, extra `w.call` in `predict`) fail closed. Because `Worker.call` bumps once before `infer` and writes+flushes before returning, `native._blind` is strictly sequential with no concurrency, and the Windows Job Object terminated every process of `predict-01`, the `7` flushed rows bound started passes by `<= 7 + 1 = 8` (charging call 8 conservatively as in-flight). The original r4 fallback (`37` passes / `3,600 s`) stays recorded beside every proven charge in `ledger_for`.

| Run / Stage | Plan Cap (passes / s) | Measured / Proven Basis | Proven Charge (passes / s) | Preserved r4 Fallback |
|---|---:|---|---:|---:|
| 6 finished dev runs (`smoke`, `qualify-stock`, `fit`, `smoke-depth`, `qualify-depth`, `qualify-fitted-depth`) | — | Coordinator ledger (`prior_active_seconds = 2353.4 s`) | `73` / `2,353.4 s` | `73` / `2,353.4 s` |
| `predict-01` (externally stopped, missing inner receipts) | `37` / `3,600 s` | `7` flushed rows + at most `1` in-flight (Claim C); outer elapsed `409.078 s` | `8` / `409.1 s` | `37` / `3,600.0 s` |
| **Subtotal before continuation** | | | **`81`** / `2,762.5 s` | **`110`** / `5,953.4 s` |
| `predict-resume-01` (`attempt 1`, `30` cells + warmup) | `31` / `3,390 s` | Planned ceiling (`31` passes, `3,390 s`) | `<= 31` / `<= 3,390.0 s` | `31` / `3,390.0 s` |
| **Cumulative max after `predict-resume-01`** | | | **`112 <= 120`** / `<= 6,152.5 s` | `141` *(blocks under r4 fallback)* |
| `recheck-01` (`hp_33b72c98812c`, `--scope all`, 0 retries) | `7` / `600 s` | Planned ceiling (6 arms + warmup) | **`119 <= 120`** / `<= 6,752.5 s` | `148` |
| `recheck-01` (`hp_33b72c98812c`, `--scope stock`, 0 retries) | `3` / `600 s` | Planned ceiling (2 stock arms + warmup) | **`115 <= 120`** / `<= 6,752.5 s` | `144` |
| *Boundary: 1 interrupted retry of `predict-resume`* | `j+2` + `31-j` | Exact limit: `73 + 8 + (j+2) + (31-j) = 114` | `--scope all`: `121 > 120` **(REFUSED)**; `--scope stock`: `117 <= 120` **(ALLOWED)** | — |

*(Wall-time headroom stays well inside `14,400 s` even if post-`c016` dev runs were charged full caps: `9,663.3 s <= 14,400 s`.)*

---

## 5. Mandatory Scientific & Epistemic Limitations

1. **Preserve two segment timings and both excluded warm-ups:** Segment 0 (`predict-01`, outer elapsed `409.078 s`, warmup #1 on `T2-p0`) and Segment 1 (`predict-resume-01`, inner + outer elapsed, fresh warmup #2 on `T2-p0`) must be reported separately and never collapsed into a single uninterrupted run timing.
2. **Explicit unknowns of killed Segment 0:** (a) whether call 8 (`hp_752e3ad81e68|theta0|stock`) started before termination (conservatively charged and logged via `wp49-event/1`), (b) Segment 0's per-process `cold_load_s`, and (c) Segment 0's per-process terminal/postflight weight checks (`worker.json`/`supervisor.json` absent; `pre-continuation-checks.json` verifies unchanged external Q0 files on disk afterward, not missing per-process terminal telemetry).
3. **Actual second process boundary (`6` cross-process pairs):** Segment 1 is an actual fresh second process with its own cold load and warm-up. For pages 1–3 (`hp_33b72c98812c`, `hp_4a960e5b7a45`, `hp_6f1914d59449`) under both `theta0-stock` and `fitted`, `stock` ran in Segment 0 while `duplicate` and `repeat` run in Segment 1; pages 4–6 run all 6 arms inside Segment 1. Because the genuine development cold-smoke run showed an open `239/242` (3-step) condition-dependent mismatch, **no claim of bitwise counterfactual equivalence across all pages is supported**; all parity and contrast tables must stratify by this process boundary (`pages 1–3` cross-process vs `pages 4–6` same-process).
4. **Bounded epistemic scope of 1-page `recheck`:** Running `recheck` on page 1 (`hp_33b72c98812c`, `label="RC"`, excluded from primary estimates) verifies **only what it reproduces on page 1** (testing fresh-process repeatability of Segment 0's `stock` decode and, under `--scope all`, separating process-boundary vs controller effects on page 1). It does not prove process-independence or counterfactual equivalence for pages 2–6.

---

## 6. Coordinator Resident Identity & Outer Supervision Review (`73433c71`)

Verified in Groups 2 and 4 of [recovery-readiness-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/recovery-readiness-checks.json):
- **Write-before-enforce fix confirmed (`supervise.py` diff vs `r4-coord`):** `telemetry.write(json.dumps(reading)+"\n")` (`L144`) and `telemetry.flush()` (`L145`) now execute strictly **before** the `same_resident` / `job_member` enforcement loop (`L146–158`). Both the `except OSError` path and the non-job-member path persist `report["offending_sample"]` and `report["unadmitted_context"]` into `receipt.json` before raising and terminating the Windows Job Object.
- **Stronger 4-tuple resident identity (`resident_identity.py` + `private-issuer.py`):** Loads `psutil 7.1.3` strictly from pinned `Q0/venv/Lib/site-packages` (origin asserted; 4/4 on-disk files match `resident-census-controls.json` SHA-256s). `private-issuer.py` (`L50–51`) requires non-null `full_image_path_sha256` and `created` for every resident desktop client at lease issuance. `supervise.py` enforces `same_resident` (`pid`, case-folded `exe`, exact `created`, exact normalized `full_image_path_sha256`) both pre-launch (`L135`) and during polling (`L147`), failing closed on any missing or mismatched field.
- **Independent CPU controls (`11/11` PASS, non-intrusive):** Tested `path_digest` normalization (case, slashes, `\\?\` prefix, relative/empty -> `None`) and `observe` + `same_resident` on the reviewer's own Python process: exact match and case-folded exe pass; changed PID, changed exe, `+0.001 s` `created` shift (PID reuse), changed `full_image_path_sha256`, `None` `created`/`full_image_path_sha256`, `None` `expected`, and missing expected keys all return `False`. Matches `resident-census-controls.json` (`25/25` ordinary-user desktop WDDM rows matched submitter PID/path-SHA/creation time under unelevated token).
- **Later `msedgewebview2.exe` PID cannot identify the offender (`device-stop-followup.json`):** `stopped_at` is `2026-12-04T13:36:05.254703Z` (`2.153 s` after `last_retained_sampling_utc` `13:36:03.101900Z`), `contemporaneous_offender` is `null`, and `later_census` `msedgewebview2.exe` PID `25424` was created at `13:36:07.9880489Z` (**`+2.733 s` after the stopped job ended**). It is mathematically ruled out as the contemporaneous trigger; the triggering process remains unknown.

---

## 7. Non-Blocking Audit Findings (No Blocker to `predict-resume` / `recheck` Execution)

1. **NB-1 — Future blind scoring gate (reviewer-owned; non-blocking for execution):** Probed our frozen reviewer wrapper [score_heldout_path_r4.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/score_heldout_path_r4.py) / `scorer_v1_1.py` in isolation on a synthetic `predict-resume` row: unchanged `scorer_v1_1.adapt_or_validate_record` maps `phase="predict-resume"` to `"dev_parity"` instead of `"heldout"`, and `score_heldout_path_r4.py` expects a single `worker.json` rather than `wp49-segment/1` + `wp49-event/1` multi-segment streams. *Minimal fix (reviewer-side, pre-scoring only):* keep `scorer_v1_1.py` and `score_heldout_path_r4.py` immutable; freeze a thin additive multi-segment scoring adapter before any blind opening is authorized (verifying both segments + Segment 0 external 18-object hash + Segment 1 `worker.json`, mapping `predict-resume` `H` rows cleanly to `"heldout"`, and emitting both pooled and process-boundary-stratified contrasts). Author's `cli.py score` already handles `RESTORED.jsonl` (`36/36` cells exact, zero missing/duplicated rows).
2. **NB-2 — Outer supervisor diagnostic edge cases (`supervise.py:45, 154, 157`; non-blocking for soundness):** (a) `L45` applies `if len(row)==2` to `contexts` but not `identities` (fails closed on malformed CSV); (b) `L154,157` passes basename `name` from `reading["contexts"]` rather than full NVML path `row[1]` to `observe(pid, name, details=True)`, so if `psutil.Process(pid).exe()` raises `AccessDenied`/`NoSuchProcess`, `report["unadmitted_context"]["full_image_path_sha256"]` falls back to `None` — enforcement itself already used NVML's full path in `reading["identities"][pid]`, which IS preserved inside `report["offending_sample"]`. Optional 2-line diagnostic hardening if `supervise.py` is later touched.
3. **NB-3 — Minor `continuation.py` boundary checks (non-blocking):** (a) `prove_initial` (`L213–228`) verifies structural keys, framing, and stream SHA-256 (`f2285969...`) and treats `worker-identity.json` as optional rather than checking per-row `image_sha256`/`checkpoint_sha256`/`raw_text_sha256`/`token_ids_sha256` (covered by immutable bytes, `interrupted-origin.json` `4c2b2061...`, and post-freeze scoring checks); (b) `prove_resume` (`L279`) raises `IndexError` instead of `ContinuationError` if a forged `call-starts.jsonl` has `len(starts) == cap["passes"] + 1` at `cells == len(sched)` (still fails closed; unreachable under `native._blind`); (c) `lease_binding`/`object_id` (`L183,193`) raise `CalledProcessError` rather than `ContinuationError` on absent git objects (still fails closed).
