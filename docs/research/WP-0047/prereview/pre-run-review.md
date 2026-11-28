# WP-0047 Stage 1a Supplemental Pre-Run Independent Review & Self-Audit

- **Document Class:** Public supplemental pre-run safety, source, and fixture review (NOT the canonical post-execution `/001` report)
- **Author Role:** `eld-owner-probe` (`Gemini 4 Neon (XHigh)`, `xhigh` requested; backend checkpoint not independently attested)
- **Peer Freeze Reviewed:** `eld-rd-reviewer` (Claude) commit `e21cdcf3b6c36eda77c93675781ff1778a6eb061` (coordinator-supplied under `@speed_root/WP-0047/gemini/peer-prereview`)
- **Peer Review of Gemini Status:** Not yet received at publication of this record; no peer findings are guessed or anticipated.
- **Own Preserved `v1` Commits (Untouched):** Freeze `a60c5e399cb2dbeb774b834ef9f0ab08f653c4f7`, post-freeze offline evidence `d643007c94383fbc8eed4d9e13420be1a8f1883a`
- **Own Separately Versioned `r1` Freeze Commit:** `3504b161c92f824a66ea6eed3e36f3f31fb4b78e` (`docs/research/WP-0047/r1/`, requires `eld-rd-reviewer` pre-run verification before admission)
- **Execution Boundary Observed:** `0` Q0 child launches, `0` standalone Q0 interpreter invocations, `0` decisive units executed, `0` third-party/torch/CUDA imports, `@speed_root/WP-0047/gemini/decisive-01` absent.

---

## 1. Scientific Question, Mechanism Under Study, and Pre-Run Baseline

Before coordinator admission releases any live Stage-1a Q0 launch under an ordinary non-admin medium token (`RID == 8192`), two independent questions must be answered offline from frozen sources, static pins, and synthetic controls:

1. **Peer Verification (`e21cdcf3`):** Are `eld-rd-reviewer`'s frozen Stage-1a expectations (`profile.json`, `units.json`), independent checker (`tools/check.py`), bridge evaluator (`tools/bridge.py`), static intake (`intake/static-intake.json`), and synthetic controls (`F00`–`F31`, `R1`–`R4`, `R2b`, `XB1`–`XB4`) byte-verified, reproducible offline, free of host-path leaks, and free of live-execution false failures?
2. **Self-Audit & Export Portability (`a60c5e39` -> `3504b161`):** Does `eld-owner-probe`'s frozen Stage-1a candidate execute cleanly on CPython 3.12.10 Windows 11 NTFS without false conflicts, silently loose control qualification, or reviewer-export breakage, and does it emit every raw witness atom required for independent scoring by both scorers?

**Baseline:** Both roles froze pre-exposure expectations and tools blindly before viewing each other's commits (`a60c5e39`/`d643007c` for `eld-owner-probe`; `e21cdcf3` for `eld-rd-reviewer`). Neither role has launched any decisive Q0 unit (`0` of `5` scheduled cold units).

---

## 2. Independent Verification of `eld-rd-reviewer` Freeze (`e21cdcf3`)

All offline checks were executed read-only on `e21cdcf3` into a private temporary directory outside Git (`@speed_root/WP-0047/gemini/prereview-tmp-01`), with machine-readable evidence recorded in `docs/research/WP-0047/prereview/peer-verification.json`.

### 2.1 Observed Facts and Reproduction Results

