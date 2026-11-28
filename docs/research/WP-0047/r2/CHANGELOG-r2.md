# WP-0047 Stage 1a Candidate `r2` Changelog & Peer-Review Reconciliation

- **Role:** `eld-owner-probe` (`Gemini 4 Neon (XHigh)`, `xhigh` requested; backend checkpoint not independently attested).
- **Branch / Base:** `research/wp-0047-stage1a` from reservation `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c`.
- **Preserved Immutable Ancestors (byte-for-byte untouched):**
  - `v1/r0`: freeze `a60c5e399cb2dbeb774b834ef9f0ab08f653c4f7`, post-freeze evidence `d643007c94383fbc8eed4d9e13420be1a8f1883a` (`docs/research/WP-0047/`).
  - `r1`: freeze `3504b161c92f824a66ea6eed3e36f3f31fb4b78e`, pre-run review & offline evidence `5254cfae3c615078b7432cbbc935012caaf1439e` (`docs/research/WP-0047/r1/` and `docs/research/WP-0047/prereview/`).
- **Reconciled Independent Pre-Run Review:** `eld-rd-reviewer` (`claude-opus-5-5`, high requested) at `f0518d98d81b35e48840103c8fd3d8cd079a3b38` (103/103 manifest files verified before reading).
- **Scope Boundary:** Zero Q0 child launches, zero standalone Q0 interpreter invocations, zero retries, zero third-party/torch/CUDA imports, zero edits outside owned `docs/research/WP-0047/r2/`, zero pushes, canonical `/001` report not yet written, `decisive-01` absent.

## 1. Exact Crosswalk to `eld-rd-reviewer` (`f0518d98`) Findings

