# WP-0062 / 002: Independent Offline Counter-Durability Recovery

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0062/002_2026-12-11_review_eld-math-reviewer.md`
- Sequence reservation: [INDEX.md](https://github.com/jackgumpe/eledgercare/blob/9e091af8a58554e5f386d275cf5c59a757611791/INDEX.md#L1982-L1987) (`WP-0062 / 002`)
- Category: review
- Author / agent ID: `eld-math-reviewer`
- Actual model / effort: Gemini 4 Neon, requested `xhigh` (backend checkpoint not exposed); conversation `0c581e00-fe3a-4924-8603-fd9d3abb70c2`
- Execution environment: CLI, Windows AMD64, Python 3.12.10
- Timestamp: 2026-12-11T00:38:31Z
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0062-recovery` (worktree `w062-gemini`)
- Base revision: `7e3439f878718d8c4043d23adac88da93ea9162c` (reservation commit `9e091af8a58554e5f386d275cf5c59a757611791`; reservation parent `6f28b71ac071a51737c973cffefe7d2fe1f83ef8`)
- Deliverable revision: uncommitted local worktree files (no commits or ledger edits per assignment); inspected pins: candidate `be3f38d7de156936687956fd7c36f544bc4359bd`, release `8c97f5a0c0efc6f9e947745cf034224c99a77906`, sealed criteria `7e3439f878718d8c4043d23adac88da93ea9162c`
- Previous report: none in WP-0062
- Related or reviewed reports: sealed [criteria.md](../../../research/WP-0062/gemini/criteria.md) (`7e3439f878718d8c4043d23adac88da93ea9162c`); `eld-owner-probe` `/001` (separate source/runtime review)
- Status: ready-for-review
- Next owner: `eld-coordinator`

## Summary

Independent offline recovery of the shared byte-identical flushed journal copies (`normal/` and `timeout/`, zero ETLs opened or requested) passes under the sealed decision rule in [criteria.md](../../../research/WP-0062/gemini/criteria.md):

- **Counter durability verdict:** **`DURABLE_PASS`** (both arms independently `DURABLE_PASS`)
- **Cleanup verdict:** **`CLEANUP_PASS`** (both arms independently `CLEANUP_PASS`)
- **Practical scope:** Proves bit-for-bit disk survival and verified readback of all pre-export loss-counter records (`EventsLost`, `LogBuffersLost`, `RealTimeBuffersLost`, plus `BuffersWritten`) for both owned memory-mode collectors (`WPR System Collector`, `ELD060Markers`) across both a normal WPR stop and a real caller-timeout with exporter termination and explicit `wpr -cancel`. Does **not** prove terminal loss counts at session teardown, export/merge completeness, absence of memory-mode circular overwrite, or power-loss hardware cache durability.

All machine-recovered numbers are saved in [recovery.json](../../../research/WP-0062/gemini/recovery.json) produced by [recover.py](../../../research/WP-0062/gemini/recover.py).

## Objective and acceptance criteria

Apply the sealed independent rules ([criteria.md](../../../research/WP-0062/gemini/criteria.md), SHA-256 `8a5e2b5efcdf4e927a1a3c341edbec19fe5da0d9b95b0c59312a295fc9e55b25`, unchanged) to recover both serialized arms from disk, verify native x64 `EVENT_TRACE_PROPERTIES` DWORD order, original SHA-256 receipts, session identity, CRC fixed-work units, all visible loggers (original vs transient roles), exact QPC temporal bounds (ticks and ms), known-through vs write time, post-spawn observation/artifact relationship, finite DWORD range vs timing bounds, cleanup, and residual unknowns.

## Change inventory

| Action | Exact path | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Unchanged (sealed prior turn) | `docs/research/WP-0062/gemini/criteria.md` | Sealed independent decision rule (`7e3439f878718d8c4043d23adac88da93ea9162c`, 13,938 B) | Sealed verdicts, temporal & numeric rules |
| Added (uncommitted) | `docs/research/WP-0062/gemini/recover.py` | Independent offline decoder & verifier (zero chair-code imports, zero ETL reads) | `verify_native_layout`, `decode_dwords`, `verify_worker`, `analyze_arm` |
| Added (uncommitted) | `docs/research/WP-0062/gemini/recovery.json` | Full machine-readable recovery output (portable relative paths only) | `native_layout`, `cross_arm_checks`, `overall_verdict`, `arms.normal`, `arms.timeout` |
| Added (uncommitted) | `docs/agent-reports/eld-math-reviewer/WP-0062/002_2026-12-11_review_eld-math-reviewer.md` | Canonical independent recovery report | This document |

