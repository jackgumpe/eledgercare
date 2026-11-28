# WP-0047 Stage 1a: reviewer preflight of the Q0 startup closure and the `SETUPTOOLS_USE_DISTUTILS` guard

Author: eld-rd-reviewer (claude-opus-5-5; high requested). This is an independent, pre-exposure assessment. I have not seen the observer author's WP-0047 sources, fixtures or predictions. Every Q0 access below was a read-only listing, hash or `ast` parse. No Q0 interpreter, venv, model or third-party module was started or imported. Development fixtures D0–D2 ran the base interpreter on inert, non-Q0 inputs in my own scratch and are outside the five-unit count.

## 1. Question, mechanism and baseline

**Question.** Under the frozen direct-stock command `a* = (-s, -P, -B, -u)` and the closed environment, does the unmodified Q0 interpreter execute any non-stdlib code before the Stage-1a worker's first statement? If it does under the original 31-key profile, does exactly one added key, `SETUPTOOLS_USE_DISTUTILS=stdlib`, prevent that without masking anything?

**Mechanism.** CPython 3.12.10 starts up on Windows in this order:
1. getpath sees `__PYVENV_LAUNCHER__` and selects `@venv` through `@venv/pyvenv.cfg`.
2. `site.main()` runs because `-S` is absent:
   - `venv()`
   - `addsitepackages()` over `getsitepackages() = [@venv, @venv/Lib/site-packages]`. On Windows the prefix root itself is a site directory.
   - Each `addsitedir` reads its `*.pth` files in sorted order. `addpackage` skips hidden files and `exec()`s every line that starts with `"import "` or `"import\t"`.
   - `execsitecustomize()` runs `import sitecustomize` across `sys.path`.
   - `execusercustomize()` runs only when user site is enabled. Here `-s` and `PYTHONNOUSERSITE` disable it.
3. The worker script runs.

**Baseline.** The historical stock worker (`worker43.py` `env_for`, pinned `e43af2e2`) passed 31 keys. `SETUPTOOLS_USE_DISTUTILS` was not among them, and its PATH was `@venv/Scripts;C:\Windows\System32;C:\Windows`. Claim C1 below therefore implies that historical stock startup imported `_distutils_hack` and put `DistutilsMetaFinder` first in `sys.meta_path`. That conclusion is conditional: WP-0043 did not record start-up module origins, so it was never observed.

## 2. Observed startup inputs (read-only; `intake/static-intake.json`)

| Input | Observation |
| --- | --- |
| `@venv/pyvenv.cfg` | 328 B, sha256 `351dd698…0655`, equal to the coordinator intake. Keys: home=`@base`, include-system-site-packages=`false`, version=`3.12.10`, executable=`@base/python.exe`, command=`@base/python.exe -m venv @venv`. |
| `.pth` in `@venv` (root) | none |
| `.pth` in `@venv/Lib/site-packages` | exactly one: `distutils-precedence.pth`, 151 B, sha256 `2638ce9e…d224`, equal to the intake. Not hidden. One `exec` line, AST: `import os; var='SETUPTOOLS_USE_DISTUTILS'; enabled = os.environ.get(var,'local') == 'local'; enabled and __import__('_distutils_hack').add_shim()`. |
| sitecustomize / usercustomize | none in `@base/python312.zip` (the zip is absent), `@base/DLLs`, `@base/Lib`, `@base`, `@venv`, `@venv/Lib/site-packages`, `@base/Lib/site-packages` or user site |
| `._pth` | none beside `@base/python.exe` or in `@venv/Scripts` |
| `@base/Lib/site.py` | sha256 `f8d58aca…2daa`. Confirmed: the exec rule, the hidden-file skip, sorted `.pth`, prefix root as a site dir on Windows, and the `main()` call order. |
| `_distutils_hack/__init__.py` | sha256 `df81e6bc…85b4`. `add_shim()` inserts `DISTUTILS_FINDER` at `meta_path[0]`. `enabled()` warns when the value is `stdlib` and returns `which == 'local'`. |
| `setuptools/__init__.py` | sha256 `eddb9a70…fd21`. Line 21 is `import _distutils_hack.override` and line 31 is `import distutils.core`; both are at module scope. |
| stdlib `distutils` | absent from `@base/Lib` (removed in 3.12) |
| Registry `PythonPath` | HKCU default is `@base/Lib;@base/DLLs` with no subkeys. HKLM is absent. |
| Distributions | 33 in `@venv/Lib/site-packages`, equal to the register map. `@base/Lib/site-packages` holds only pip 25.0.1. The user-site dir exists with 2 entries, no `.pth` and no customize module. |
| Static pins | 65/65 sha256 (and byte length where pinned) match: base exe, venv launcher, 18 model files, 5 runtime files, 6 local-closure files, 2 PDFs, 32 wheels. The full pass took 8.1 s against the 240 s preflight ceiling. |
| Model revision | All 18 huggingface `.metadata` files under `@model/.cache` name `0480966938291445591f69f08a13b041c073a96a`. |

