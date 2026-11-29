# WP-0047 Stage 1a Decisive Live CPU Rehearsal — Measured Evidence & Analysis (`decisive-01`)

- **Role / Author:** `eld-owner-probe` (`Gemini 4 Neon (XHigh)`, `xhigh` requested; backend checkpoint not independently attested).
- **Branch / Worktree:** `research/wp-0047-stage1a` (reservation base `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c`; local only, nothing pushed).
- **Executed Candidate Source (Frozen Before Run):** `r2` freeze `fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a` ([source-manifest.json](../r2/source-manifest.json) SHA-256 `24e5b6f8755697eb6bb870a8a969a80f36125d706b7746f64d6a765d5be22d1a`; `stage1a_scorer.py` SHA-256 `e493b238077e7372e8348bab0cb98701e2ed9d8412b72f5e625382ee7b0d88eb`).
- **Coordinator Limited-Token Wrapper Invocation:** Commit `502e196191a7815fa154987616996e0459f53af5`, invoking `@speed_root/WP-0047/gemini/ready-plan.json` (SHA-256 `c55e4a7c0d2f8e8500ca107456ea91fa02e1e71504fd3174abc1ef0e592da709`) ONCE on `2026-11-29T04:44:25Z`–`2026-11-29T04:44:48Z` under ordinary non-admin medium token (`RID=8192`, `elevated=false`, `effective_admin=false`), wrapper exit `0`, native exit `0`, wrapper elapsed `22.515s`, supervisor wall `21.703s`, `stdout = 0` bytes (`e3b0c442...`), `stderr = 0` bytes (`e3b0c442...`).
- **Scope & Separation:** Pure-stdlib CPU-only Stage 1a; **0 third-party imports, 0 `torch` imports, 0 GPU/CUDA calls, 0 stock inference/replay, 0 retries, 0 Q0/venv/model mutations.** Peer live results were NOT inspected.

---

## 1. Source & Binding vs Live Observation Separation

| Layer | Exact Frozen Pin / Source | Live `decisive-01` Observation |
| --- | --- | --- |
| **Reservation & Policy** | `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c`; `roots-commitments.json` (`a6a31454...`) | Coordinator `roots.json` verified `78761a3b...` before, during, and after run. |
| **Executed Observer / Scorer (`r2`)** | `fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a` (`r2/source-manifest.json` `24e5b6f8...`) | All 10 frozen `r2` source files held open under `FILE_SHARE_READ` and SHA-256 verified during run (`guarded_sources` 10/10 matched) and post-run (10/10 unchanged). |
| **Pre-Run Expectations (`r2`)** | `r2/expected-live-schema.json` (`c3d970bb...`): `u01=P, u02=P, c01=M, c02=U, c03=M` with exact conflict/missing/first keys | All 5 units matched **both** predicted verdicts AND exact full field records (`per_unit_exact_record_matches_expected`: 5/5 `true`); `route_qualified_stage1a = true`, `stage1a_route_verdict = "P"`. |
| **Offline Exact-Value `XB1` Contract** | `bridge-exact` freeze `bab0e6a502d501abfa6618017dbc39db3e3e16e2`, results `64bc9894b718b023b097d30c9435e5fa0536fb49` | Separate offline verification (not part of live 5-unit CPU run): `27/27` exact matches; `16/17` on Claude's 17-case challenge (`XB1b` `GPU-Y` vs `GPU-Z` rejected as `M`); untouched `r2` default false `P` and WP-0046 `XB2` (`3/4`) preserved. |
| **Disjoint Post-Run Audit** | Frozen `r2/stage1a_scorer.py` (`e493b238...`) + direct `FILE_SHARE_READ` / HMAC / disk re-hash into disjoint `@speed_root/WP-0047/gemini/postrun-rescore-01/` | `score-run` exit `0` identical to live `results.json`; 5/5 `score-unit` identical to live `unit-score.json` & `unit-witness.json`; 96/96 `private-commitments.json` verified on disk; 5/5 unit `raw-commitments.json` verified; 5/5 HMAC-SHA256 recomputed valid; 14/14 protected originals verified via `FILE_SHARE_READ`; 722/722 file-backed module origins re-hashed on disk with 0 mismatches. |

---

## 2. Native Five-Unit Denominator, Actual Cuts, and Full-Field Results

