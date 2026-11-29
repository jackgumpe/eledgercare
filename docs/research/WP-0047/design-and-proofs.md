# WP-0047 Stage 1a — Direct-Stock Pure-Stdlib CPU Rehearsal Design, Startup Audit, and Mathematical Proofs

| Field | Value |
| --- | --- |
| Role / Author | `eld-owner-probe` (Gemini 4 Neon (XHigh) via local `agy` CLI; `xhigh` requested; backend checkpoint not separately attested) |
| Repository / Branch / Base | `jackgumpe/eledgercare` / `research/wp-0047-stage1a` / reservation `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c` (parent `a7a4184062a3cddd90b067ea6bba81a5cfdeb0a5`) |
| Execution Scope | **Pre-run freeze ONLY** — Stage 1a pure-stdlib CPU rehearsal (`CUDA-ABSENT`, `TORCH-ABSENT`, `THIRD-PARTY-STARTUP-ABSENT`). **0 decisive Q0 units launched**; **0 Q0 children invoked**; **0 third-party imports**; Stage 1b/2/3 remain held. |
| Normative Companions | [`win_coop.py`](win_coop.py), [`stage1a_worker.py`](stage1a_worker.py), [`stage1a_scorer.py`](stage1a_scorer.py), [`stage1a_supervisor.py`](stage1a_supervisor.py), [`build_stage1a_artifacts.py`](build_stage1a_artifacts.py), [`register-wp0047-stage1a.json`](register-wp0047-stage1a.json), [`expected-live-schema.json`](expected-live-schema.json), [`offline-cases.json`](offline-cases.json), [`offline-expected.json`](offline-expected.json), [`ready-plan-template.json`](ready-plan-template.json), [`source-manifest.json`](source-manifest.json), [`dev-error-log.md`](dev-error-log.md) |
| Independence Boundary | Authored independently by `eld-owner-probe` before seeing `eld-rd-reviewer` WP-0047 work. Requires independent non-author review (`Rev_1a`) and coordinator internal admission before any live Q0 launch. |

---

## 1. Scientific Question, Mechanism Under Study, and Baseline Evidence

### 1.1 Question and Mechanism
Can a frozen, pure-stdlib, ordinary-user Windows supervision and self-contained worker layer launch the pinned base CPython 3.12.10 executable (`@base/python.exe`, SHA-256 `4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a`) directly via `CreateProcessW(0x08000006)` onto the unmodified Q0 virtual environment (`@venv`)—eliminating the `@venv/Scripts/python.exe` redirector hop while stopping strictly before any third-party startup hook, `torch` import, or CUDA access—and qualify all five scheduled cold units (`u01`, `u02`, `c01`, `c02`, `c03`) with exact expected verdicts **`P / P / M / U / M`**, continuous NTFS original-file custody across every member, and zero unresolved obligations in the Stage-1a scoped plan $\Pi_{1a}$?

### 1.2 Baseline Evidence (Strictly Separated From Prospective Stage-1a Execution)
- **WP-0043 historical stock (`M`):** Two cold `@venv/Scripts/python.exe` runs completed 8 calls through EOS and verified 15 score vectors, but failed formal runtime identity (`M`, `0/1` qualified pairs, `0/5` rows) because `sys.orig_argv[0]` reported `@base/python.exe` against `@venv/Scripts/python.exe`. Unchanged `worker43.py` cannot reach Stage 1a.
- **WP-0045 direct inert CPU (`4/4`):** Four ordinary-user cooperative direct launches qualified on a 4-byte `-I -S -B` inert worker with `DuplicateHandle` + `FILE_SHARE_READ | FILE_SHARE_WRITE` fresh opens. By Paper I Theorem 1 Corollary, inert `-I -S -B` execution transfers **zero** dynamic evidence to stock flags, Q0 `@venv` resolution, `.pth` execution, or closed distribution isolation.
- **WP-0046 Stage 0 disposition (`disposition.json`):** Core Paper I Theorems 1–5 stood with targeted amendments (`corrigenda-r1.md` C1–C9); `register-r2.json` carried 170 obligations (`105` in $\Pi_{1a}$: `96` `bound_static_rule`, `5` pending, `4` hard-unbound). Stage 1a was held on those `4` hard-unbound items, `5` pending items, and open findings `R-F1`–`R-F9` (notably `R-F1` / `XB1`, where `controls_r2.py` returned false `P` instead of required `M`).
- **WP-0047 coordinator intake (`roots-commitments.json`):** Static Q0 intake surfaced `@venv/pyvenv.cfg` (`328` B, SHA-256 `351dd6985511bbb43411276eec21b5fefbb9b6d73c0b3011612462d91e280655`) and `@venv/Lib/site-packages/distutils-precedence.pth` (`151` B, SHA-256 `2638ce9e2500e572a5e0de7faed6661eb569d1b696fcba07b0dd223da5f5d224`), whose default branch imports third-party `_distutils_hack` at Python startup under the historical 31-key environment.