| Finding ID | Severity / Class | Status in `r1` (`3504b161`) | Exact Resolution in `r2` (`docs/research/WP-0047/r2/`) |
| --- | --- | --- | --- |
| **B1** | Blocking (`stage1a_worker.py`) | Already fixed (`_qual()`) | Preserved verbatim in `r2/stage1a_worker.py`: `_qual()` renders class entries (`isinstance(obj, type)`) via `obj.__module__ + "." + obj.__qualname__` and instance finders via `type(obj)`, producing exact 3 stdlib `sys.meta_path` names at startup cut and post-metadata cut. |
| **R1** | Blocking (`stage1a_scorer.py`) | Already fixed (`evaluate_route_records`) | Preserved and expanded in `r2/stage1a_scorer.py`: `score_run` / `evaluate_route_records` enforce exact match on `verdict`, `order_integrity`, `conflict_keys`, `missing_keys`, `first_conflict`, and `first_finding` for all 5 units (`u01, u02, c01, c02, c03`) plus 5-supervisor / 5-worker / 14-NTFS-object distinctness. Added Claude's exact `RQ6_claude_wrongcause` regression. |
| **R2** | Required reviewer witness (`win_coop.py`) | Partial (used `call_ft_coarse` / `returned_ft_precise`) | **Aligned exact key names in `r2/win_coop.py` & `r2/stage1a_scorer.py`:** emits `call_filetime` (coarse `GetSystemTimeAsFileTime`, provably `<=` kernel `CreateTime` under both coarse and precise clocks) and `returned_filetime` (precise `GetSystemTimePreciseAsFileTime`, provably `>=` kernel `CreateTime`), alongside `call_ft_coarse`/`call_ft_precise`/`returned_ft_precise`/`returned_ft_coarse`. Scorer checks `creation.<edge>.birth_bracket` (`call_filetime <= birth <= returned_filetime`). |
| **R3** | Required reviewer witness (`win_coop.py`) | Partial (used `suspend_count`) | **Aligned exact key name in `r2/win_coop.py` & `r2/stage1a_scorer.py`:** emits `resume_previous_suspend_count` (and legacy `suspend_count`), verified `== 1` in `creation.<edge>.suspend_count`. |
| **R4** | Required reviewer witness (`stage1a_supervisor.py`) | Partial (Process-2 receipt only, `share=1`) | **Resolved in Process 1 AND Process 2 with `share=7` (`FILE_SHARE_ALL`):** in `r2/stage1a_supervisor.py:on_sup_tick`, while pulled `FILE_SHARE_READ` views are held, calls `win.probe_write_denied(mpath, share=7)` (`CreateFileW(GENERIC_WRITE, share=7, OPEN_EXISTING)`) and records `scorer.json["write_probes"][m] = {"error": 32, "requested_access": 0x40000000, "share": 7, "at": ..., "at_ft": ...}` (and also records `write_probe_error` with `share=7` in Process-2 receipt). Scorer requires `write_probes[m]["error"] == 32` (`ERROR_SHARING_VIOLATION`). |
| **R5** | Required reviewer witness (`stage1a_worker.py`) | Already fixed (`path_hooks_initial`) | Preserved verbatim in `r2/stage1a_worker.py` & `r2/stage1a_scorer.py`: captures `path_hooks_initial` at top-of-script cut and compares against exact 2 stdlib hooks (`zipimport.zipimporter`, `_frozen_importlib_external.FileFinder.path_hook.<locals>.path_hook_for_FileFinder`). |
| **F-R2R5** | Fallback | Would not be needed once keys align | **Not needed:** all 4 required witnesses (`R2`–`R5`) are emitted under the exact field names consumed by `eld-rd-reviewer`'s `adapt_gemini.py` + `check.py`, eliminating all 6 fallback `U` atoms per standard unit. |
| **N1** | Recommended (`stage1a_scorer.py`) | Open in `r1` | **Resolved in `r2/stage1a_scorer.py:score_run`:** catches `(OSError, KeyError, ValueError, TypeError, json.JSONDecodeError)` per unit, records host-path-sanitized `scoring_errors[uid]` with `verdict: "U"`, continues scoring remaining units, and writes `results.json` (`route_qualified_stage1a: false`). |
| **N2** | Recommended (`stage1a_scorer.py`, `stage1a_supervisor.py`) | Open in `r1` | **Resolved in `r2/win_coop.py`, `r2/stage1a_supervisor.py`, `r2/stage1a_scorer.py`:** unnormalizable external DLL paths are kept verbatim in private `child-call.json`, recorded as exact `M` conflict (`dll.<idx>.<basename>`), and sanitized to `<external>/<basename>` in `scorer.json` and public `unit-witness.json` without triggering a hygiene crash. |
| **N3** | Recommended (`stage1a_supervisor.py`) | Fixed for Gemini-only plan | **Hardened in `r2/stage1a_supervisor.py:verify-manifest`:** role-aware verification checks Gemini's pinned `ready-plan.json` SHA-256 only for Gemini's roots manifest and validates role-local plans structurally for other committed roles (supporting both Gemini single-step and Claude multi-step `ready-plan.json` schemas). |
| **N4** | Recommended (`stage1a_scorer.py`) | Open in `r1` | **Resolved in `r2/stage1a_scorer.py`:** implements the documented `score-unit` CLI subcommand (`--roots`, `--arm-dir`, optional `--preflight`, `--os-receipt`, `--expected-schema`, `--source-manifest`, `--out`). |
| **N5** | Recommended (`stage1a_supervisor.py`) | Partially fixed (`model_revision_witness` only) | **Fully resolved in `r2/stage1a_supervisor.py` & `r2/stage1a_scorer.py`:** records `disk_free_initial_bytes`, `disk_free_min_bytes`, and `disk_free_end_bytes` in `capacities.json` (updating min on every ceiling/preflight tick) AND observes `model_revision_witness` directly from `@model/.cache/*.metadata` in `preflight.json` (checked by scorer). |
| **N6** | Recommended (`register-wp0047-stage1a.json` / scorer) | Fixed in `r1` | **Preserved in `r2/stage1a_scorer.py`:** emits explicit non-waiving `original_register_compatibility` (`cpu.env.closed_allowlist_31`, `cpu.env.PATH`) in `unit-score.json` and `unit-witness.json`, and will be stated explicitly in canonical `/001` after live execution. |
| **Export glue** | Operational portability | Used `-r1` suffixed basenames | **Resolved in `r2/`:** uses standard basenames (`source-manifest.json`, `expected-live-schema.json`, `offline-cases.json`, `offline-expected.json`, `ready-plan-template.json`) inside `docs/research/WP-0047/r2/` so reviewer tooling (`admission.py`, `adapt_gemini.py`, `repro.py`) targets `@export/docs/research/WP-0047/r2` directly without renaming or modifying coordinator `roots.json`. |