These observations resolve two of the four hard WP-0046 holds: `static.venv.pyvenv_cfg` and `static.venv.pth_inventory` (§6).

## 3. Claims

Notation:
- `K = SETUPTOOLS_USE_DISTUTILS`.
- `e` is the launch environment block and `e_child` is the child's `os.environ`.
- `R_1a = {built-in, frozen, @base/Lib/**, @base/DLLs/**, @source/**}` is the set of Stage-1a allowed module origins (`module.coverage`).

### C1. The original Π₁ₐ is jointly unsatisfiable on this Q0 venv

**Statement.** Suppose `e_child` satisfies `cpu.env.closed_allowlist_31` and `cpu.env.forbidden_absent_sentinels`, `sys.flags` satisfy `cpu.hash_effective` (so `no_site = 0`), and the venv is selected (`sys.prefix = @venv`, as `cpu.import_resolution` requires). Then some module originates outside `R_1a`, so `cpu.import_resolution` (and `module.coverage`) is M.

**Proof.**
1. `no_site = 0` means `site.main()` runs.
2. Because the venv is selected, `@venv/Lib/site-packages` is in `getsitepackages()`.
3. `distutils-precedence.pth` is not hidden, and its line starts with `import `, so `addpackage` executes it.
4. `K ∉ e_child` because the 31-key allowlist excludes it, so `enabled = ('local' == 'local') = True`.
5. `and` therefore evaluates its right operand, `__import__('_distutils_hack')`. That runs `@venv/Lib/site-packages/_distutils_hack/__init__.py`, whose origin is outside `R_1a`, and `add_shim()` changes `sys.meta_path`.

The other ways out each violate a different row:
- `-S` violates `flags.no_site`.
- `-I` still selects the venv (D1-V4) and violates four flags.
- Hiding or editing the `.pth`, or setting `PYTHONHOME`, changes Q0 inputs or violates a sentinel.
- Not selecting the venv violates the prefix atoms. In that branch the base site has no `.pth`, so no third-party import occurs, but the result is still M. ∎

**Premises.**
- (i) The bytes are those whose hashes appear in §2.
- (ii) `site.py` behaves as read.
- (iii) Venv selection by `__PYVENV_LAUNCHER__` under direct launch was observed only synthetically (D1). This is R-F9, and it is first tested on Q0 at u01.

**Worked example.** D1-V1 is a synthetic venv with a structurally identical `.pth` and no `K`: the guarded marker import ran. Fixture F05 encodes the Q0 consequence: under the original row set, `cpu.import_resolution::module._distutils_hack.origin` is M.

**Consequence.** The original 31-key Stage-1a profile is not an admissible target. Any P under it would mean the observer missed the import.

### C2. With `K = present("stdlib")` the startup closure is stdlib-only

**Statement.** Add `K="stdlib"` to `e` and keep the observed inputs of §2. Then before the worker script runs, every imported module has an origin in `R_1a`, and `sys.meta_path` and `sys.path_hooks` hold only the stdlib finders and hooks. Under `-I` (c01) this still holds.

**Proof.**
1. `os.environ` is built from the process environment block. `-E` and `-I` only stop the interpreter from reading `PYTHON*` configuration variables, so `K` is present in `os.environ` in every unit.
2. The `.pth` line computes `enabled = ('stdlib' == 'local') = False`. Short-circuit `and` skips `__import__`. The line's remaining effects are `import os`, which is already loaded from `@base/Lib`, and assignments into an exec-local namespace.
3. No other `.pth`, customize module or `._pth` exists in the search space.
4. The registry entries repeat stdlib directories.
5. User site is disabled.
6. The remaining `site.main()` steps import only stdlib modules (`_sitebuiltins`, `os`, `stat`, `io`). `rlcompleter` is only registered as a hook. ∎

**Worked example.** D1 (synthetic) shows no import for `stdlib` (V2), for `-I` with `stdlib` (V3), for `""` (V5) and for `"STDLIB"` (V7). The import ran for no key (V1), `-I` with no key (V4) and `local` (V6). `__PYVENV_LAUNCHER__` was consumed (absent from the child env) in all seven runs, and `sys.path` was the closed six-entry list in all seven.