---

## 2. Claim 1 — Startup Audit, Original 31-Key Incompatibility, and Narrow `SETUPTOOLS_USE_DISTUTILS=stdlib` Guard

### 2.1 Observed Read-Only Static Startup Inputs (0 Q0 Children Launched)
Direct read-only static inspection of `@base`, `@venv`, and current-user site-packages established:

| Startup Input / Path | Observed Read-Only Fact | Digest / Size | Reachable Under `-s -P -B -u`? | Reachable Under `c01` (`-I -B -u`)? |
| --- | --- | --- | --- | --- |
| `@base/python.exe` | Pinned CPython 3.12.10 x64 | `4d6f5f81...` (`104,952` B) | Yes (direct image) | Yes (direct image) |
| `@venv/Scripts/python.exe` | Unmodified Q0 venv launcher (NOT executed) | `0b471133...` (`274,424` B) | Path label in `__PYVENV_LAUNCHER__` only | Path label in `__PYVENV_LAUNCHER__` only |
| `@venv/pyvenv.cfg` | `home=@base`, `include-system-site-packages=false`, `version=3.12.10`, `executable=@base/python.exe` | `351dd698...` (`328` B; matches `roots-commitments.json`) | Yes (parsed by `getpath` & `site.venv`) | **Yes** (verified on inert probe: Windows `-I` still honors `__PYVENV_LAUNCHER__`) |
| `@venv/Lib/site-packages/distutils-precedence.pth` | Sole `.pth` file across `@venv` and `@base`: `import os; var = 'SETUPTOOLS_USE_DISTUTILS'; enabled = os.environ.get(var, 'local') == 'local'; enabled and __import__('_distutils_hack').add_shim();` | `2638ce9e...` (`151` B; matches `roots-commitments.json`) | Yes (executed twice by `site.venv` L551 and `site.main` L623) | **Yes** (still executed by `site.venv`/`site.main` because `-I` honors `__PYVENV_LAUNCHER__` and does not pass `-S`) |
| Recursive `*.pth`, `*._pth`, `*sitecustomize*`, `*usercustomize*` under `@base` | **Empty set (`0` files)** | — | None exist | None exist |
| Recursive `*sitecustomize*`, `*usercustomize*` under `@venv` | **Empty set (`0` files)** | — | None exist | None exist |
| `@base/pyvenv.cfg` & `@base-parent/pyvenv.cfg` | Both **ABSENT** | — | Absent | Absent |
| `@base/Lib/site-packages` | `pip` (`pip-25.0.1.dist-info`), `README.txt` (`121` B), `0` `.pth` files | — | Excluded (`include-system-site-packages=false`) | Excluded (`include-system-site-packages=false`) |
| `@user_site` | `pypdf` (`pypdf-6.16.2.dist-info`), `0` `.pth`, `0` `*customize*` | — | Excluded (`-s`, `PYTHONNOUSERSITE=1`, `ENABLE_USER_SITE=False`) | Excluded (`-I` sets `no_user_site=1`, `ENABLE_USER_SITE=False`) |