No commits, no ledger edits, no WPR/worker execution, no ETL reads, and no timing comparisons.

## Independent findings

### 1. Native DWORD layout, receipts, identity, and CRC work

- **Native layout (`verify_native_layout`):** Independent `ctypes` definition matching Windows SDK `wmistr.h`/`evntrace.h` (AMD64) confirms `sizeof(WNODE_HEADER) = 48`, `sizeof(EVENT_TRACE_PROPERTIES) = 120`, and consecutive 4-byte little-endian `ULONG` offsets: `EventsLost` @ `88`, `BuffersWritten` @ `92`, `LogBuffersLost` @ `96`, `RealTimeBuffersLost` @ `100` (each in `[0, 4,294,967,295]`). Self-test (`443322110d00000088776655ffffffff`) passed. Physical evidence corroborates slot order: transient rundown rows encode `000000000c0000000000000000000000` (`BuffersWritten = 12`, normal) and `000000000d0000000000000000000000` (`BuffersWritten = 13`, timeout), with all three loss DWORDs `0`.
- **Original SHA-256 receipts & source pins:** `18/18` recorded receipt checks match raw disk bytes (`9/9` on `normal`, `9/9` on `timeout`): `before_anchor.json`, `after_anchor.json`, `worker.json`, `pre-export.json` (both `pre_manifest_receipt` and `pre_manifest_readback`), and `presence.json`. Every key in `pre-export.json` matches `lifecycle.json`. Recorded `candidate` (`be3f38d7de156936687956fd7c36f544bc4359bd`) and `reservation` (`9e091af8a58554e5f386d275cf5c59a757611791`) match; all 6 acquisition source files at `be3f38d7...` match `release.json` (`8c97f5a0c0efc6f9e947745cf034224c99a77906`) byte-for-byte.
- **Honest receipt/serialization omissions observed:**
  1. `timeout/timeout.json` (246 B, SHA-256 `53dcfd7eac0865d597e3242f9c8290fa5819f23d1f7c119ea3f51b0dcfba493b`) exists on disk and all 7 fields match `timeout/lifecycle.json`, **but** `timeout/lifecycle.json` records no SHA-256 receipt or `after_close_and_readback` timestamp for `timeout.json` (`acquire.py` line 161 discards `durable(...)`'s return dict). This does not affect pre-export counter receipts.
  2. Individual JSON snapshots omit the raw `QueryAllTracesW` return code and total system session count; non-truncated `ERROR_SUCCESS` relies on exception-on-error in `inventory.py` (scope of `/001`) plus zero logged `monitor_errors`/`cleanup_errors`.
- **Identity, bracket hygiene, and CRC work:**
  - Instances are unique (`eld062-0d23b3602465417f83480039e4321e01` normal; `eld062-b8f17641b7264aa2bfb75b7d88c43f6e` timeout) and strictly serialized (`timeout.before.lo - normal.returned.hi = 3,327,296` ticks = `332.7296 ms`).
  - Across all `109` normal (`7` main + `102` monitor) and `26` timeout (`7` main + `19` monitor) observations: `foreign_wpr = 0`, `0` inverted brackets, strict ordering within each stream, and **`0` cross-stream bracket overlaps**.
  - Cross-arm `session_id` reuse occurred (`36` and `40` on both arms) with distinct GUIDs (`aed94dc3/4-...` vs `aed94df6/7-...`), directly illustrating why `criteria.md` flags ABA restart as a conditional assumption. Within each arm, every visible logger kept one constant `(session_id, guid)` and contiguous `0* 1+ 0*` presence.
  - Both CRC units passed all 8 independent checks (`worker_rc = 0`, `freq = 10,000,000 Hz`, `medium = true`, `priority_class = 32`, `input_bytes = 4,194,304`, `warm = 8 x 0x1f97d299`, `compute1`/`compute2` each `256` calls summing mod $2^{32}$ to `0x97d29900 = 2,547,161,344` verified via `zlib.crc32`, `sleep1`/`sleep2 = 0`, markers `0..3` strictly inside `(started.hi, before_anchor.lo)`).

### 2. Visible loggers, original vs transient roles, and exact temporal bounds

Common QPC frequency on both arms: **`10,000,000 Hz`** (`1` tick = `100 ns` = `0.0001 ms`; exact `ms = ticks / 10,000`).

| Arm | Logger (role) | Identity (`sid`, `guid` prefix) | Pre-export `(E, BW, L, R)` | Later `(E, BW, L, R)` | Final durable pre-export ENTRY (`after_anchor.lo`) | Last confirmed post-start ENTRY | First absent RETURN | Full-journal tail (`ticks` / `ms`) | Pre-export-only tail to disappearance (`ticks` / `ms`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `normal` | `WPR System Collector` (`original_system`) | `36`, `aed94dc3` | `(0, 0, 0, 0)` | `(0, 0, 0, 0)` (`monitor[0..100]`); absent `after_exporter`, `before_cleanup`, `returned` | `1475670422533` | `1475704245733` (`monitor[100]`) | `1475704561453` (`monitor[101]`) | `315,720` / `31.5720 ms` | `34,138,920` / `3,413.8920 ms` (`34,243,732` / `3,424.3732 ms` to `returned.hi`) |
| `normal` | `ELD060Markers` (`original_marker`) | `40`, `aed94dc4` | `(0, 0, 0, 0)` | `(0, 0, 0, 0)` (`monitor[0..100]`); absent `after_exporter`, `before_cleanup`, `returned` | `1475670422533` | `1475704245733` (`monitor[100]`) | `1475704561453` (`monitor[101]`) | `315,720` / `31.5720 ms` | `34,138,920` / `3,413.8920 ms` (`34,243,732` / `3,424.3732 ms` to `returned.hi`) |
| `normal` | `WPR System Collector_Rundown_3e78` (`transient_rundown`) | `43`, `aed94dde` | absent (`NA`) | `(0, 12, 0, 0)` (`monitor[5..8]`); absent `monitor[9]`, `after_exporter`, `before_cleanup`, `returned` | `NA` | `1475674298825` (`monitor[8]`) | `1475675531548` (`monitor[9]`) | `1,232,723` / `123.2723 ms` | `NA` (post-spawn transient) |
| `timeout` | `WPR System Collector` (`original_system`) | `36`, `aed94df6` | `(0, 0, 0, 0)` | `(0, 0, 0, 0)` (`after_exporter`, `before_cleanup`, `monitor[0..17]`); absent `returned`, `monitor[18]` | `1475761256929` | `1475768354289` (`monitor[17]`) | `1475768646146` (`returned`) | `291,857` / `29.1857 ms` | `7,389,217` / `738.9217 ms` (`before_cleanup.lo` to `returned.hi`: `1,260,871` / `126.0871 ms`) |
| `timeout` | `ELD060Markers` (`original_marker`) | `40`, `aed94df7` | `(0, 0, 0, 0)` | `(0, 0, 0, 0)` (`after_exporter`, `before_cleanup`, `monitor[0..17]`); absent `returned`, `monitor[18]` | `1475761256929` | `1475768354289` (`monitor[17]`) | `1475768646146` (`returned`) | `291,857` / `29.1857 ms` | `7,389,217` / `738.9217 ms` (`before_cleanup.lo` to `returned.hi`: `1,260,871` / `126.0871 ms`) |
| `timeout` | `WPR System Collector_Rundown_40d0` (`transient_rundown`) | `43`, `aed94e02` | absent (`NA`) | `(0, 13, 0, 0)` (`monitor[5..8]`); absent `monitor[9]`, `after_exporter`, `before_cleanup`, `returned` | `NA` | `1475764741366` (`monitor[8]`) | `1475765805505` (`monitor[9]`) | `1,064,139` / `106.4139 ms` | `NA` (post-spawn transient) |

- **Zero vs non-zero equality application:**
  - All three original loss components (`EventsLost`, `LogBuffersLost`, `RealTimeBuffersLost`) on all 6 visible loggers were `0` at every present read. Conditional on no 32-bit wrap and no ABA restart, zero holds from session start through the final durable pre-export ENTRY (`after_anchor.lo`, covering the entire CRC work interval on both original collectors) and extends through the last confirmed post-start ENTRY (`monitor[100].lo` on `normal`, `+33,823,200` ticks = `+3,382.3200 ms`; `monitor[17].lo` on `timeout`, `+7,097,360` ticks = `+709.7360 ms`).
  - On the transient rundown loggers, `BuffersWritten` is **non-zero** (`12` normal; `13` timeout) and constant across `monitor[5..8]`. Under the sealed non-zero equality rule, exact `BuffersWritten = 12` (or `13`) is guaranteed only on the **inner** bracket `[monitor[5].hi, monitor[8].lo]`: `[1475673292492, 1475674298825]` (`1,006,333` ticks = `100.6333 ms`, normal) and `[1475763840146, 1475764741366]` (`901,220` ticks = `90.1220 ms`, timeout), with `[0, 12/13]` before `monitor[5].hi` and `[12/13, 2^32-1]` (DWORD) / `[12/13, inf)` (unwrapped) after `monitor[8].lo`.
- **Unobserved transient role:** Both arms list `retained/WPR_initiated_<instance>_WPRC_Internal_Collector_B5C754C0-47DF-45A6-9B86-E621ED2E3F4A.etl` (`262,144` B) in `lifecycle.json["artifacts"]`, yet this collector never appeared in `QueryAllTracesW` across the `27.25–36.97 ms` inter-poll gaps. Its live session identity and loss counters are unobserved (`NA`).

### 3. Known-through time vs write time

Pre-export counter knowledge ends at the query **ENTRY** (`lo`), strictly earlier than disk close-and-readback (`after_close_and_readback`), which in turn completed strictly **before** `export_before_spawn`:

| Interval (`ticks` / `ms` at `10,000,000 Hz`) | `normal` arm | `timeout` arm |
| --- | --- | --- |
| `before_anchor.lo` -> `before_anchor.json` write/readback | `94,610` / `9.4610 ms` | `89,974` / `8.9974 ms` |
| `after_anchor.lo` -> `after_anchor.json` write/readback | `80,004` / `8.0004 ms` | `80,486` / `8.0486 ms` |
| `after_anchor.lo` -> `pre-export.json` write/readback | `161,437` / `16.1437 ms` | `164,915` / `16.4915 ms` |
| `pre-export.json` write/readback -> `export_before_spawn` | `27,820` / `2.7820 ms` | `25,697` / `2.5697 ms` |
| `after_anchor.lo` -> `export_before_spawn` | `189,257` / `18.9257 ms` | `190,612` / `19.0612 ms` |
| `after_anchor.lo` -> `export_after_spawn` | `236,068` / `23.6068 ms` | `234,021` / `23.4021 ms` |

Note also that `monitor[0]` (`lo = 1475670600029`, `hi = 1475670602879` normal; `lo = 1475761440086`, `hi = 1475761442923` timeout) ran *after* `pre-export.json` readback and *before* `export_before_spawn` (`8,911` ticks = `0.8911 ms` and `4,618` ticks = `0.4618 ms` early), but `presence.json` was not persisted to disk until arm end (`1475704762806` normal; `1475768768603` timeout), so `after_anchor.lo` remains the final **durable pre-export** query ENTRY.

### 4. Post-spawn observations, normal vs timeout/cancel, and file vs completeness

1. **Post-spawn monitor observations (both arms):** After `export_after_spawn`, transient `WPR System Collector_Rundown_*` was first observed at `monitor[5]` (query width `106.1756 ms` normal / `82.9239 ms` timeout vs `0.23–0.49 ms` otherwise) and was absent by `monitor[9]` (query width `91.8346 ms` / `75.0955 ms`). At `trigger_observations[0]` (`observed` following `monitor[15]` on `normal`, `+6,802,973` ticks = `+680.2973 ms` after `export_after_spawn`; following `monitor[13]` on `timeout`, `+5,611,375` ticks = `+561.1375 ms` after `export_after_spawn`), the monitor first observed the newly present `capture.etl` pathname on disk (`merged_path_present = true`) while `absent = []` — both original collectors were still present in that query. The poll establishes when the pathname was first observed, not its exact filesystem creation instant or the exporter's internal phase/instructions.
2. **Normal arm completion:** The measured interval from first observation of output (`trigger_observed = 1475677461574`) to the last system/marker query entry (`monitor[100].lo = 1475704245733`) was `26,784,159` ticks (`2,678.4159 ms`), followed by the `315,720`-tick (`31.5720 ms`) disappearance window (`monitor[100].lo` -> `monitor[101].hi`). The observer did not inspect internal exporter instructions/phase and does not establish what work occupied that interval or causal retention of the loggers. `wpr.exe` exited with `stop_rc = 0` (`wait_outcome = "completed"`). In the post-run observed artifact inventory, `0` files remained in `wpr-temp/`, `capture.etl` was `92,798,976` B, and `4` hard-linked `retained/*.etl` entries were recorded. `after_exporter`, `before_cleanup`, and `returned` all observed `0` collectors; no cancel was needed.
3. **Real timeout trigger, remaining collectors, cancel, and observed artifact inventory:** On `timeout`, `transition_triggered = true` entered `wait(0.001 s)` at `1475767103182`, raised `TimeoutExpired` at `1475767235973` (`+132,791` ticks = `+13.2791 ms`) with `poll_before_termination = null` (confirming `wpr.exe` PID `6188` was still live during the stop/export after new output appeared), and terminated it (`exporter_exit = 1`). Afterward:
   - **File presence $\ne$ merge/byte completeness:** Although `merged_path_present = true` was observed before termination, the post-run observed artifact inventory recorded `capture.etl` at only **`262,144` B** (vs `92,798,976` B on `normal`), and all `4` temporary component files (`76,742,656` B total, SHA-256 identical to `retained/`) remained present in `wpr-temp/` (vs `0` in `wpr-temp/` on `normal`).
   - **Remaining collectors and cancel:** Both original collectors remained present in `after_exporter` (`lo = 1475767368374`), `before_cleanup` (`lo = 1475767385275`), and `monitor[14..17]` (up to `lo = 1475768354289`, `+96.9014 ms` past `before_cleanup.lo`). Explicit `wpr -cancel` (`cancel_rc = 0`) ran; `returned` (`hi = 1475768646146`) and `monitor[18]` (`hi = 1475768667970`) confirm `0` remaining collectors and `cleanup_errors = []`.

### 5. Finite DWORD range vs timing bound, assumptions, and residual unknowns

- **Finite DWORD range vs timing:** Each native `ULONG` field has finite range `[0, 4,294,967,295]` (`2^32 - 1`); the unwrapped true loss count lies in `[0, inf)`. **Timing supplies no sharper upper numeric bound** on either the terminal DWORD residue or the unwrapped terminal count across any positive unobserved tail (`31.5720 ms` normal, `29.1857 ms` timeout, or longer), because `QueryAllTracesW` exposes no event/buffer drop-rate cap.
- **Conditional assumptions:** (1) No modulo-`2^32` wrap; (2) no unobserved ABA stop/restart between snapshots; (3) `inventory.py` enforces non-truncated `ERROR_SUCCESS`; (4) WPR memory-mode circular ring overwrites are distinct from `EventsLost`/`LogBuffersLost`; (5) post-hoc disk readback verifies survival across normal stop, timeout, termination, and cancel, not power-loss hardware cache flushing.
- **Residual unknowns:** Terminal loss counts at actual session stop; live counters of unobserved `WPRC_Internal_Collector`; exporter internal phase/instructions and exact filesystem creation instant of `capture.etl`; internal ETL/merge payload validity (ETLs intentionally unread); `timeout.json` write-completion timestamp/receipt in `lifecycle.json`; and any losses occurring after `after_anchor.lo` (pre-export-only view) or after `monitor[100].lo` / `monitor[17].lo` (full-journal view).

## Verification

| Check / exact command (portable paths) | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `git show 8c97f5a0c0efc6f9e947745cf034224c99a77906:docs/coordination/WP-0062/release.json` + SHA-256 check against `be3f38d7de156936687956fd7c36f544bc4359bd` and shared source copy | Windows AMD64, Python 3.12.10, `w062-gemini` at `7e3439f8...` | `6/6` source files match `release.json` and candidate commit byte-for-byte | Command output; `release.json` |
| SHA-256 check of local `criteria.md` vs `git show 7e3439f878718d8c4043d23adac88da93ea9162c:docs/research/WP-0062/gemini/criteria.md` | Same | Exact match (`13,938` B, `8a5e2b5e...`) | `docs/research/WP-0062/gemini/criteria.md` |
| `python docs/research/WP-0062/gemini/recover.py --evidence-dir <evidence-root> --output docs/research/WP-0062/gemini/recovery.json` | Same | Exit `0`: `durability=DURABLE_PASS`, `cleanup=CLEANUP_PASS`, `normal_overlaps=0`, `timeout_overlaps=0`, `18/18` receipts matched, native layout self-test passed, both CRC workers passed `8/8` checks | `docs/research/WP-0062/gemini/recovery.json` |
| Privacy & portable-path audit across `docs/research/WP-0062/gemini/*` and `/002` | Same | `0` local usernames, `0` absolute user paths, `0` credentials, `0` ETL reads | Local audit check |

Checks not run: WPR/worker execution (prohibited), ETL inspection (prohibited), acquisition source/runtime OS audit (owned by `eld-owner-probe` `/001`), commits and ledger updates (prohibited).

## Handoff

- **Next owner:** `eld-coordinator`
- **Owned branch / worktree:** `review/wp-0062-recovery` / `w062-gemini` (base `7e3439f878718d8c4043d23adac88da93ea9162c`; no commits or pushes made)
- **Deliverables written locally:**
  - `docs/research/WP-0062/gemini/criteria.md` (unchanged sealed rule)
  - `docs/research/WP-0062/gemini/recover.py`
  - `docs/research/WP-0062/gemini/recovery.json`
  - `docs/agent-reports/eld-math-reviewer/WP-0062/002_2026-12-11_review_eld-math-reviewer.md`
- **Publication receipt:** Local-only / uncommitted per instruction; coordinator handles subsequent publication and ledger updates.