**Boundary.** The branch disables for every value except absent and exactly `local`. The admissible predicate is therefore the exact typed `present("stdlib")`, not "not local". That keeps the value unique and documented.

**Falsifier at u01/u02.** Any of these would falsify C2 on Q0:
- `_distutils_hack` in `sys.modules`;
- `sys.meta_path` ≠ `[BuiltinImporter, FrozenImporter, PathFinder]`;
- `sys.path_hooks` ≠ `[zipimporter, FileFinder hook]`;
- any `module.<name>.origin` ∉ `R_1a`.

### C3. The guard is an explicit distinction from the old stock profile, not stock equivalence

1. Stage-1a startup differs from historical stock in exactly one environment key, one module (`_distutils_hack`) and one meta-path finder. It is therefore a measured profile `S_1a`, not the stock profile `S_stock`.
2. Static inference, not executed: if any later stage imports `setuptools` with `K="stdlib"` on 3.12.10, the sequence is:
   - `_distutils_hack.override` calls `enabled()`;
   - that emits a `UserWarning` on stderr and returns False;
   - no local distutils is installed;
   - `import distutils.core` (setuptools `__init__.py:31`) then has neither a stdlib package nor the shim and is expected to raise `ModuleNotFoundError`.

   Keeping `K` beyond Stage 1a could therefore change stock behaviour, but only for code paths that import setuptools.
3. Required treatment. `K` is a declared bridge delta with its own endpoint predicates: stage 1a `present("stdlib")`, stage 2 frozen separately. The stock-equivalent choice is `absent`, together with an explicit Stage-1b/2 observation that `_distutils_hack` is then imported from its pinned wheel bytes. Bridge cases XB1k–XB1m test exactly this.

### C4. The register's c01 control record is incomplete

Prepending `-I` to `a*` changes four `sys.flags` fields:
- `isolated` 0→1;
- `ignore_environment` 0→1;
- `hash_randomization` 0→1, because `PYTHONHASHSEED` is ignored;
- `utf8_mode` 1→0, because `PYTHONUTF8` is ignored.

The interpreter-option atom also differs. This was observed in D0. register-r2 lists only three keys and omits `flags.isolated`. A full-record control match against the register text would therefore fail on a correct control. Amended record: `expectations/units.json` c01.

**Boundary.** With `-I` alone (no `-B`), `dont_write_bytecode` also flips (D0, fixture F29), and the frozen c01 record must reject that as a wrong control. C2 shows c01 runs no third-party startup code under `K`. Without `K` it would (D1-V4), so no live wrong-environment control is admissible; F05 and D1 keep it offline.

### C5. PATH (R-F3)

CreateProcessW does not expand `%VAR%` in `lpEnvironment` (D2, observed). The register literal `%SystemRoot%/System32;%SystemRoot%` therefore passes only if passed literally, and that PATH resolves no directory.

Amendment A4: PATH is one concrete string containing no `%`. My proposal is the worker43 PATH without its `@venv/Scripts` entry: `C:\Windows\System32;C:\Windows`. The original row stays reported. Under A4 it is expected M, and that is the explicit consequence of the fix, not a hidden one.

### C6. OS pass-through keys (R-F4)

A purely relational binding (child = supervisor) passes in every stage even when the supervisor environment drifts between stages. Amendment A5 freezes the seven concrete values in the admission record and requires both child and supervisor to equal them.

Values observed in this session, which are my prediction for the limited-task supervisor:
- `SystemRoot=C:\WINDOWS`
- `OS=Windows_NT`
- `NUMBER_OF_PROCESSORS=12`
- `PROCESSOR_ARCHITECTURE=AMD64`
- `PATHEXT` and `ComSpec` as recorded in the intake

Falsifier: fixture F21. The relational row passes there while A5 catches the drift.

### C7. Registry PythonPath (observation and prediction)

HKCU `PythonPath` repeats `@base/Lib;@base/DLLs`. I predict no additional `sys.path` entries, because the landmark is found and D1 showed six entries. An entry `sys_path.6` would falsify this.

## 4. Decision on the declared new key

**ALLOW for Stage 1a only**, under conditions K1–K7. Each condition is actionable on the candidate.