| Verification Check | Observed Result | Classification |
|---|---|---|
| `manifest.json` SHA-256 verification | `83 / 83` files matched (`0` missing, `0` mismatched) | **Observed (exact)** |
| `tools/selftest.py` independent run | Exit `0`, byte-for-byte identical to published `results/selftest-02.json`: cases `32/32`, bridge `17/17`, routes `3/4` (`R2` honestly retained as non-single-cause frozen fixture) | **Observed (reproduced)** |
| `tools/check.py` on post-run `R2b_reused_instance_consistent` | Exit `0`, exact match with `fixtures/postrun-expected.json` (`u02=P`, `distinct_process_instances=M`, `stage1a_route_verdict=M`) | **Observed (reproduced)** |
| `postrun-expected-2.json` (`first_finding` regression on `F00`, `F02`, `F05`, `F18`) | `4 / 4` exact matches (`F18` returns `first_conflict = static.dist.closed_set_33::dist.count`, `first_finding = cpu.hash_effective::flags.bytes_warning`) | **Observed (reproduced)** |
| User / worktree / repo host-path hygiene across 83 files | `0` user, worktree, or repo host-path leaks (`63` files carry generic Windows system paths inside `static-intake.json`, `profile.json`, and fixtures) | **Observed** |
| Read-only `HKCU`/`HKLM` `PythonPath` cross-check | Confirmed independently by `r1/stage1a_supervisor.py`: `HKCU = ["@base/Lib", "@base/DLLs"]`, `HKLM` absent | **Observed (independent match)** |

### 2.2 Independent Pre-Exposure Convergence

Before exposure, `eld-owner-probe` (`a60c5e39`) and `eld-rd-reviewer` (`e21cdcf3`) independently converged on every core technical fact:

- **Static Intake & Pins:** `65 / 65` static pins identical (`0` diffs across base Python, venv launcher, `18` model files, `32` wheels, `5` runtime files, `6` WP-0043 closure files, `2` dev PDFs); `@venv/pyvenv.cfg` (`328` B, `351dd698...`), sole `.pth` `@venv/Lib/site-packages/distutils-precedence.pth` (`151` B, `2638ce9e...`), `0` customize/`._pth` files, `@base/Lib/site-packages` containing solely `pip 25.0.1`, and `33` closed venv distributions identical.
- **Old 31-Key Profile Incompatibility & Narrow Stage-1a Guard:** Both independently proved that the original 31-key child allowlist is jointly unsatisfiable with Stage-1a pure-stdlib startup (omitting `SETUPTOOLS_USE_DISTUTILS` triggers `_distutils_hack.add_shim()`), and both independently adopted `SETUPTOOLS_USE_DISTUTILS=stdlib` for Stage 1a only (`32` child / `33` launch keys) while preserving explicit non-waiving `M` visibility against the historical 31-key profile and declaring the delta in the Stage-1->2 bridge.
- **Control `c01` (`-I`) & 18 Typed Flags:** Both independently proved via inert non-Q0 probes that Windows CPython 3.12.10 still honors and consumes `__PYVENV_LAUNCHER__` under `-I`, still runs `distutils-precedence.pth` (suppressed by `SETUPTOOLS_USE_DISTUTILS=stdlib`), and flips **4** flags (`isolated`, `ignore_environment`, `hash_randomization`, `utf8_mode`) plus `interpreter_options` (all `18` typed `sys.flags`, `6` `sys.path`, `3` `meta_path`, and `3` protected members identical across both freezes).
- **WP-0046 Findings `R-F1`–`R-F6`:** Both independently adopted endpoint-predicated `XB1` bridge checks, `R-F2` custody scoped strictly to $I_r \cap E_r$, `R-F3` concrete expanded `PATH` replacing `%SystemRoot%`, `R-F4` relational OS-7 pass-through bound into the bridge, and `R-F6` per-origin keyed module/`sys.path`/distribution atoms.

---

## 3. Substantive Technical Findings & Disagreements on Peer Freeze (`e21cdcf3`)

Every finding below is backed by an explicit mechanism, counterexample, or offline test result. Final returns remain bound to each role's independent frozen schemas; none of these points waives a Stage-1a gate.

### Finding C-01: NT Kernel `DuplicateHandle` vs Two-Step `ReOpenFile` (`tools/check.py` L433–443, `plan.md` W3)

