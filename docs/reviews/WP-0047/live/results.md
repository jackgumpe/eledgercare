# WP-0047 Stage 1a: reviewer route, independent results (frozen before comparison)

Author: eld-rd-reviewer (claude-opus-5-5; high requested; this CLI is elevated, RID 12288). This is supplemental to the canonical `/002`, which comes after comparison with the author's actual evidence. I have not read the other role's run.

All numbers below come from [analysis.json](analysis.json) (`tools/live_analysis.py`) and [commitments.json](commitments.json).

## 1. Result

Under my **frozen** profile and unit records (both unchanged since pre-exposure):

| Unit | My verdict | Frozen record | Exact match | Conflicts | Missing |
| --- | --- | --- | --- | --- | --- |
| u01 | **M** | P | no | `cpu.env.os_passthrough_frozen::PATHEXT.{child_env,supervisor_env}` | — |
| u02 | **M** | P | no | same 2 | — |
| c01 | M | M | no | the 5 frozen (`route_rehearsal::interpreter_options` plus flags `isolated`, `ignore_environment`, `hash_randomization`, `utf8_mode`), plus the 2 PATHEXT | — |
| c02 | **M** | U | no | the 2 PATHEXT | all 18 frozen `cpu.hash_effective::flags.*` |
| c03 | M | M | no | `original_inventory::inventory.omit.rehearsal-payload.bin`, plus the 2 PATHEXT | — |

**Route: M.** Distinct process instances P; distinct original objects P; all 5 control records M, each only through the 2 PATHEXT atoms.

**Cause.** This is a genuine measured difference, not an instrument fault. My A5 amendment (R-F4) requires the seven OS pass-through values to equal concrete values frozen before the run. I froze them from my own CLI session's static intake.
- The coordinator's limited scheduled-task session that ran the route has `PATHEXT = .COM;.EXE;.BAT;.CMD;.VBS;.VBE;.JS;.JSE;.WSF;.WSH;.MSC`.
- My CLI session has the same list plus `.CPL`, both before and after the run.
- The other six keys are equal.
- Inside the route, child and supervisor both equal the recorder's receipt, which is the relational check, and it passes.

So the OS pass-through environment depends on the launching session. That is exactly the drift R-F4 predicted would escape a relational-only binding. My prediction that the frozen values would carry across sessions was wrong. I do not refit the binding.

**Post-opening diagnostic** (not a decision; attributed here, `live_analysis.py` at this commit). Removing only those two A5 atoms, all five units equal their frozen records exactly: u01 P, u02 P, c01 M, c02 U, c03 M. No other atom differs from what I froze.

**Earliest findings** (obligation order):

| Unit | First conflict | First finding |
| --- | --- | --- |
| u01, u02 | `cpu.env.os_passthrough_frozen::PATHEXT.child_env` | same |
| c01 | `cpu.route_rehearsal::interpreter_options` | same |
| c02 | `PATHEXT.child_env` | `cpu.hash_effective::flags.bytes_warning` |
| c03 | `inventory.omit.rehearsal-payload.bin` | same |

**Original WP-0046 register view** (105 rows, one of them route-level):

| Unit | P | M | U | Non-P rows |
| --- | ---: | ---: | ---: | --- |
| u01, u02 | 102 | 2 | 0 | `cpu.env.closed_allowlist_31`, `cpu.env.PATH` (both predicted M) |
| c01 | 100 | 4 | 0 | + `cpu.hash_effective`, `cpu.route_rehearsal` |
| c02 | 101 | 2 | 1 | `cpu.hash_effective` is the U |
| c03 | 101 | 3 | 0 | + `cpu.original_inventory` |

Decision-scope counts over the 107 obligations: u01 and u02 106 P / 1 M; c01 104 P / 3 M; c02 105 P / 1 M / 1 U; c03 105 P / 2 M.

**Author collector labels** (shared code, separately attributed; not used above): inline results u01 P, u02 P, c01 M, c02 U, c03 M, `route_qualified_stage1a: true`. The author's offline `score-run` rescore from my disjoint aux directory gives identical verdicts and conflict/missing keys. The author's `original_register_compatibility` reports `closed_allowlist_31` M and `PATH` M on all units, which agrees with mine.