- **Scheduled Denominator:** `5` cold units (`u01, u02, c01, c02, c03`).
- **Completed:** `5/5` | **Unattempted:** `0` | **Timed out:** `0` | **Retries:** `0` | **Operational / Scoring Errors:** `0`.
- **Cross-Unit Distinctness:** `5` distinct supervisor instances, `5` distinct worker instances, `14` distinct NTFS member objects (`3 + 3 + 3 + 3 + 2`), `0` cross-unit conflicts.
- **Actual Cuts Reached per Unit:** All 5 units progressed cleanly through `stage1a.preflight` (shared pre-unit static phase) $\to$ `stage1a.cut1a_startup` $\to$ `stage1a.cut1a_metadata` $\to$ `stage1a.seal_through_scorer_read` $\to$ `stage1a.unit_complete_pre_torch`, stopping strictly before `torch`, CUDA/GPU, or Stage 1b/2/3.

| Unit | Role / Intervention | Elapsed (s) | Verdict (Exp / Obs) | Full-Record Match | Order Integrity | Conflict Keys (Observed) | Missing Keys (Observed) | Earliest (`first_conflict` / `first_finding`) | Original WP-0046 31-key / `PATH` Compat |
| --- | --- | ---: | :---: | :---: | :---: | --- | --- | --- | --- |
| `u01` | Standard direct-stock (`-s -P -B -u`) | `2.765` | `P` / `P` | `true` (`P`) | `null` | `[]` | `[]` | `[]` / `[]` | `M` / `M` |
| `u02` | Standard direct-stock (`-s -P -B -u`) | `2.047` | `P` / `P` | `true` (`P`) | `null` | `[]` | `[]` | `[]` / `[]` | `M` / `M` |
| `c01` | Deliberate launch intervention (`-I -s -P -B -u`) | `1.922` | `M` / `M` | `true` (`P`) | `null` | `command.orig_argv`, `flags.hash_randomization`, `flags.ignore_environment`, `flags.isolated`, `flags.utf8_mode` (5) | `[]` | `["command.orig_argv"]` / `["command.orig_argv"]` | `M` / `M` |
| `c02` | Dropped `sys.flags` observation (`-s -P -B -u`) | `2.250` | `U` / `U` | `true` (`P`) | `null` | `[]` | All 18 `flags.*` keys | `[]` / 15 minimal `flags.*` roots (excluding 3 downstream of `flags.isolated`/`flags.ignore_environment`) | `M` / `M` |
| `c03` | Joint member omission (`rehearsal-payload.bin`) | `2.047` | `M` / `M` | `true` (`P`) | `null` | `inventory.omit:rehearsal-payload.bin` (1) | `[]` | `["inventory.omit:rehearsal-payload.bin"]` / `["inventory.omit:rehearsal-payload.bin"]` | `M` / `M` |

---

## 3. Preflight Static Observations vs Target Cold Units

- **Phase 1 — Bounded Read-Only Static Preflight (`10.531s` vs `240s` ceiling; zero imports, zero Q0 execution):** See [preflight.json](preflight.json).
  - `@base/python.exe` (`4d6f5f81...`, `103,192` B) and `@venv/Scripts/python.exe` (`589bf9be...`, `275,920` B; `venv_launcher_executed: false`) matched.
  - `@venv/pyvenv.cfg` (`351dd698...`, `273` B; `include-system-site-packages = false`, `version = 3.12.10`) matched.
  - `@venv` `.pth` inventory: sole file `Lib/site-packages/distutils-precedence.pth` (`2638ce9e...`, `151` B); `@base` unexpected startup files `{}`; `._pth` files `[]`; customize files (`sitecustomize`/`usercustomize`) `[]`; `HKCU`/`HKLM` `PythonPath` registry keys read-only verified.
  - Runtime 5 files: `5/5` matched; Model 18 files (`6.69 GB` streamed SHA-256): `18/18` matched; `@model/.cache/*.metadata` revision witness: `18` files, sole distinct revision `0480966938291445591f69f08a13b041c073a96a` (`matches_pin: true`); Wheelhouse: `32/32` matched; WP-0043 local closure: `6/6` matched; Dev inputs (`F01`, `F07`): `2/2` matched.