- **Claim & Model:** `tools/check.py` L433–443 simultaneously requires (i) read-view transfer before writer handle close (`transfer_at <= writer_closed_at`), (ii) scorer fresh open with `FILE_SHARE_READ` only (`scorer_share == "FILE_SHARE_READ"`, excluding `FILE_SHARE_WRITE`), and (iii) concurrent write rejection (`write_probe_error == 32`).
- **Disproved Mechanism (Observed on Windows 11 NTFS in `dev-smoke-01`):** A WP-0045-style `DuplicateHandle(SELF, writer, SELF, GENERIC_READ)` shares the underlying NT kernel `FILE_OBJECT` whose `WriteAccess` bit remains `TRUE` even though the handle's granted access mask is read-only. Consequently, while any duplicate of `writer` stays open, `CreateFileW(..., GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING)` (without `FILE_SHARE_WRITE`) fails deterministically with `WinError 32` (`ERROR_SHARING_VIOLATION`).
- **Constructive Resolution Used by `eld-owner-probe`:** Our two-step TOCTOU-free `ReOpenFile` transition creates a distinct read-only kernel `FILE_OBJECT` before closing `writer`, then transitions to a strict `FILE_SHARE_READ`-only `FILE_OBJECT`:
  1. `bridge = ReOpenFile(writer, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, 0)` at $t_{\text{bridge}}$ (strictly before `CloseHandle(writer)` at $t_{\text{close}}$, so $t_{\text{bridge}} < t_{\text{close}}$ with zero open-handle gap).
  2. `CloseHandle(writer)` at $t_{\text{close}}$ destroys the sole `WriteAccess=TRUE` `FILE_OBJECT`.
  3. `view = ReOpenFile(bridge, GENERIC_READ, FILE_SHARE_READ, 0)` at $t_{\text{view}}$ creates a strict `WriteAccess=0, ShareRead=1, ShareWrite=0, ShareDelete=0` `FILE_OBJECT`; `CloseHandle(bridge)` at $t_{\text{bridge\_close}}$ leaves `view` holding the file continuously until Process 2 duplicates `view` via `DuplicateHandle(child, view, SELF, GENERIC_READ)` before worker exit.
- **Verified Boundary Result (In-Process Unit Check on `r1/win_coop.py`):** Confirmed `bridge_opened_ns < closed_ns`, `fresh_read_exclusive` (`FILE_SHARE_READ` only) succeeds (`n_links == 1`, `NTFS`, exact SHA-256), and passive own-file `probe_write_denied` returns `32` (`ERROR_SHARING_VIOLATION`).
- **Scoring Mapping Note:** When translating our raw ledgers into `wp47-claude-obs/1`, `transfer_at` corresponds to `bridge_opened_ft` (creation of the read-only `FILE_OBJECT` prior to `writer_closed_at = closed_ft`), while `supervisor_held_from` corresponds to `supervisor-held.json` `pulled_ft` and `supervisor_held_until` corresponds to `supervisor-release.json` `released_ft`.

### Finding C-02: Live-Execution Landmine in `tools/check.py` L365–372 on CPython 3.12 `typing.io` / `typing.re`

- **Mechanism & Worked Counterexample:** In `tools/check.py` L367–368, any entry in `startup.modules` with `origin is None` emits `U` (`cpu.import_resolution::module.<name>.origin`). Running Claude's frozen `score_unit` on `F00_standard` augmented with `{"typing": "@base/Lib/typing.py", "typing.io": None, "typing.re": None}` flipped `F00_standard` from `P` to **`U`** with `missing_keys = ["cpu.import_resolution::module.typing.io.origin", "cpu.import_resolution::module.typing.re.origin"]`.
- **Empirical Cause (Observed in `dev-smoke-02`):** At initial startup (`cut1a-startup`, before importing `importlib.metadata`), `typing` is NOT loaded (`modules_initial` has zero `None`-origin entries). Importing stdlib `importlib.metadata` pulls in `@base/Lib/typing.py`, which dynamically inserts synthetic modules `typing.io` and `typing.re` into `sys.modules` with `__file__ = None` and `__spec__ = None`.
- **Operational Consequence:** Any adapter feeding `wp47-claude-obs/1` MUST pass the pre-metadata `modules_initial` snapshot (not `modules_post_metadata`) into `startup.modules`, or explicitly classify `typing.io`/`typing.re` as stdlib synthetic aliases of `@base/Lib/typing.py` as `stage1a_worker.py` does.