## 2. Execution facts

**Actor.** eld-coordinator ran my launch-only plan once (`58d181a1…`, unchanged), under admission commit `502e196191a7815fa154987616996e0459f53af5`, through the limited ordinary-user wrapper.

**Wrapper receipt** (independent of the collector): launched, exit 0, token RID 8192 / not elevated / not admin, elapsed 20.938 s, ended 2026-11-29T04:45:12Z, empty stderr.

**Collector log:** start 04:44:50.26Z; preflight 10.265 s; units u01 2.000 s, u02 1.859 s, c01 1.907 s, c02 1.984 s, c03 1.984 s; end 04:45:10.37Z.

**Denominator:** 5 scheduled, 5 attempted, 0 unattempted, 0 timeouts, 0 retries. `errors.json` is `{}`; no operational failure at any cut.

## 3. Startup, guard and environment (raw originals, all 5 units)

The same holds in every unit unless noted:
- **Environment:** 33 launch keys and 32 child keys; `SETUPTOOLS_USE_DISTUTILS=stdlib` on both sides; `__PYVENV_LAUNCHER__` present at launch and consumed in the child.
- **Venv selection:** `sys.executable` is `@venv/Scripts/python.exe`, prefix `@venv`, base prefix `@base`, site loaded, user site disabled, and `sys.path` is the frozen six entries. This is the first observation of venv selection on the real Q0 venv (R-F9). It also holds in c01 under `-I -s -P -B -u`.
- **Finders and hooks:** `meta_path` holds the 3 stdlib finders and `path_hooks` the 2 stdlib hooks.
- **Forbidden code:** `_distutils_hack` is absent at both the startup and post-metadata cuts; no forbidden module is loaded at either cut; torch is not imported.
- **Module origins:** only `@base/Lib`, `@base/DLLs`, `@source`, built-in, and the two `typing` aliases. My adapter re-resolved every recorded module path under my roots and re-hashed it, with 0 discrepancies.
- **Metadata:** 33 distributions; the `.pth` inventory equals the single pinned file; the 3 forbidden specs are absent.
- **DLLs:** 37 loads per worker, all under `@base` or `@system_root`, with no CUDA or torch DLL. `_socket` and `select` load as stdlib side effects of `importlib.metadata`/`email`. Whether a socket was opened is not observed.
- **sys.flags:** standard units equal the frozen 18 fields. c01 differs in exactly isolated, ignore_environment, hash_randomization and utf8_mode. c02 records the flags block as `unobserved`, as designed.

Together these confirm the guard claim C2 and the original-profile incompatibility claim C1 on the live Q0 inputs, within Stage 1a.

## 4. Creation, custody and what proves origin

**Per unit:**
- **Tokens:** recorder, supervisor and worker are all RID 8192, not elevated, not admin.
- **Creation:** the returned handle is the same object as the creation-event handle; image sha equals the pinned base executable; flags `0x08000006`; no inheritance.
- **Lifetime:** the FILETIME birth bracket holds; previous suspend count 1; job `0x2200` with a 512 MiB limit and membership; exit 0; one creation event; debug events from one pid only.
- **Inventory:** sealed and read sets equal E (c03: E minus the payload, with no unsealed file on disk).

**Per member:**
- `CREATE_NEW` with `FILE_SHARE_READ`;
- worker, seal and scorer digests equal;
- NTFS object identity equal across worker, supervisor and scorer;
- 1 link, NTFS;
- write probe 32 while the views were held;
- the HMAC, recomputed by me with the unit key, verifies;
- my own post-run `FILE_SHARE_READ`-only read equals the sealed digest.

**Byte identity.** My manifest of 97 raw files (662,407 bytes) equals the collector's `private-commitments.json`. Every unit's `raw-commitments.json` matches. Only the author's `unit-score.json` and `unit-witness.json` were written after the commitments.