## 2. Preserved Invariants & Genuine Discrepancies (Not Waived or Reclassified)

- **`c01` 4 effective flags:** `c01` uses `["-I", "-s", "-P", "-B", "-u"]` (matching `eld-rd-reviewer`'s frozen `units.json`), producing the exact 4 effective flag conflicts (`flags.isolated`, `flags.ignore_environment`, `flags.hash_randomization`, `flags.utf8_mode`) with `command.orig_argv` as minimal root cause (`first_conflict = ["command.orig_argv"]`), while preserving `__PYVENV_LAUNCHER__` and `SETUPTOOLS_USE_DISTUTILS=stdlib` on all startup paths.
- **Original WP-0046 31-key / literal `PATH` incompatibility:** Preserved explicitly (`M` under original register-r2 text; bounded Stage-1a amendment `SETUPTOOLS_USE_DISTUTILS=stdlib` gives 32 child / 33 launch keys and R-F3 expanded `PATH` `@system_root\System32;@system_root`).
- **`XB1g` (unbound declared delta):** Gemini scores `U` (`bridge.<k>.predicate` missing); Claude scores `M`. Both fail closed; preserved intact without reclassification.
- **`XB2` (declared delta missing BOTH endpoints):** Original `docs/research/WP-0047/wp46-bridge-repro.json` (`3/4`, exit 1 on WP-0046 `XB2`) is retained untouched. Because `all_keys = dom(early) U dom(late) U declared_deltas`, omitting a declared delta from **both** early and late projections emits **both** `early_endpoint_unobserved` and `late_endpoint_unobserved` (`missing_keys += "bridge.<k>"`), strictly distinguishing a declared-but-unobserved delta (`XB2_both_endpoints_missing_declared_delta` -> `U`) from one-endpoint-missing (`U` with one missing entry) and from an undeclared mismatch (`WP-0046 XB2`, where undeclared `PYTHONUTF8` drift yields `M` alongside `missing_keys = ["bridge.CUDA_VISIBLE_DEVICES"]`).
- **Stage-2 deferrals (`D1`, `D2`, `D3`):** Left explicitly deferred to `Rev_2` (leased CUDA UUID binding in `D1`, Stage-2 `SETUPTOOLS_USE_DISTUTILS` single-value freeze in `D2`, bridge convention unification in `D3`).

## 3. Reviewer Export & Independent Reproduction Instructions

1. Export the frozen `r2` commit's `docs/research/WP-0047/r2/` directory (e.g., via `git archive <r2_freeze_sha> docs/research/WP-0047/r2`) to a read-only export root `@export`.
2. Verify manifest, committed `roots.json`, static startup files, and public hygiene without launching any child:
   ```text
   @base/python.exe -I -S -B @export/docs/research/WP-0047/r2/stage1a_supervisor.py verify-manifest --roots @speed_root/WP-0047/<role>/roots.json
   ```
3. Run offline control suite (44/44 exact matches):
   ```text
   @base/python.exe -I -S -B @export/docs/research/WP-0047/r2/stage1a_scorer.py eval-offline --cases @export/docs/research/WP-0047/r2/offline-cases.json --expected @export/docs/research/WP-0047/r2/offline-expected.json
   ```
4. For coordinator-admitted live execution (ordinary non-admin medium token `RID=8192`, `elevated=0`, `effective_admin=False`, fresh non-existent `--out` under `@speed_root`, timeout `300s`, 0 retries):
   ```text
   @base/python.exe -I -S -B @export/docs/research/WP-0047/r2/stage1a_supervisor.py run --roots @speed_root/WP-0047/<role>/roots.json --out @run_root
   ```
5. For independent reviewer adaptation and rescoring, pass `--source-dir @export/docs/research/WP-0047/r2` to `adapt_gemini.py` and `admission.py`; all `r2` filenames match standard basenames directly.