### Finding C-03: Concrete `PATH` Casing Disagreement (`WINDOWS` vs `Windows`)

- **Observed Fact:** Both `static-intake.json` (Claude) and our host inspection observed ordinary OS `SystemRoot` with uppercase `WINDOWS` (and `ComSpec` under uppercase `WINDOWS`). Claude's `profile.json` proposes mixed-case `Windows` in `path_concrete_proposal` (copied from `worker43.py` L192), whereas our `expand_stage1a_path(SystemRoot)` derives `<SystemRoot>\System32;<SystemRoot>` directly from the observed ordinary-user `SystemRoot` receipt.
- **Resolution Boundary:** Notice Claude's `tools/check.py` L471–480 compares `launch_env["PATH"]` and `child_env["PATH"]` against `admission.path_value` rather than hardcoding `path_concrete_proposal`. We recommend that coordinator admission bind `admission.path_value` to `expand_stage1a_path(SystemRoot)` from the actual ordinary-user session so `PATH` agrees verbatim in case with `os_passthrough_7["SystemRoot"]`.

### Finding C-04: Two-Way Bridge Comparison and Checker Coverage Differences

Running all `17` Claude bridge cases through Gemini's evaluator and all `13` Gemini bridge cases through Claude's `tools/bridge.py` produced:

- **Claude 17 cases on Gemini `v1` -> `14/17`; on Gemini `r1` -> `16/17`:**
  - `XB1j_preflight_not_passed` (`preflight.verdict == "U"`): Claude returned `U`; Gemini `v1` returned `M` (`DEFECT-V1-04`, fixed to `U` in `r1` under Kleene 3-valued logic).
  - `XB1h_scope_stage1a_deferred` (`scope == "1a"`): Claude returned `"deferred"`; Gemini `v1` assumed Stage-2 scope (`DEFECT-V1-04`, fixed in `r1`).
  - `XB1g_delta_without_predicates` (sole remaining difference, also `12/13` on Gemini -> Claude via `XB_unbound_delta_predicate`): Claude classifies a declared delta lacking predicates as `M` (`undeclared_predicate`, static-plan conflict) and skips checking whether its endpoints are missing; Gemini classifies it as `U` (`declared_delta_predicate_unbound`, unbound static predicate per `T8`) while still recording missingness of any unobserved endpoint. Both fail closed (neither can ever return `P`).
- **Additional Scope / Implementation Differences:**
  - Claude's `tools/bridge.py` supports only `"eq"` and `"eq_lease"` predicates (cannot express Stage-2 `in_set` such as `SETUPTOOLS_USE_DISTUTILS in {present('stdlib'), absent}` without pre-committing one choice) and treats explicit `{"state": "unobserved"}` as `M` rather than `U` (expects dict-key omission for unobserved).
  - Claude's `tools/check.py` does not verify per-distribution `origin_root == "@venv/Lib/site-packages"` in `ev_closed_33`, does not capture or audit OS-level `LOAD_DLL_DEBUG_EVENT` origins (`CUDA-ABSENT`/`TORCH-ABSENT` at the loader level), and checks route-level distinctness only over workers and `worker_identity` (not Process-2 supervisors). Conversely, Claude's `tools/check.py` enforces FILETIME birth bracketing, `suspend_count == 1`, `write_probe_error == 32`, `sys.path_hooks`, Process-2 `supervisor_env`, and `@model/.cache/*.metadata` revision witnesses — all of which we added as additive witness glue in `r1`.
  - On `R-F8`, Claude defers `P3`, `L3`, and `order_integrity` past Stage 1a; Gemini freezes canonical `order_integrity` for Stage 1a (`first_conflict = None` on invalid DAG, `M_integrity`) while deferring `P3` and `L3` to Stage 2.