- **K1.** `K` is exactly `present("stdlib")` in both `e_launch` and `e_child`. Child keys become 32 and launch keys 33. It enters a typed register row (A1) and the closed sets (A2).
- **K2.** `cpu.env.closed_allowlist_31` stays unmodified and is reported as M ("contrary under declared amendment"). It is never rebound or relabelled.
- **K3.** `route.design.intentional_differences` lists `K`. The Stage-1→2 bridge declares `K` with frozen endpoint predicates (C3), using the R-F1 relation in `tools/bridge.py`.
- **K4.** The observer emits the origin of every `sys.modules` entry at cut1a, together with `sys.meta_path` and `sys.path_hooks` (A3, R-F6), so a failed branch is visible as a keyed atom.
- **K5.** Under read guards, preflight re-hashes `pyvenv.cfg` and every `.pth` in both venv site directories. It also re-checks that customize modules and `._pth` files are absent, immediately before the route.
- **K6.** c01 runs with `K` and wrong flags only. There is no live unit without `K`.
- **K7.** `setuptools`, `distutils` and `_distutils_hack` are forbidden modules at cut1a.

Rejected alternatives:
- `-S` fallback: it changes `no_site` and requires in-worker bootstrap of site, which amounts to emulating the observed runtime.
- Hiding or editing the `.pth`: it modifies Q0.
- Admitting `_distutils_hack` as a pinned third-party startup module: it violates the pure-stdlib Stage-1a cut.
- `K=""`: it has the same branch effect but is undocumented.

## 5. Stage bounds and the XB1 repair

`gate.stage1_to_stage2_bridge` has `d = 2`. At scope 1a it is reported as deferred, not as U or P (case XB1h). The repaired relation (`tools/bridge.py`) never exempts a declared delta from its value predicates. A delta declared without both predicates is a static-plan M (XB1g, the WP-0046 root cause).

Seventeen truth cases with frozen answers cover:
- a permitted change;
- a wrong endpoint at either stage;
- declared-but-unchanged;
- each missing endpoint;
- missing together with a conflict, where both are reported;
- an absent stage-2 receipt;
- a preflight that did not pass;
- revert of the guard key (declared and undeclared);
- `Rev_2 = False`.

## 6. Initial preflight disposition of the WP-0046 holds (Π₁ₐ = 105 rows)

| Hold | Disposition now |
| --- | --- |
| `cpu.entry.coordinator_roots_manifest` | Bound for this route: private manifest sha256 `60d57a28…06e9` equals the public commitment, verified by `tools/roots.py`. |
| `static.venv.pyvenv_cfg` | Bound by the coordinator intake and independently re-read (§2). |
| `static.venv.pth_inventory` | Bound: one file, digest equal to the intake. The `@venv` root has none. |
| `cpu.entry.stage1a_source_pin` | Pending the author's frozen candidate and the coordinator admission. |
| `cpu.controls.stage1a_3_live_controls` | Register record contrary (C4); amended records frozen. |
| `cpu.import_resolution` | Per-origin atom schema frozen (R-F6); A3 added. |
| `cpu.original_inventory` | Custody scoped to I∩E (corrigenda C3; R-F2). |
| `cpu.route_rehearsal` | Witness atoms frozen (plan §4). The candidate must emit the raw fields. |
| `limits` | Ceilings frozen as published; admission pending. |

R-F5 does not affect Π₁ₐ: both filters count 4. R-F7 is wording only. R-F8 (P3, L3, order integrity) is not exercised by any Stage-1a atom and stays deferred to the Stage-2 scorer freeze. R-F9 for venv selection is first decided on Q0 at u01.

`expectations/profile.json` classifies all 105 rows:

| Class | Rows |
| --- | ---: |
| Bound, total | 97 |
| ↳ static pins re-hashed and confirmed now | 67 |
| ↳ static metadata agrees now, child observation pending | 6 |
| ↳ live expectations frozen | 14 |
| ↳ Stage-0 plan receipts | 6 |
| ↳ bound by coordinator intake | 2 |
| ↳ bound by commitment | 1 |
| ↳ relational binding plus A5 | 1 |
| Pending (4 on the candidate freeze, 1 on admission) | 5 |
| Contrary, superseded or route-level, still reported (`cpu.env.closed_allowlist_31`, `cpu.env.PATH`, `cpu.controls`) | 3 |

Five declared amendments (A1–A5) bring the per-unit decision scope to 105 − 3 + 5 = 107 obligations.

## 7. What would change this assessment

Any of the following would stop the launch until resolved:
- a second `.pth`, customize module or `._pth` appearing before the route;
- a `pyvenv.cfg` or `.pth` digest change;
- an observer import outside the stdlib;
- a candidate that passes the PATH template, keeps `K` silently into a later stage, or treats the 31-key row as passed.

On Q0, u01 decides C1(iii) and C2. A u01 that shows `_distutils_hack` loaded while `K` is present refutes C2.