### 2.2 Proof of Old 31-Key Profile Incompatibility & Assessment of Narrow `SETUPTOOLS_USE_DISTUTILS=stdlib` Guard
- **Definitions:** Let $\mathcal{E}_{31}$ be the historical WP-0043 closed 31-key child allowlist (`7` OS pass-through + `24` explicit keys, `SETUPTOOLS_USE_DISTUTILS` $\notin \mathcal{E}_{31}$). Let $\mathcal{E}_{32} = \mathcal{E}_{31} \cup \{\texttt{SETUPTOOLS\_USE\_DISTUTILS}\}$ with binding $e_{\rm launch}[\texttt{SETUPTOOLS\_USE\_DISTUTILS}] = e_{\rm child}[\texttt{SETUPTOOLS\_USE\_DISTUTILS}] = \mathsf{present}(\texttt{"stdlib"})$, giving $|\mathrm{dom}(e_{\rm launch})| = 33$ (including launch-only `__PYVENV_LAUNCHER__`) and $|\mathrm{dom}(e_{\rm child})| = 32$.
- **Incompatibility of $\mathcal{E}_{31}$ (Proved from static `.pth` source + `site.py` L205–206):** Under $\mathcal{E}_{31}$ with `site` enabled (`no_site == 0`) and unmodified `@venv`, `site.addpackage` executes line 1 of `distutils-precedence.pth`. Because `SETUPTOOLS_USE_DISTUTILS` is absent from `os.environ`, `os.environ.get('SETUPTOOLS_USE_DISTUTILS', 'local')` returns `'local'`, so `enabled == True`, forcing `__import__('_distutils_hack').add_shim()` during startup. This imports third-party package `_distutils_hack` (`setuptools 80.9.0`) and appends `DistutilsMetaFinder` to `sys.meta_path`, violating Stage 1a's zero-third-party-startup invariant. Thus $\mathcal{E}_{31}$ is **strictly incompatible** with Stage 1a under unmodified `@venv` and `no_site == 0`.
- **Sufficiency of $\mathcal{E}_{32}$ across ALL startup paths (including `c01` `-I`):**
  1. *Standard units (`u01`, `u02`, `c02`, `c03`, `-s -P -B -u`):* `os.environ.get('SETUPTOOLS_USE_DISTUTILS', 'local')` returns `'stdlib' != 'local'`, so `enabled == False` on both `site.venv()` and `site.main()` passes. Zero third-party imports occur; `sys.meta_path` retains only the 3 stdlib finders.
  2. *Wrong-flags control (`c01`, `-I -B -u`):* Inert non-Q0 probing (`dev-inert-probe-01`, recorded outside the 5-unit count) established that on Windows CPython 3.12.10, `-I` sets `isolated=1, ignore_environment=1, hash_randomization=1, utf8_mode=0` **yet still consumes `__PYVENV_LAUNCHER__` and activates `@venv`**. Crucially, `-I` instructs CPython's interpreter to ignore `PYTHON*` variables; it does **not** strip `os.environ`. Therefore `os.environ.get('SETUPTOOLS_USE_DISTUTILS', 'local')` STILL returns `'stdlib'`, `enabled == False`, and `_distutils_hack` is STILL suppressed in `c01`. (Under `utf8_mode=0`, `encodings.cp1252` loads from `@base/Lib/encodings/cp1252.py`, which is pure stdlib.)
  3. *Windows environment key-casing audit (`dev-inert-probe-01` & `dev-smoke-02`):* Python's `os.environ` uppercases all keys on Windows (`COMSPEC`, `SYSTEMROOT`, `WINDIR`), whereas Win32 `GetEnvironmentStringsW()` preserves the exact mixed-case keys supplied to `_winapi.CreateProcess`. The worker captures BOTH, and `stage1a_scorer.py` verifies exact 32-key bijection on both views without monkeypatching or masking.
- **Explicit Stock-Equivalence Distinction:** `SETUPTOOLS_USE_DISTUTILS` is NEVER silently treated as equivalent to historical $\mathcal{E}_{31}$. It is logged as predeclared deviation `DEV-01`, carried as a dedicated Stage-1a obligation (`cpu.env.SETUPTOOLS_USE_DISTUTILS`), and registered as an explicit endpoint-predicated delta in the Stage-1→2 bridge (`stage1: present("stdlib")` vs `stage2: reviewed present("stdlib") or absent`).
- **Falsifier:** In live Stage 1a, if `_distutils_hack` appears in `sys.modules`, or `sys.meta_path` deviates from the 3 stdlib finders, or any loaded module originates under `@venv/Lib/site-packages`, `@base/Lib/site-packages`, or `@user_site`, or any `LOAD_DLL_DEBUG_EVENT` originates outside `@system_root/` and `@base/`, Stage 1a immediately returns `M` with the exact failing per-origin key (`R-F6`).

---

## 3. Claim 2 — Offline Logical Repair of `R-F1` / `XB1` (Endpoint-Predicated Bridge $\Delta(e_1, e_2)$)

### 3.1 Baseline Defect and Proposed Equations
Let $P_{\rm proj} = \mathrm{dom}(\mathrm{proj}_1) \cup \mathrm{dom}(\mathrm{proj}_2) \cup D$ be the set of bridge keys where $\mathrm{proj}_1, \mathrm{proj}_2 : \mathcal{K} \to \{\mathsf{present}(v), \mathsf{absent}, \unk\}$ are the early (Stage-1) and late (Stage-2) projections, and $D \subseteq \mathcal{K}$ is the set of declared permitted-delta keys.

- **Baseline (`WP-0046 controls_r2.py:eval_bridge_delta` L463 — DEFECTIVE):**
  $$X_{\rm base}(k) = \begin{cases} \{\texttt{bridge.}k\} & \text{if } v_1 \neq \unk \land v_2 \neq \unk \land v_1 \neq_{\rm strict} v_2 \land k \notin D, \\ \varnothing & \text{otherwise.} \end{cases}$$
  *Failure witness (`XB1`):* With $D = \{\texttt{CUDA\_VISIBLE\_DEVICES}\}$, $v_1 = \mathsf{present}(\texttt{"GPU-X"})$, $v_2 = \mathsf{present}(\texttt{"GPU-Y"})$, $k \in D$ bypassed all checks, producing false `verdict = "P"`, `joined = True`.