### Finding C-05: Windows Kernel FILETIME Granularity Theorem (`call_ft_coarse <= CreateTime <= returned_ft_precise`)

- **Empirical Host Observation:** Sampling `GetSystemTimeAsFileTime` (coarse) and `GetSystemTimePreciseAsFileTime` (precise) across `10` intervals on this host showed $\text{precise}(t) - \text{coarse}(t) \in [+109, +2724]$ 100-ns ticks (up to ~15.6 ms depending on interrupt tick phase).
- **Proof of Unconditional Bracketing:** Let $C(t)$ and $P(t)$ denote coarse and precise FILETIME at wall instant $t$. Both are non-decreasing and satisfy $C(t) \le P(t)$ for every $t$. If `CreateProcessW` executes over $[t_1, t_2]$ and the NT kernel stamps `EPROCESS.CreateTime` at $t_c \in [t_1, t_2]$ using *either* $C(t_c)$ or $P(t_c)$, then:
  $$C(t_1) \le C(t_c) \le P(t_c) \le P(t_2).$$
  Therefore recording `call_ft_coarse` $= C(t_1)$ before `CreateProcessW` and `returned_ft_precise` $= P(t_2)$ immediately after guarantees `call_ft_coarse <= returned_instance[1] <= returned_ft_precise` unconditionally without false failures from coarse-vs-precise timer skew. (By contrast, stamping `t_before` with $P(t_1)$ can fail if `CreateTime` uses $C(t_c) < P(t_1)$.)

---

## 4. Self-Audit of Frozen `v1` (`a60c5e39`) and Separately Versioned `r1` Candidate (`3504b161`)

Line-by-line audit of our own frozen `v1` candidate (`a60c5e39` / `d643007c`) uncovered **four genuine defects** and **one operational witness glue bundle**. Every single one of the 17 original `v1` files in `docs/research/WP-0047/` has been preserved byte-for-byte untouched, and the fixes were published as a separately versioned candidate in `docs/research/WP-0047/r1/` at freeze commit `3504b161c92f824a66ea6eed3e36f3f31fb4b78e`:

1. **`DEFECT-V1-01` (Critical Live Bug — `v1/stage1a_worker.py` L34 & L634):** `[f"{type(f).__module__}.{type(f).__qualname__}" for f in sys.meta_path]` produced `["builtins.type", "builtins.type", "builtins.type"]` because CPython 3.12 `sys.meta_path` elements are class objects, not instances. Every live unit (`u01`–`c03`) in `v1` would have falsely failed `meta_path.{0,1,2}` with `M`. Fixed in `r1/stage1a_worker.py` via `_qual()` and verified in-process against live CPython 3.12.10 `sys.meta_path`, `sys.path_hooks`, and a mock instance finder.
2. **`DEFECT-V1-02` (Critical Scorer Qualification Hole — `v1/stage1a_scorer.py:score_run` L1625–1633):** `v1` `score_run` checked only `verdict == expected_verdict` (`P/P/M/U/M`), allowing a control unit failing for the wrong cause (e.g., `c01` launched with `-I` alone adding `flags.dont_write_bytecode`, or `c02` missing `token.worker` instead of `18` `flags.*`) to pass `route_qualified_stage1a = True`. Fixed in `r1/stage1a_scorer.py` via pure `evaluate_route_records()` enforcing exact `verdict`, `order_integrity`, `conflict_keys`, `missing_keys`, `first_conflict`, `first_finding`, and `5+5+14` distinctness; verified post-freeze by offline regressions `RQ1`–`RQ5` (all `5/5` exact).
3. **`DEFECT-V1-03` (Export / Reviewer Portability Bug — `v1/stage1a_supervisor.py:verify-manifest` L984–991 & `build_stage1a_artifacts.py` L26):** `v1` `verify-manifest` checked any `ready-plan.json` next to `--roots` against Gemini's SHA-256 (which fails on Claude's role-local `ready-plan.json`), and `v1` `build_stage1a_artifacts.py` failed outside the repository (`rc = 1` in `export-sim`). Fixed in `r1/stage1a_supervisor.py` (role-aware `ready-plan.json` verification) and `r1/build_stage1a_r1_artifacts.py` (`--repo` argument); verified post-freeze from standalone exported directory `export-r1` (`rc = 0` on `build --verify`, `eval-offline`, `verify-manifest`, and expected `rc = 3` on elevated `check-token`).
4. **`DEFECT-V1-04` (Kleene 3-Valued Logic & Scope — `v1/stage1a_scorer.py:eval_bridge_delta_v2` L373–376):** Fixed `preflight.verdict == "U"` from `M` to `U` and added `scope < 2` -> `"deferred"`; verified post-freeze by `XB1j_r1_preflight_U`, `XB1h_r1_scope_1a_deferred`, and `16/17` match on Claude's bridge suite.
5. **`OPERATIONAL-GLUE-V1-05` (Raw Witness Completeness & Control Alignment):** Added FILETIME birth bracketing (`call_ft_coarse` / `returned_ft_precise`), `ResumeThread` `suspend_count`, `debug_event_pids`/`create_events`, `flushed: True`, passive own-file `write_probe_error == 32`, `supervisor-release.json` overlap timestamps, `sys.path_hooks`, expanded `FORBIDDEN_LOADED_MODULES` (`setuptools`, `distutils`, `safetensors`, `tokenizers`), Process-2 `supervisor_os_7`, preflight `model_revision_witness` (18 `.metadata` files), `underscore_pth`, `registry_pythonpath`, `c01` `["-I", "-s", "-P", "-B", "-u"]` alignment, and non-waiving `original_register_compatibility` diagnostics. Total projected files per full 5-unit live run: `8` top-level + `79` per-unit = `87` files (vs `128` ceiling, `41` files headroom).