- **Phase 2 — Live Target Cold Units (`u01`–`c03`, `11.031s` combined across 5 serial cold units):**
  - Every worker ran on pinned `@base/python.exe` with `__PYVENV_LAUNCHER__ = @venv/Scripts/python.exe` (33 launch keys) stripped to 32 child keys, resolving `sys.executable == @venv/Scripts/python.exe`, `sys._base_executable == @base/python.exe`, `sys.prefix == @venv`, `sys.base_prefix == @base`, `site_loaded == true`, `enable_user_site == false`, and exact 6-entry `sys.path` (`@base/python312.zip`, `@base/DLLs`, `@base/Lib`, `@base`, `@venv`, `@venv/Lib/site-packages`).
  - `SETUPTOOLS_USE_DISTUTILS=stdlib` suppressed `distutils-precedence.pth` on **5/5** units (including `c01` under `-I -s -P -B -u`): `distutils_hack_imported == false`, `torch_imported == false`, `meta_path_initial` = exact 3 stdlib classes, `path_hooks_initial` = exact 2 stdlib hooks, `distributions_count == 33` (0 duplicates, all under `@venv/Lib/site-packages`), `forbidden_specs` (`flash_attn`, `triton`, `xformers`) all `absent`, `customize_specs` (`sitecustomize`, `usercustomize`) all `absent`, and all 37 passively observed `LOAD_DLL_DEBUG_EVENT` images strictly inside `@system_root/System32/` and `@base/`.

---

## 4. Role-Reported Transcript vs Actual OS-Backed Original Acquisition & Weakest Assumptions

- **Role-reported transcripts (low-trust convenience only):** `ready-plan.stdout` (`0` B, `e3b0c442...`), `ready-plan.stderr` (`0` B, `e3b0c442...`), and `supervisor.log` (`1,253` B, 13 timestamped status lines) are NOT trusted for verdicts or custody.
- **Actual OS-backed original acquisition (evidence that equal bytes belong to the claimed origin):**
  1. **Process-origin binding (10/10 edges: 5 outer$\to$supervisor, 5 supervisor$\to$worker):** `CreateProcessW` with `0x08000006` (`CREATE_SUSPENDED | DEBUG_ONLY_THIS_PROCESS | CREATE_NO_WINDOW`, `bInheritHandles = False`), `AssignProcessToJobObject` (`0x2200`, `512 MiB` read back) BEFORE `ResumeThread` (`resume_previous_suspend_count == 1` on 10/10 edges), `CREATE_PROCESS_DEBUG_EVENT` (`create_events == 1`, all debug event PIDs `== child_pid`), `CompareObjectHandles(event_hProcess, returned_hProcess) == True` (10/10), image file handle streamed SHA-256 (`4d6f5f81...`) & NTFS object ID (`n_links == 1`) matching initial `@base/python.exe`, `call_filetime <= birth_ft <= returned_filetime` (10/10), and ordinary token (`RID=8192, elevated=0, effective_admin=False`) on all 15 processes.
  2. **Protected-original custody chain (14/14 members across 5 units):** Worker creates each member with `CREATE_NEW` + `FILE_SHARE_READ`, flushes (`FlushFileBuffers`), transitions via two-step `ReOpenFile` to a strict read-only view (`WriteAccess=0, ShareRead=1, ShareWrite=0, ShareDelete=0`), and closes the sole writer before publishing `worker.json`. Process 2 pulls read-only views via `DuplicateHandle` from the joined child handle, verifies fresh `FILE_SHARE_READ` open + `share=7` write probe (`ERROR_SHARING_VIOLATION = 32` on 14/14), and seals the canonical inventory receipt with `HMAC-SHA256` (`key.bin`). Process 1 pulls read-only views from Process 2, verifies HMAC (`5/5`), performs fresh `FILE_SHARE_READ` read (`14/14` identical NTFS `[vol_serial, file_index]`, `n_links == 1`, `NTFS`, SHA-256, and byte size) and `share=7` write probe (`32` on 14/14) while views remain held, then verifies end-guard handles before releasing Process 2.
  3. **Post-run independent verification:** Disjoint audit re-verified all 96/96 `private-commitments.json` digests, 5/5 `raw-commitments.json` manifests, 5/5 HMACs, 14/14 direct `FILE_SHARE_READ` member reads, and **722/722** file-backed module SHA-256 digests directly on disk (`0` mismatches).