- **Proposed Endpoint-Predicated Bridge (`stage1a_scorer.py:eval_bridge_delta_v2`):**
  Every declared delta $k \in D$ MUST carry a frozen endpoint predicate specification $\Pi_k = (\Phi_k^{(1)}, \Phi_k^{(2)}, \Psi_k^{(1,2)})$ where $\Phi_k^{(i)} : \{\mathsf{present}(v), \mathsf{absent}\} \to \{0, 1\}$ validates endpoint $i \in \{1, 2\}$ and optional $\Psi_k^{(1,2)}$ validates the pair. Evaluate every $k \in P_{\rm proj}$ conjunct-wise:
  $$U_{\rm end}(k) = \{(\texttt{bridge.}k, \texttt{early}) : v_1 = \unk\} \cup \{(\texttt{bridge.}k, \texttt{late}) : v_2 = \unk\}$$
  - For $k \notin D$:
    $$X(k) = \{\texttt{bridge.}k : v_1 \neq \unk \land v_2 \neq \unk \land v_1 \neq_{\rm strict} v_2\}, \qquad U(k) = U_{\rm end}(k).$$
  - For $k \in D$ with **unbound** $\Pi_k$ ($\Pi_k = \bot$): fail closed:
    $$X(k) = \varnothing, \qquad U(k) = U_{\rm end}(k) \cup \{\texttt{bridge.}k\texttt{.predicate}\}.$$
  - For $k \in D$ with **bound** $\Pi_k$:
    $$X(k) = \{(\texttt{bridge.}k, \texttt{early}) : v_1 \neq \unk \land \neg\Phi_k^{(1)}(v_1)\} \cup \{(\texttt{bridge.}k, \texttt{late}) : v_2 \neq \unk \land \neg\Phi_k^{(2)}(v_2)\} \cup \{(\texttt{bridge.}k, \texttt{joint}) : v_1, v_2 \neq \unk \land \neg\Psi_k^{(1,2)}(v_1, v_2)\}$$
    $$U(k) = U_{\rm end}(k), \qquad V_{\rm bridge} = V\Bigl(\bigcup_k X(k) \cup X_{\rm gate},\; \bigcup_k U(k) \cup U_{\rm gate}\Bigr) \quad (\MM < \UU < \PP).$$

### 3.2 Soundness Proof, Worked Examples, and Boundary Cases
- **Theorem (Endpoint-Predicated Bridge Soundness):** Under the proposed equation:
  1. *No declared-delta bypass:* If $k \in D$ and $\Pi_k = \bot$, then $\texttt{bridge.}k\texttt{.predicate} \in U(k)$, so $V_{\rm bridge} \neq \PP$ (fails closed to $\UU$ or $\MM$).
  2. *Endpoint exactness:* If $k \in D$ with bound $\Pi_k$, then $V_{\rm bridge} = \PP$ implies $v_1 \neq \unk \land v_2 \neq \unk \land \Phi_k^{(1)}(v_1) \land \Phi_k^{(2)}(v_2) \land \Psi_k^{(1,2)}(v_1, v_2)$.
  3. *Missing + mismatch non-masking:* Suppose $v_1 \neq \unk$ with $\neg \Phi_k^{(1)}(v_1)$ and $v_2 = \unk$ (or symmetrically $v_1 = \unk$ and $v_2 \neq \unk$ with $\neg\Phi_k^{(2)}(v_2)$). Because $X(k)$ evaluates $\Phi_k^{(1)}(v_1)$ independently of whether $v_2 = \unk$, BOTH $(\texttt{bridge.}k, \texttt{early}) \in X(k)$ AND $(\texttt{bridge.}k, \texttt{late}) \in U(k)$ hold; since $\MM < \UU < \PP$, $V_{\rm bridge} = \MM$ while retaining the missing diagnostic. $\square$