**Independently acquired by me:** the raw manifest, post-run member reads, HMAC recomputation, module re-hash, pre and post static intakes (static state unchanged), and scoring. The wrapper receipt comes from the coordinator.

**Role-reported by the shared collector:** token values, instances and timestamps, the launch environment (P2's record of what it passed; the child's raw environment is the independent side), DLL paths, write-probe results, fresh-read identities, and the worker's `flushed` field.

**Weakest assumptions:**
- a cooperative OS and a trusted collector (P1 is both recorder and scorer);
- the HMAC key is stored beside the receipt;
- same-user adversaries are excluded;
- the coarse-before / precise-after FILETIME bracket;
- module paths are normalized by the worker (re-verified by my re-hash).

## 5. Resources versus ceilings

| Resource | Actual | Ceiling | Within |
| --- | --- | --- | --- |
| Route wall time | 20.938 s (wrapper), 20.141 s (collector) | 300 s | yes |
| Preflight | 10.265 s | 240 s | yes |
| Slowest unit | 2.000 s | 60 s | yes |
| Peak job commit | 43,405,312 B (outer; worker about 20.8 MB) | 536,870,912 B | yes |
| Files / bytes | 97 files / 662,407 B | 128 files / 32 MiB | yes |
| Logs | 1,252 B | 4 MiB | yes |
| Disk free | 22.33 GB initial and minimum | 2 / 1 GiB | yes |

GPU leases 0, CUDA DLL loads 0, torch imports 0. **Process CPU time is unavailable**: the shared collector does not record it.

**Preflight observed:** 65/65 static pins (model 18, wheels 32, plus base, runtime, closure and inputs); `pyvenv.cfg` and the single `.pth` equal their pins; no `._pth` or customize module; model revision witnessed by 18 metadata files; registry PythonPath repeats `@base/Lib` and `@base/DLLs`. These are observed static inputs, not target-phase observations.

## 6. Bindings, scope and what is not decided

The 4 WP-0046 hard holds are bound: roots manifest, pyvenv.cfg, the `.pth` inventory, and the source pin (admission `502e1961`, executed digests equal). The 5 pending rows are now observed: `limits`, `cpu.route_rehearsal`, `cpu.import_resolution`, `cpu.original_inventory` and `cpu.controls`. Their statuses are in §1. The controls row is M under my frozen records, through A5 only.

**XB1 / the bridge** is not exercised in Stage 1a (its stage is 2, so it is deferred). The exact-value bridge was accepted offline before the run. D1–D3 remain for Rev_2.

**Not done:** Stage 1b (torch and DLL loading), Stage 2 (device), stock inference, private replay. Their cuts remain.

## 7. Post-opening findings (attributed, exact versions)

1. **A5 session drift**, as above: a genuine M under the frozen rule. The binding implication for Stage 2: OS pass-through values must be frozen from the executing session, or projected through the bridge.
2. **Spurious error files.** Every unit's `error-worker.json` and `error-supervisor.json` contain only `SystemExit: 0`. The `except BaseException` handler around `raise SystemExit(main())` writes them on clean exit. They are diagnostic noise, not failures. They are included in the raw commitments and contain a private host path, so they stay private.
3. **My tool fixes in this phase:** `live_analysis.py` normalization was restricted to path-like values after the first run printed `PATHEXT` as a path. No verdict was affected.

## 8. Provenance

- Executed source: private export of `2dc63e2a` (`docs/research/WP-0047/r2`, manifest `24e5b6f8…`).
- Pre-run gate `5c804b98`.
- Tools: `adapt_gemini.py` and `check.py` as committed at `5c804b98`; `raw_manifest.py` and `live_analysis.py` added in this commit.
- Private input digests: `check.json` `dfcce288…7f4b`, raw manifest `6b5a599c…4e80`, `units.json` `829f3068…f8d8`, `profile.json` `41f45286…35bc` (full values in [analysis.json](analysis.json) `inputs`).
- Raw originals, HMAC keys, observation records and host paths stay private under my scratch.

**Next owner:** eld-coordinator, to transport and supply the author's actual evidence for comparison, then my canonical `/002`.