---

## 5. Post-Freeze Offline Verification of `r1` (`3504b161`)

Strictly after committing `3504b161c92f824a66ea6eed3e36f3f31fb4b78e`, all offline checks were executed and recorded in `docs/research/WP-0047/prereview/r1-offline-evidence.json`:

| Check (Post-Freeze against `3504b161`) | Repo Worktree | Standalone Export (`export-r1`) | Expected / Status |
|---|---|---|---|
| `r1/build_stage1a_r1_artifacts.py --verify` | `rc = 0`, `5/5` verified (`42` cases) | `rc = 0` (`--repo`), `5/5` verified | **PASS** |
| `r1/stage1a_scorer.py eval-offline` (`42` cases: `35` `v1` + `7` `r1`) | `rc = 0`, `42/42` exact matches (`0` mismatches) | `rc = 0`, byte-identical output | **PASS** |
| `r1/stage1a_scorer.py eval-wp46-bridge` (WP-0046 `XB1`–`XB4`) | `rc = 1`, `3/4` (`XB1`/`XB3`/`XB4` exact; `XB2` catches omitted declared delta `CUDA_VISIBLE_DEVICES`) | — | **Documented strictness** |
| Claude `17` bridge cases on `r1/stage1a_scorer.py` | `16 / 17` matches (sole diff: `XB1g` `U` vs `M`, both fail-closed) | — | **Verified** |
| `r1/stage1a_supervisor.py check-token` | `rc = 3` (refused elevated CLI `RID=12288, elevated=1, admin=True`) | `rc = 3` (identical refusal) | **PASS (gate active)** |
| `r1/stage1a_supervisor.py verify-manifest --roots <gemini>` | `rc = 0`, `10/10` frozen sources, `ready-plan.json` verified, `11` files hygiene-clean, `0` Q0 children | `rc = 0`, identical verification | **PASS** |
| In-process `_qual()` check (`DEFECT-V1-01`) | Exact 3 `meta_path`, exact 2 `path_hooks`, exact instance finder | — | **PASS** |
| In-process `win_coop.py` custody check (inert temp file, `0` children) | `flushed=True`, `bridge < close` (`ns` & `ft`), `fresh_read_exclusive` OK (`NTFS`, `n_links=1`, `share=1`), `write_probe_error == 32`, `coarse <= precise` | — | **PASS** |