- **Worked Discriminators (frozen in `offline-cases.json` / `offline-expected.json` before execution):**
  - *Legitimate change (`XB4_legit_cuda_change`):* $v_1 = \mathsf{present}(\texttt{""})$, $v_2 = \mathsf{present}(\texttt{"GPU-Y"})$ $\Rightarrow$ `P`, `joined = True`.
  - *Wrong early (`XB1_orig_wrong_early`, `XB_wrong_early_absent`):* $v_1 = \mathsf{present}(\texttt{"GPU-X"})$ or $\mathsf{absent}$, $v_2 = \mathsf{present}(\texttt{"GPU-Y"})$ $\Rightarrow$ `M`, `endpoint_violations = ["early"]`.
  - *Wrong late (`XB_wrong_late_empty`, `XB_wrong_late_absent`):* $v_1 = \mathsf{present}(\texttt{""})$, $v_2 = \mathsf{present}(\texttt{""})$ or $\mathsf{absent}$ $\Rightarrow$ `M`, `endpoint_violations = ["late"]`.
  - *Wrong both (`XB_wrong_both`):* $v_1 = \mathsf{present}(\texttt{"GPU-X"})$, $v_2 = \mathsf{present}(\texttt{""})$ $\Rightarrow$ `M`, `endpoint_violations = ["early", "late"]`.
  - *Missing + mismatch (`XB_missing_plus_mismatch_late_unobs`, `XB_missing_plus_mismatch_early_unobs`):* `M`, BOTH `conflict_keys = ["bridge.CUDA_VISIBLE_DEVICES"]` AND `missing_keys = ["bridge.CUDA_VISIBLE_DEVICES"]`.
  - *Unbound predicate (`XB_unbound_delta_predicate`):* `U`, `missing_keys = ["bridge.UNBOUND_CUSTOM_DELTA.predicate"]`.
  - *`SETUPTOOLS_USE_DISTUTILS` guard bridge (`XB_setuptools_guard_legit` $\to$ `P`, `XB_setuptools_guard_wrong_early` $\to$ `M`).*