- **Weakest Assumptions (Explicitly Disclosed):**
  1. *Cooperative single-user trust boundary:* Excludes an adversarial same-user non-participant process (consistent with WP-0045/WP-0047 scope); `key.bin` resides in the same ordinary-user arm directory.
  2. *Shared Process 1 recorder/live-scorer:* Process 1 captures raw ledgers and runs initial scoring; mitigated by immediate `raw-commitments.json` freezing, disjoint post-run `score-run`/`score-unit`, and forthcoming independent `eld-rd-reviewer` audit & reproduction.
  3. *Single-copy receipt nonce:* Nonce is format-verified (32 hex chars) inside the HMAC-protected receipt rather than echoed from a separate challenge source.
  4. *Implicit Windows `conhost.exe` JobObject attachment:* `job_total_processes` observed `4` (outer) and `2` (worker) while `create_events == 1` and all debugged PIDs equal `child_pid` (see §7 `D-POST-02`).
  5. *Authoring-CLI elevation gap:* Both authoring CLIs run elevated (`RID=12288`); ordinary-user `RID=8192` execution was exercised solely via coordinator's limited-token wrapper (`502e1961...`).

---

## 5. Resource Ceilings vs Measured Real CPU-Only Usage

| Resource / Ceiling | Published Limit | Actual Measured (`decisive-01`) | Margin / Status |
| --- | ---: | ---: | --- |
| Scheduled / completed cold units | `5` (`0` retries) | `5` completed, `0` unattempted, `0` retries | **Satisfied** |
| Route wall time (wrapper / supervisor) | `300.0 s` | `22.515 s` wrapper / `21.703 s` supervisor | **Satisfied** (7.5% of cap) |
| Preflight streaming hash time | `240.0 s` | `10.531 s` | **Satisfied** (4.4% of cap) |
| Per-unit cold execution time | `60.0 s` | `1.922 s` – `2.765 s` (`u01: 2.765, u02: 2.047, c01: 1.922, c02: 2.250, c03: 2.047`) | **Satisfied** (4.6% max) |
| JobObject commit cap (peak outer / worker) | `536,870,912 B` (`512 MiB`) | `43,442,176 B` (`41.43 MiB`) outer / `20,832,256 B` (`19.87 MiB`) worker | **Satisfied** (8.1% max) |
| Output bytes (before cap / final disk total) | `33,554,432 B` (`32 MiB`) | `651,592 B` before cap / `662,618 B` (`0.632 MiB`) final disk total | **Satisfied** (2.0% of cap) |
| Log bytes (`supervisor.log`) | `4,194,304 B` (`4 MiB`) | `1,253 B` | **Satisfied** (<0.03% of cap) |
| Total files created in `@run_root` | `128` | `97` (`95` before cap/commitments + `capacities.json` + `private-commitments.json`) | **Satisfied** (75.8% of cap) |
| Free disk space (initial / min & end) | `>= 2 GiB` / `>= 1 GiB` | `22,333,210,624 B` (`20.80 GiB`) / `22,330,875,904 B` (`20.80 GiB`) | **Satisfied** |
| GPU leases / CUDA calls / `torch` imports | `0` / `0` / `0` | `0` / `0` / `0` | **Satisfied** |
| Per-process CPU kernel/user time & GPU telemetry | N/A | **Unavailable / intentionally unmeasured** in CPU-only Stage 1a | Disclosed explicitly |

---

## 6. Guard Archive, Register Obligations (`105 + 1`), Separate `XB1`, and Predictive Scope

- **Guard & 32/33 Environment Archive:** Original WP-0046 31-key environment is **incompatible** with unmodified Q0 `distutils-precedence.pth` (which imports third-party `_distutils_hack` unless `SETUPTOOLS_USE_DISTUTILS=stdlib` is present), and literal `%SystemRoot%/System32;%SystemRoot%` is unexpanded under `CreateProcessW`. Both original register-r2 rows are explicitly scored non-waiving **`M`** in `original_register_compatibility` on all 5 units (`cpu.env.closed_allowlist_31: "M"`, `cpu.env.PATH: "M"`), while the bounded Stage-1a amendment (`33` launch keys including `__PYVENV_LAUNCHER__` + `SETUPTOOLS_USE_DISTUTILS=stdlib`, `32` child keys, and R-F3 expanded `PATH = @system_root\System32;@system_root`) passed **5/5** live units with zero `_distutils_hack` or third-party imports.
- **Full `105 + 1` `Pi_1a` Register Status (171 total rows in `register-wp0047-stage1a.json`):** See [independent-audit.json](independent-audit.json) (`pi_1a_obligations_106_live_table`).
  - **In-scope Stage 0 + Stage 1a (`106` rows = `105` WP-0046 `Pi_1a` + `1` `SETUPTOOLS_USE_DISTUTILS` guard):** `105 bound_static_rule` + `1 bound_relational_with_bridge_projection` (`0` hard-unbound, `0` pending; all `4` hard + `5` pending WP-0046 disposition items resolved). Under Stage-1a amended predicates, all `106` rows are observed `P` on `u01`/`u02`, with `cpu.env.closed_allowlist_31` and `cpu.env.PATH` explicitly recorded `M` under unamended WP-0046 text.
  - **Deferred Outside Stage 1a (`65` rows — NOT executed, NOT claimed):** `2` Stage-1b (`torch` import/DLLs & Stage-1b entry pin), `61` Stage-2 (`exec.*`, `native.*`, P3/L3, leased GPU UUID `D1`, Stage-2 `SETUPTOOLS_USE_DISTUTILS` freeze `D2`, bridge conventions `D3`), and `2` Stage-3 (private replay).