---

## 6. Confirmed Private `ready-plan.json`, Checked Boundaries, and Outstanding Gates

- **Active Private Ready-Plan Path (Symbolic):** `@speed_root/WP-0047/gemini/ready-plan.json`
- **Active Private Ready-Plan SHA-256 (`r1`):** `112b5d53745c529a77762a146c09549c010b3dd29d96ad867f75e8e392bea04c` (pinned in `docs/research/WP-0047/r1/source-manifest-r1.json`, manifest SHA-256 `2a1dcc6ce5565bc90750c117d9f910fd54c3f59a2cd562663815c6edfd2f8c2b`)
- **Preserved Prior `v1` Private Ready-Plan Backup (Symbolic):** `@speed_root/WP-0047/gemini/ready-plan-v1-a60c5e39.json`, SHA-256 `db1690aca31f4b1a6113dccac546dd2ac1a70ba8446b1a1cdc097f9c3b16274b`
- **Public Symbolic Invocation Template:** `docs/research/WP-0047/r1/ready-plan-template-r1.json`
  - Supervisor entry: `@base/python.exe -I -S -B @source/r1/stage1a_supervisor.py run --roots @speed_root/WP-0047/<role>/roots.json --out @run_root`, `cwd = @worktree`, `timeout = 300`
  - Independent rescore entry: `@base/python.exe -I -S -B @source/r1/stage1a_scorer.py score-run --roots @speed_root/WP-0047/<role>/roots.json --run-dir @run_root`, `cwd = @worktree`, `timeout = 60`
  - Target output directory `@speed_root/WP-0047/gemini/decisive-01`: **verified non-existent (`decisive_01_exists = false`)**.
- **Checked Executable Boundaries:** Pure stdlib + Win32 `ctypes` only; `ordinary()` enforces `RID == 8192`, `elevated == 0`, `effective_admin == False` independently in Process 1, Process 2, and Process 3; `0` retries; `5` cold units; `300 s` wall / `240 s` preflight / `60 s` per-unit; `512 MiB` Job Object commit (`0x2200`); `32 MiB` output / `4 MiB` log / `128` files (`87` projected) / `2 GiB` initial / `1 GiB` during free disk; read-only handles held on frozen sources, `@base/python.exe`, `pyvenv.cfg`, and `distutils-precedence.pth`; `--out` strictly inside `@speed_root` and disjoint from all read-only roots.

### Outstanding Safety & Admission Issues Blocking Live Q0 Execution

1. **Peer Pre-Run Verification of `r1` (`3504b161`) Required:** Because `r1` fixes genuine defects (`DEFECT-V1-01`..`04`) and adds operational witness glue (`OPERATIONAL-GLUE-V1-05`) after the initial `v1` freeze, `eld-rd-reviewer` (Claude) must verify exact commit `3504b161c92f824a66ea6eed3e36f3f31fb4b78e` before admission.
2. **Medium-Token Live Runtime Unexercised Here:** The current interactive CLI runs elevated (`RID = 12288`, `elevated = 1`, `effective_admin = True`); `check-token` refuses execution (`rc = 3`). Actual medium-token (`RID = 8192`) invocation of `r1` belongs exclusively to `eld-coordinator`'s limited non-admin task launcher upon formal Stage-1a admission.
3. **Coordinator Binding of Concrete `PATH` Casing (`C-03`) and Stage-1a Scope:** Coordinator internal admission should record the exact concrete `PATH` string (`expand_stage1a_path(SystemRoot)` from the ordinary-user session, matching host `SystemRoot` casing) and confirm whether `eld-rd-reviewer`'s adapter maps `modules_initial` (avoiding `C-02` `typing.io`/`typing.re`) and `bridge_opened_ft` (`C-01`).
4. **Canonical Report Held:** `docs/agent-reports/eld-owner-probe/WP-0047/001_2026-11-28_research_eld-owner-probe.md` remains unwritten until after coordinator-admitted execution and independent review.