- **Operational Scope:** `eval_bridge_delta_v2` is verified offline in WP-0047 Stage 1a (including against WP-0046's unchanged `final-cases.json` `XB1`–`XB4` $\to$ `4/4` required matches); live Stage-1→2 joining executes only if Stage 1b and Stage 2 are separately authorized.

---

## 4. Claim 3 — Cooperative Two-Step `ReOpenFile` Custody Chain and `R-F2` $M_{\rm chk} = I_r \cap E_r$

### 4.1 NT Kernel Discovery and Transition Proof
In WP-0045, the worker opened `writer` with `GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ`, called `DuplicateHandle(GENERIC_READ)`, closed `writer`, and the scorer opened `CreateFileW(GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE)`. When tightened in WP-0047 pre-freeze testing (`dev-smoke-01`) to scorer `FILE_SHARE_READ`-only, `CreateFileW` failed with `ERROR_SHARING_VIOLATION (32)` because `DuplicateHandle` shares the underlying NT kernel `FILE_OBJECT`, whose `WriteAccess` flag remains `TRUE` until all duplicated handles close (recorded in [`dev-error-log.md`](dev-error-log.md) #1).

- **Proposed Two-Step TOCTOU-Free `ReOpenFile` State Machine (per protected member $m \in E_r$):**
  1. $S_0 \to S_1$: Worker calls `writer = CreateFileW(m, GENERIC_READ|GENERIC_WRITE, FILE_SHARE_READ, CREATE_NEW)` — kernel `FILE_OBJECT` $F_w$ has `(Read=1, Write=1, Del=0, ShareR=1, ShareW=0, ShareD=0)`. Writes all bytes and calls `FlushFileBuffers(writer)`.
  2. $S_1 \to S_2$: Worker calls `bridge = ReOpenFile(writer, GENERIC_READ, FILE_SHARE_READ|FILE_SHARE_WRITE, 0)` — creates a distinct kernel `FILE_OBJECT` $F_b$ (`Read=1, Write=0, Del=0, ShareR=1, ShareW=1, ShareD=0`) directly from handle `writer` with **zero path re-lookup**.
  3. $S_2 \to S_3$: Worker calls `CloseHandle(writer)` — destroys $F_w$, removing the sole `Write=1` `FILE_OBJECT` in the kernel.
  4. $S_3 \to S_4$: Worker calls `view = ReOpenFile(bridge, GENERIC_READ, FILE_SHARE_READ, 0)` — creates kernel `FILE_OBJECT` $F_v$ (`Read=1, Write=0, Del=0, ShareR=1, ShareW=0, ShareD=0`) directly from `bridge` with zero path re-lookup.
  5. $S_4 \to S_5$: Worker calls `CloseHandle(bridge)` — destroys $F_b$. From $S_5$ onward, the ONLY live `FILE_OBJECT` on $m$ is $F_v$.
  6. $S_5 \to S_6 \to S_7$: Supervisor pulls `DuplicateHandle(worker, view, GENERIC_READ)` before worker closes `view`; seals HMAC-SHA256 inventory receipt $I_r$ while holding `view`; outer scorer pulls `DuplicateHandle(supervisor, view, GENERIC_READ)` before supervisor exits; scorer performs `fresh_read_exclusive(m)` with `CreateFileW(m, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING)` (**NO `FILE_SHARE_WRITE`, NO `FILE_SHARE_DELETE`**), verifying `nNumberOfLinks == 1`, `NTFS`, matching `(volume_serial, file_index)` across all 8 chain points, and exact SHA-256 to EOF.
- **Discrete Invariant Proof (within cooperative ordinary-user scope):**
  - *Zero unlink/rename gap:* Across $S_1 \dots S_7$, at least one open handle on the same NTFS `(volume_serial, file_index)` carries `ShareD = 0` (`writer` in $S_1..S_2$, `bridge` in $S_2..S_4$, `view`/duplicates in $S_4..S_7$). Therefore no delete or rename can succeed at any instant in $[t_{\rm create}, t_{\rm read}]$.
  - *Strict post-finalization read-only lock:* From $S_5$ onward ($F_w$ and $F_b$ closed, $F_v$ held with `Write=0, ShareW=0, ShareD=0`), any `GENERIC_WRITE` open or `DELETE` open fails with `ERROR_SHARING_VIOLATION (32)` (verified empirically on `dev-smoke-01`), while `fresh_read_exclusive(m)` (`FILE_SHARE_READ` only) succeeds AND still rejects any leaked open `Write=1` handle with `WinError 32`!
  - *Explicit trust boundary:* During the microsecond cooperative transition $S_3 \to S_4$ (`bridge` open with `ShareW=1`), this protocol relies on the stated cooperative ordinary-user trust boundary (excluding adversarial same-user nonparticipants, per `assignment.md` and `WP-0045/disposition.json`).
- **R-F2 Custody Scope ($M_{\rm chk} = \{k \in I_r : E_r = \unk \lor k \in E_r\}$):** On `c03` (`E_r = [cut1a-metadata.json, cut1a-startup.json, rehearsal-payload.bin]`, `I_r = R_r = [cut1a-metadata.json, cut1a-startup.json]`), custody runs strictly over $M_{\rm chk} = I_r \cap E_r$, emitting exact conflict `inventory.omit:rehearsal-payload.bin` (`M`) with `missing_keys = []` (eliminating WP-0046 `controls_r2.py`'s spurious `member.rehearsal-payload.bin.record` `U`). When $E_r = \unk$ (`XC2`), $M_{\rm chk} = I_r$ still catches failing sealed members.

---

## 5. Resolution of All 105 $\Pi_{1a}$ Obligations, `R-F2`–`R-F9`, `P3`/`L3`/Order Conventions, and Projected Counts

### 5.1 Complete Disposition of `R-F1` through `R-F9`
| Finding | Disposition in WP-0047 Stage 1a | Concrete Code / Register Locator |
| --- | --- | --- |
| `R-F1` | **Resolved offline** (endpoint-predicated bridge fixing `XB1` 3/4 $\to$ 4/4 + 13 bridge discriminators) | `stage1a_scorer.py:eval_bridge_delta_v2`, `offline-cases.json` |
| `R-F2` | **Resolved in live + offline scorer** ($M_{\rm chk} = I_r \cap E_r$, zero spurious `U` on `c03`/`XI1`) | `stage1a_scorer.py:eval_inventory_v2`, `score_unit` |
| `R-F3` | **Resolved** (`expand_stage1a_path(SystemRoot)` replaces literal `%SystemRoot%` template) | `stage1a_scorer.py:expand_stage1a_path`, `register-wp0047-stage1a.json` |
| `R-F4` | **Resolved** (7 OS pass-through keys reclassified `bound_relational_with_bridge_projection` and exported to bridge) | `stage1a_supervisor.py:_build_os_passthrough_receipt`, `register-wp0047-stage1a.json` |
| `R-F5` | **Resolved** (`Pi_3` separates strict `hard_unbound_strict_prefix_count = 9` from `deferred_stage3_in_scope_count = 2`) | `build_stage1a_artifacts.py:build_register`, `RF5_assess_pi3_unbound_vs_deferred` |
| `R-F6` | **Resolved** (all legacy aggregate booleans removed from `cpu.import_resolution`; per-origin atoms for every `sys.path[i]`, `meta_path[i]`, `module.<m>.origin`, `dll.<i>.<name>`, `dist.<name>`, `forbidden_spec.<m>`, `forbidden_module.<m>`, `runtime_file.<rel>`) | `stage1a_worker.py`, `stage1a_scorer.py:eval_import_resolution_v2`, `score_unit` |
| `R-F7` | **Resolved wording** (`g = 618..622` 0-based last consumed index, `n = g+1 = 619..623` history length, `2,935` starts) | `register-wp0047-stage1a.json` (Stage-2 archive reference note) |
| `R-F8` | **Stage-1a canonical order-integrity schema frozen** (`order_integrity: None | "malformed" | "reflexive" | "cyclic"`, `order.integrity` `M_integrity` conflict, `first_conflict = first_finding = None` when non-DAG); **`P3` (`X_oob`) and `L3` (empty-view bound) explicitly deferred to Stage 2** (`CUDA-ABSENT`, 0 score vectors / 0 tensors in Stage 1a; both modes verified offline) | `stage1a_scorer.py:make_return`, `eval_order_integrity_v2`, `eval_score_phase_stage2_deferred`, `eval_layout_stage2_deferred` |
| `R-F9` | **Split cleanly by stage:** Stage-1a prospective hypotheses (`__PYVENV_LAUNCHER__` on real Q0 `@venv` + `SETUPTOOLS_USE_DISTUTILS=stdlib` zero-third-party startup) ready for live execution after `Rev_1a` + admission; Stage-1b (`torch` CPU DLLs) and Stage-2 (CUDA debugger attach/detach, `tf32`/`cudnn_tf32`/`deterministic`/`autocast`) remain held | `register-wp0047-stage1a.json`, `expected-live-schema.json` |

### 5.2 Obligation & Projected Numerical Accounting
- **Register progression (WP-0046 `r2` $\to$ WP-0047 Stage 1a):**
  - Preserved original keys: `118 / 118` (exact key order).
  - Inherited WP-0046 extended obligations: `52`; added WP-0047 narrow startup guard: `+1` (`cpu.env.SETUPTOOLS_USE_DISTUTILS`) $\Rightarrow$ `171` total obligations (`Stage 0: 7`, `Stage 1a: 99`, `Stage 1b: 2`, `Stage 2: 61`, `Stage 3: 2`).
  - **$\Pi_{1a}$ (`105` inherited + `1` guard = `106` total):** `105` `bound_static_rule` + `1` `bound_relational_with_bridge_projection` (`cpu.env.cache_and_os_keys_18`) = **`0` hard-unbound**, **`0` unaddressed pending**. All 4 WP-0046 hard-unbound keys (`cpu.entry.coordinator_roots_manifest`, `cpu.entry.stage1a_source_pin`, `static.venv.pyvenv_cfg`, `static.venv.pth_inventory`) and all 5 pending keys (`cpu.route_rehearsal`, `cpu.original_inventory`, `cpu.import_resolution`, `cpu.controls.stage1a_3_live_controls`, `limits`) are bound.
  - **Out-of-scope deferred (`65` obligations):** Stage 1b (`2`), Stage 2 (`61`, `8` hard-unbound), Stage 3 (`2`, `deferred_stage3`).
  - **Observed live rows right now:** `0 / 171`.
- **Projected Stage-1a live counts (frozen in `expected-live-schema.json`):** `5` cold units (`u01`, `u02`, `c01`, `c02`, `c03`), `0` retries, `5` distinct supervisor instances, `5` distinct worker instances, `14` distinct NTFS protected member objects (`3 + 3 + 3 + 3 + 2`), `33` launch / `32` child env keys, `18` typed `sys.flags`, `6` ordered `sys.path` entries, `3` `sys.meta_path` stdlib finders, `33` closed distributions, `3` forbidden absent specs, `5` runtime files, `18` model files (`6.24 GiB`), `32` wheels (`1.84 GiB`), `6` WP-0043 closure files, `2` dev PDFs, `1` `.pth` file under `@venv`, `0` under `@base`.

### 5.3 Distinction Between Dropped Flag Observation (`c02`) and Deliberate Intervention (`c01`)
- In the **case-blind scorer (`stage1a_scorer.py:score_unit`)**, unit identity and `control_kind` are NEVER inspected by the scoring predicate:
  - `c01` launches with `-I -B -u` (deliberate launch intervention), causing CPython to produce wrong effective flags (`isolated=1, ignore_environment=1, hash_randomization=1, utf8_mode=0`) and wrong `orig_argv` $\Rightarrow$ **`verdict = "M"`**, `conflict_keys = ["command.orig_argv", "flags.hash_randomization", "flags.ignore_environment", "flags.isolated", "flags.utf8_mode"]`, `missing_keys = []`, `first_conflict = ["command.orig_argv"]`.
  - `c02` launches with **unmodified** `-s -P -B -u` and identical 33-key `e_launch`, and its observation cut sets `capture_sys_flags = False`, writing `sys_flags: {"state": "unobserved"}` in the protected original `cut1a-startup.json` $\Rightarrow$ **`verdict = "U"`**, `conflict_keys = []`, `missing_keys = [all 18 flags.<k>]`, `first_finding = [15 minimal flags under causal DAG]`.
  - `c03` launches with **unmodified** `-s -P -B -u` and omits `rehearsal-payload.bin` from BOTH `I_r` and `R_r` while independent `E_r` requires all 3 members $\Rightarrow$ **`verdict = "M"`**, `conflict_keys = ["inventory.omit:rehearsal-payload.bin"]`, `missing_keys = []`, `first_conflict = ["inventory.omit:rehearsal-payload.bin"]`.

---

## 6. Prospective Qualification Hypothesis & Smallest Discriminating Experiment

- **$\mathsf{Hyp}_{1a}$ (Prospective — NOT yet executed):**
  - *Comparator:* Frozen `expected-live-schema.json` (derived 18 typed `sys.flags`, closed 33-launch / 32-child env with `SETUPTOOLS_USE_DISTUTILS=stdlib` and `expand_stage1a_path(SystemRoot)`, Q0 33-dist / 3-forbidden-absent / 5-runtime / 18-model / 32-wheel / 6-closure / 2-PDF / `pyvenv.cfg` / `distutils-precedence.pth` pins, per-origin stdlib module & DLL containment, and continuous 3-hop `ReOpenFile` + `FILE_SHARE_READ`-only NTFS custody).
  - *Evaluation unit & denominator:* `5` serial cold units (`u01`, `u02`, `c01`, `c02`, `c03`), `0` retries; report `P`, `M`, `U`, and unattempted counts separately alongside per-unit durations, errors, and ceilings.
  - *Decision rule:* Stage 1a route qualifies iff `5/5` units complete within ceilings under ordinary non-admin medium tokens (`RID=8192, elevated=0, admin=False`), match exact expected verdicts `P / P / M / U / M` and exact expected conflict/missing frontiers, produce `5` distinct supervisors, `5` distinct workers, and `14` distinct NTFS member objects, AND are independently reproduced by `eld-rd-reviewer` (`Rev_1a` + separate 5-unit run).
  - *Falsifiers:* Any `M`/`U` on `u01`/`u02` (e.g., `__PYVENV_LAUNCHER__` failing on real Q0 `@venv`, `_distutils_hack` loading despite `SETUPTOOLS_USE_DISTUTILS=stdlib`, extra distribution beyond 33, stray module/DLL origin, custody handle gap), any control returning a wrong verdict or missing/conflict set, or any ceiling/token failure.
  - *Explicitly unmeasured in Stage 1a:* `torch` import, Windows PyTorch 2.13 CPU DLLs (`Stage 1b`), CUDA/GPU execution, model weights in memory, OCR accuracy, latency, and Stage-3 private replay.

---

## 7. Closing Operational Note — Byte Dependencies, Per-Role Paths, Portability, and Gates

- **Byte dependencies:** Every frozen file in `docs/research/WP-0047/` is committed by exact SHA-256 in [`source-manifest.json`](source-manifest.json). At runtime, `stage1a_supervisor.py run` holds `FILE_SHARE_READ` guards on all frozen source files and `@base/python.exe` and checks every SHA-256 against `source-manifest.json` before creating `--out`, and checks `--roots` SHA-256 against `docs/coordination/WP-0047/roots-commitments.json`.
- **Per-role use of `roots.json` & fresh `--out`:** Each role supplies its own coordinator-issued private `roots.json` (`gemini` SHA-256 `78761a3b...`, `claude` SHA-256 `60d57a28...`) and its own fresh non-existent `--out` directory strictly inside `@speed_root` (e.g. `@run_root`). Raw originals, HMAC keys (`key.bin`), and local host paths remain strictly inside private `@speed_root/WP-0047/<role>/`.
- **Portability:** Because `stage1a_supervisor.py` resolves sibling scripts from `Path(__file__).resolve().parent`, static repo files from `@worktree` (fallback `@repo`), Q0 artifacts from `@base`/`@venv`/`@model`/`@wheelhouse`, and accepts either role's committed `roots.json` and any fresh `--out` inside `@speed_root`, the exact frozen source runs unchanged from either role's `@worktree` or a coordinator-exported reviewed source directory.
- **Outstanding pre-run gates (held before live Q0 execution):**
  1. Freeze commit of source, expectations, register, and manifest (`Commit #1`), followed by post-freeze offline verification evidence (`Commit #2`).
  2. Independent non-author pre-run review (`Rev_1a`) by `eld-rd-reviewer` (Claude).
  3. Formal internal Stage-1a admission and serialized ordinary-token limited-task execution by `eld-coordinator`.