- **Separate Offline `XB1` Exact-Value Verification (`bridge-exact` at `bab0e6a5` / `64bc9894`):** Reuses frozen `r2/stage1a_scorer.py` (`e493b238...`) verbatim with `use_default_predicates=False` and separate frozen reference plans: **`27/27`** frozen exact-value cases matched (`P=3, M=15, U=8, deferred=1`), **`16/17`** on Claude's 17-case challenge (`XB1b` `GPU-Y` vs `GPU-Z` rejected as `M`, sole preserved discrepancy `XB1g` `U` vs `M`), while preserving untouched `r2`'s old permissive default false `P` and original WP-0046 `XB2` (`3/4`).
- **Preserved Historical Failures & Candidate Lineage:** `v1/r0` (`a60c5e39`/`d643007c`, unrepaired `B1` `meta_path` `builtins.type` x3, `R1` verdict-only control match, `DEFECT-V1-03`/`04`, `DEV-ERR-01`..`06`), `r1` (`3504b161`/`5254cfae`, partial witness naming before `r2`), old `DEFAULT_BRIDGE_DELTA_PREDICATES` false `P` on `XB1b`, and original WP-0046 `XB2` (`3/4`) remain preserved byte-for-byte in Git.

---

## 7. Separately Attributed Post-Opening Diagnostics (Derived After Opening `decisive-01`; Zero Fitting)

1. **`D-POST-01` (`PATHEXT` medium-token delta):** Under live ordinary-user `RID=8192`, Windows supplied 11 `PATHEXT` entries (`.COM;.EXE;.BAT;.CMD;.VBS;.VBE;.JS;.JSE;.WSF;.WSH;.MSC`, SHA-256 `50036ff8...`, omitting `.CPL` observed in elevated `RID=12288` authoring CLIs). Process 1, Process 2, and all 5 Process 3 workers matched identically, confirming `R-F4` relational OS pass-through binding was empirically necessary.
2. **`D-POST-02` (`job_total_processes = 4` outer / `2` worker):** Across all 5 units, Windows reported `job_total_processes = 4` on the outer job and `2` on the inner worker job while `DEBUG_ONLY_THIS_PROCESS` observed exactly `create_events = 1` and `100%` of debug event PIDs matching `child_pid`. This reflects Windows' implicit `conhost.exe` console host attachment inside JobObjects (outer job: supervisor + conhost + worker + conhost; inner job: worker + conhost), not extra Python child processes.
3. **`D-POST-03` (Coarse vs precise FILETIME return lag on `u01/worker`):** Across all 10 live creation edges, `call_ft_coarse <= birth_ft <= returned_ft_precise` AND `call_ft_precise <= birth_ft <= returned_ft_precise` held `10/10`, whereas `birth_ft <= returned_ft_coarse` failed on `u01/worker` (`GetProcessTimes` uses precise time while coarse `GetSystemTimeAsFileTime` lags on return). This empirically validates `r2`'s `returned_filetime = GetSystemTimePreciseAsFileTime`.
4. **`D-POST-04` (`c01` exact module delta = `["encodings.cp1252"]`):** Standard units (`u01, u02, c02, c03`) loaded identical sets of `36` initial / `166` post-metadata modules; `c01` (`-I`, `utf8_mode=0`) loaded `37` / `167` modules with exact set difference `["encodings.cp1252"]` (`@base/Lib/encodings/cp1252.py`, disk SHA-256 verified), matching pre-run prediction `note_c01_venv_and_guard` verbatim.
