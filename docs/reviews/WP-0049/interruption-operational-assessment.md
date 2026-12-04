# WP-0049 Independent Operational Assessment: Interrupted Primary Bound (`<= 8` Passes), Suffix-Only Resume & Supervisor Diagnostics

- **Role / Reviewer:** `eld-rd-reviewer` (independent non-author & held-out custodian)
- **Model / Session Disclosure:** Gemini 4 Neon (extra-high effort), continuous session (`review/wp-0049-fit-depth`)
- **Date (UTC):** 2026-12-04
- **Blindness & Scope:** **HALTED before any blind scoring or opening.** Zero held-out pixels, predictions, statuses, lengths, or truths were accessed (`scoring_opened = false`). Audited solely from non-outcome metadata (`primary-interruption-metadata.json`), bound r4 source (`001e1aa3...`), coordinator `supervise.py`, `docs/research/WP-0043/limits.py`, and own synthetic CPU fixtures ([`verify_interruption_bounds_cpu.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/verify_interruption_bounds_cpu.py), SHA `f86c1445...`, `6/6` PASS). No GPU run, no release issued by reviewer, no author code copied, no change to exclusivity, scientific claim, or scorer.

---

## 1. Executive Conclusions

1. **Conservative `7 + 1 = 8` pass ceiling is mathematically proved (conditional on exact preconditions below):** Under pinned `001e1aa3...` (`native.py`), Windows Job `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (`0x2000`, no breakaway), and post-kill frozen `predict-01/raw.jsonl` (`f2285969...`, `41,093 B`, `7` complete JSONL lines, `call_index = 1..7`), the interrupted run executed at least `7` and **at most `8` page passes** (`7` flushed + at most `1` interrupted in-flight call) and `409.078 s` outer elapsed wall. The legacy missing-inner-receipt full-cap charge (`37` passes / `3,600 s`) must remain recorded separately in the audit ledger for transparency.
2. **Suffix-only resume (`31` passes: `1` warmup + `pos 6..35`) preserves rowwise blindness and packet caps (`120` passes / `4 h`), conditional on independent source review of the author's frozen continuation and strict fail-closed gates:**
   - **Budget:** `73` prior finished + `8` bounded interrupted + `31` suffix (`blind_wall = 3,390 s`) = **`112 / 120` passes** (`8` passes remaining → accommodates post-freeze `recheck` `scope=all` `7` passes at **`119 / 120`**, or `scope=stock` `3` passes at **`115 / 120`**; worst-case active wall stays well below `14,400 s` / `4 h`). By contrast, the old `37`-pass charge yields `73 + 37 = 110` (`110 + 31 = 141 > 120`), and a full `37`-pass restart (`73 + 8 + 37 = 118`) discards/duplicates `pos 0..5` and cannot even fund `recheck --scope stock` (`3` passes).
   - **Pairing symmetry & blindness:** `pos 0..5` completed exact within-run `stock` pairs `(theta0-stock, fitted)` on Pages 1–3 (`hp_33b72c98812c`, `hp_4a960e5b7a45`, `hp_6f1914d59449`); `pos 6..11` completes exact within-run `stock` pairs on Pages 4–6; `pos 12..35` runs all `24` depth cells (`duplicate` & `repeat`) within Run 2. Thus **`Delta_train_stock` is 100% within-run paired on all 6 pages** and **`Delta_rep_*` (`duplicate` vs `repeat`) is 100% within-run paired inside Run 2 on all 6 pages**. Only `stock` (Run 1) vs `duplicate` (Run 2) parity on Pages 1–3 crosses the process boundary (disclosed explicitly per `comparisons.md` line 9, and Page 1 `hp_33b72c98812c` is further tested independently by `recheck`).
3. **Supervisor diagnostics (`supervise.py`):** Retain the offending `nvidia-smi` census sample and read-only PID/exe/ppid/create_time forensic metadata into `telemetry.jsonl` (flushed) AND `receipt.json` **before** raising, bind the new lease to freshly rechecked exact `(pid, full_exe, create_time)` resident membership without relaxing exclusivity, and preserve `predict-01`'s contemporaneous offending cause as **unestablished**.

---

## 2. Source-Grounded Derivation of the `K + 1 = 8` Interrupted Pass Bound

Inspecting exact bound source `001e1aa3...` (`native.py`), `supervise.py`, and `docs/research/WP-0043/limits.py`:

1. **Single sequential pass loop (`native.py:356-436, 673-697`):** `predict(w)` calls only `receipts.recheck`, `w.load()`, `load_pages`, and `_blind(w, pages, sched, "H")`. It never calls `tf_pass`, never spawns worker threads/subprocesses, and invokes `model.infer` strictly once per `w.call(...)` on a single thread (`arm == "stock"` for `pos 0..11`, so no `FinalBlockController` is installed).
2. **Synchronous flush barrier before loop advance (`native.py:372, 398, 432-433`):** Every `w.call(...)` executes in strict order:
   - `self.bump()` (`self.passes += 1`),
   - `model.infer(...)` (wrapped by `torch.cuda.synchronize()` before and after; exceptions inside `infer` are caught at `L410`, record `status="error"`, and still proceed to `L432`),
   - `self.rows.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")` + `self.rows.flush()` (opened `"x"`, flushing Python's userspace `BufferedWriter` via Windows `WriteFile` into the OS kernel page cache **before** `w.call` returns).
   - Only after `w.call(c)` returns can `_blind` invoke `w.call(c + 1)`.
3. **Atomic Windows Job termination (`supervise.py:130-146`, `limits.py:96-105`):** `supervise.py` spawns `cli.py launch` with `CREATE_SUSPENDED` (`4`), assigns it to a Windows Job Object configured with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (`0x2000`) and without `JOB_OBJECT_LIMIT_BREAKAWAY_OK`, and resumes it. When `supervise.py:137` raised at `outer_elapsed_s = 409.078 s`, exiting `with job(...)` closed the handle and terminated the entire process tree synchronously while the Windows OS stayed alive (preserving all flushed `WriteFile` bytes in kernel cache; `os.fsync` is unnecessary absent power loss/OS crash).
4. **Inductive bound:** To start call `c = K + 2 = 9`, call `c = 8` must already have completed `L432-433` (`write + flush`), which would place `>= 8` complete lines in the append-only `"x"` file `raw.jsonl`. Observing exactly `K = 7` complete valid JSONL lines (`call_index = 1..7`, trailing `\n`, zero partial bytes) after Job termination therefore proves `7 <= N_started <= K + 1 = 8`, i.e., **7 completed flushed passes plus at most 1 interrupted in-flight pass** (call 8, killed before `L432` flushed).

### Budget Accounting Comparison (Cumulative Cap: `120` Passes, `14,400 s` / `4.00 h`)

| Accounting Basis | Prior Finished | `predict-01` Charge | Suffix Resume (`1` W + `30` cells) | Subtotal Primary | Post-Freeze `recheck` (`all` 7 / `stock` 3) | Total vs `120` Cap |
|---|---:|---:|---:|---:|---:|---|
| **Old missing-receipt rule (preserved separately)** | `73` | `37` (`3,600 s`) | `31` (`3,390 s`) | `141` (**exceeds**) | — | **FAILS (`141 > 120`)** |
| **Proven `K + 1` interrupted ceiling + suffix resume** | `73` | **`8`** (`409.08 s`) | **`31`** (`3,390 s`) | **`112`** | `7` / `3` (`600 s`) | **`119/120`** (`all`) / **`115/120`** (`stock`) |
| Proven `K + 1` ceiling + full 37-pass restart (rejected) | `73` | `8` (`409.08 s`) | `37` (`3,600 s`) | `118` | `2` left (blocks `recheck`) | Discards/duplicates `pos 0..5` |

---

## 3. Precise Preconditions, Fail-Closed Counterexamples & Provenance / Timing Controls

Admitting the `<= 8` bound and suffix-only resume requires **ALL** preconditions below (any violation fails closed to the `37`-pass charge and blocks resume; verified on own synthetic CPU fixtures in `verify_interruption_bounds_cpu.py`):

### A. Preconditions
1. **Pinned source & atomic kill:** `predict-01` ran strictly on `001e1aa3...` (`supervise.py` pins matched); `predict-01/plan.json` digest == `d32cd7fb...`; outer `supervise.py` `receipt.json` shows `launched=true`, `exit != 0`, Job closed at `end_utc = 2026-12-04T13:36:05.254703+00:00` strictly **before** `freeze_predictions.py` ran (`81a622e8...`); no `worker.json` or inner `supervisor.json` exists in `predict-01/`.
2. **Prefix stream integrity (blind, zero outcome inspection):** `predict-01/raw.jsonl` (`f2285969...`, `41,093 B`) ends in `\n`, parses into exactly `7` JSON dicts (`0` partial/unparseable lines), has strictly contiguous `call_index = 1..7`, matches `[warmup(T2-p0)] + sched[0:6]` on `(page_id, checkpoint, arm, schedule_position, warm, label, image_sha256, checkpoint_sha256)`, and every non-null `raw_text_sha256` / `token_ids_sha256` matches stored bytes.
3. **Stock identity & 18-object base-weight sandwich provenance:** Because hard-kill prevented `predict-01/worker.json` from writing `postflight()`, Run 1's `theta0-stock` base provenance is established by **all three** of: (i) `predict-01/worker-identity.json` (written at `native.py:741` before load, confirming interpreter/env), (ii) Run 1's `w.preflight(weights=True)` (`L754`) which necessarily SHA-256-verified all 18 base objects before `raw.jsonl` line 1 could be written, and (iii) Run 2's `w.preflight(weights=True)` (full 18-object SHA-256 re-verification after Run 1 ended and before Run 2 loads) + Run 2's `w.postflight()` (18 unchanged after Run 2) — sandwiching Run 1 between two full 18-object SHA-256 hashes!
4. **Separate replica / isolated continuation & joint freeze:** Suffix runs in a **new** run directory (`predict-resume-01` / `predict-02`) — NEVER modifying `predict-01/raw.jsonl`. The continuation plan binds `d32cd7fb...`, `f2285969...`, `41,093 B`, freeze commit `81a622e8...`, exact `pages.json` + 6 PNG hashes, frozen `e66457db...`, all 4 prior qualification receipts, and strictly executes `1` excluded warmup (`T2-p0`) + `sched[6:36]` (`schedule_position = 6..35`, `31` passes, `3,390 s` cap). Independent reviewer must review the author's frozen continuation source **before** any GPU lease is issued. Independent blind scoring opens **only after** a verified **joint freeze** proves `{0..5} ⊔ {6..35} = {0..35}` (zero duplicates, zero missing rows, unchanged `f2285969...`).

### B. Fail-Closed Counterexamples (All Verified in `verify_interruption_bounds_cpu.py`)
- **CE1 (Partial/truncated trailing line):** Any trailing bytes without `\n` or unparseable JSON on line 8 → **FAIL CLOSED** (cannot admit clean 7-row prefix).
- **CE2 (Prefix/index/digest corruption):** Any `call_index` gap (e.g., `1,2,3,5,...` proving hidden call 4), schedule tuple mismatch, or `raw_text_sha256`/`token_ids_sha256` mismatch → **FAIL CLOSED**.
- **CE3 (Hidden/unlogged extra model calls):** Any unpinned or modified source lacking the single-thread `call` + synchronous `flush()` invariant → **FAIL CLOSED** (revert to full `37`-pass charge).
- **CE4 (Repeated pending call / duplicate counting):** Suffix starting at `pos <= 5` (re-executing any completed row) or overlapping `(page_id, checkpoint, arm)` in joint union → **FAIL CLOSED** (`duplicate` error; original 6 outcomes stay immutable and counted once).
- **CE5 (Premature freeze / unclosed Job):** Freeze timestamp before `outer_end_utc` or unconfirmed Windows Job close → **FAIL CLOSED**.
- **CE6 (Broken 18-object sandwich):** Missing `predict-01/worker-identity.json` or failed/missing Run-2 18-object preflight/postflight → **FAIL CLOSED** on `theta0-stock` base provenance.
- **CE7 (Timing censoring & unknown cause):**
  - Run 1 `cold_load_s` is censored (unavailable due to missing `worker.json`); record `null` honestly.
  - Interrupted call 8's wall time is right-censored at `409.078 s` (accounted in packet wall time, excluded from per-page warm timing distributions).
  - Both Run-1 and Run-2 warm-ups (`T2-p0`) are excluded from per-page warm timings and reported separately; per-page timing tables must tag `segment = prefix_run1 | suffix_run2`.
  - Unknown contemporaneous offending PID cannot be deduced from any later `nvidia-smi` census (`cause: unestablished`).

---

## 4. Advice on `supervise.py` & Next Strictly Observed Lease (Exclusivity Preserved)

In `r4-coord/docs/coordination/WP-0049/supervise.py:134-138`, `if not job_member(int(pid), handle): raise RuntimeError("other compute client encountered")` executes **before** `telemetry.write(json.dumps(reading) + "\n")` and discards `reading`.

1. **Retain the offending sample BEFORE raising (zero relaxation of exclusivity):**
   - Write and flush `reading` to `telemetry.jsonl` **before** checking `job_member`, timeouts, or memory/disk floors.
   - Before raising on any non-job `extra` PID, capture a best-effort read-only forensic record (`pid`, `nvidia-smi` `process_name`, and if still alive: full `exe` path, `ppid`, `parent_exe`, `create_time`, `session_id` — no secret cmdline dumping), save both `offending_sample` and `offending_clients` into `receipt.json`, and include the offending PID + basename in the `RuntimeError` message. Keep `device_lock`, `job_member`, and immediate Job termination strictly unchanged.
2. **Freshly rechecked exact resident membership on the new lease:**
   - Re-sample `nvidia-smi` immediately before publishing the continuation lease and bind each permitted resident desktop WDDM client by exact **`(pid, full_exe, create_time)`** (never bare process name alone, guarding against Windows PID reuse). Minimizing active desktop GPU apps (browsers/WebView2/VS/Steam) during the lease lowers transient renderer spawns without relaxing exclusivity.
3. **Traceability:**
   - Commit any `supervise.py` fix cleanly under a new coordinator revision and bind its exact `supervisor_tree` hash in the new lease. Leave `predict-01`'s `receipt.json`, `telemetry.jsonl`, `raw.jsonl`, freeze commit `81a622e8...`, and `cause: unestablished` strictly immutable.
   - Keep both the old `37`-pass missing-receipt accounting AND the bounded `8`-pass interruption accounting explicitly recorded in the packet ledger so no audit trail is obscured.
