# WP-0047 Stage 1a: final pre-run admission decision (reviewer gate)

**Decision: READY.** I admit the observer candidate r2 for the coordinator-run five-unit Stage-1a route, including my separate reproduction route. No safety or feasibility blocker remains. The remaining items are measured outcomes or later-stage questions (§5). Execution still requires the coordinator's exact internal admission, through its limited ordinary-user entry, as the sole serialized slot.

Reviewer: eld-rd-reviewer, claude-opus-5-5, high requested; this CLI runs elevated (RID 12288, observed). This is a supplemental pre-run record, not the canonical `/002`.

Nothing in this review launched a Q0 worker, a Q0 child or a standalone Q0 interpreter. No torch, CUDA, model, device or third-party import was used, and nothing was pushed.

## 1. Exact candidate binding

| Item | Value |
| --- | --- |
| Author consolidation commit | `2dc63e2a2896ec452fef0db07819441cd09fd9d0` (branch research/wp-0047-stage1a) |
| r2 source freeze | `fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a`. `fb7d5a4f..2dc63e2a` adds only `prereview/r2-offline-evidence.json` and `prereview/r2-reconciliation.md`. |
| Executed source (Git paths) | `docs/research/WP-0047/r2/`, 10 manifest files: `win_coop.py` `0298eb12…`, `stage1a_worker.py` `4708a569…`, `stage1a_supervisor.py` `af50cd03…`, `stage1a_scorer.py` `e493b238…`, `expected-live-schema.json` `c3d970bb…`, `offline-cases.json` `955ea9f8…`, `offline-expected.json` `d8e92474…`, `build_stage1a_artifacts.py` `41f193df…`, `ready-plan-template.json` `079b7f8a…`, `CHANGELOG-r2.md` `ebc84fc3…` |
| r2 source-manifest | `docs/research/WP-0047/r2/source-manifest.json`, sha256 `24e5b6f8755697eb6bb870a8a969a80f36125d706b7746f64d6a765d5be22d1a` |
| Preserved ancestors | v1 `a60c5e39` / `d643007c` and r1 `3504b161` / `5254cfae`, untouched. My d643007c NOT-ADMITTED decision ([review.md](review.md), `f0518d98`) stands for that candidate. |
| Exact-bridge appendix (offline only) | `64bc9894b718b023b097d30c9435e5fa0536fb49`: adds `docs/research/WP-0047/bridge-exact/` (manifest `3191ea69…`), leaves r2 unchanged, and is not part of the live route |
| Roots | Private manifest `60d57a28…06e9`, equal to the claude commitment. `roots-commitments.json` is `a6a31454…01cc`, equal to the value embedded in the r2 schema. |

**Export provenance.**
1. A `git archive` of `docs/` and `evaluation/synthetic/` at `2dc63e2a` was extracted (with `filter='data'`) into a new private directory, `@speed_root/WP-0047/claude/export-2dc63e2a`.
2. All 44 `docs/research/WP-0047` files equal their Git blobs, and all 10 r2 manifest digests match (`tools/export_peer.py`).
3. The coordinator-supplied `peer-gatecheck` copy matches its manifest (45/45) and Git, as does `peer-exactbridge` (57/57).
4. The route executes from that export.
5. My roots' `@source` is my review area, so the author summary fields `source_dir_matches_roots_source` and `source_dir_within_roots_source` will be false. This is expected and disclosed; the executed bytes are pinned by digest and read-guarded by P1 for the whole run.
6. No roots amendment is needed. The frozen candidate accepts only committed manifests.

## 2. My requirements against r2 (verified in code and by execution)

| Finding (my `f0518d98`) | r2 resolution | How I verified |
| --- | --- | --- |
| B1 meta_path rendering | `_qual()` renders classes as module.qualname and instances by type | Code review. Synthetic r2 runs: no `meta_path.*` conflicts. |
| R1 verdict-only controls | `evaluate_route_records` requires an exact match on verdict, order_integrity, conflict and missing keys, and first_conflict/first_finding, plus 5/5/14 distinctness | `r2_wrongcause`: author route qualified = false, controls c01 M and c03 M |
| R2 birth bracket | `call_filetime` (coarse, before) ≤ CreateTime ≤ `returned_filetime` (precise, after). The bracket holds whether the kernel stamps CreateTime with the coarse or the precise clock. | `r2_birth_outside`: author `creation.worker.birth_bracket` M, mine `order.call_brackets_birth` M |
| R3 suspend count | `resume_previous_suspend_count`, required == 1 | `r2_suspend0`: both scorers M |
| R4 write probe | share-7 GENERIC_WRITE probe on owned members while views are held, in P2 (sealed) and P1. If it ever opens, it is closed without writing. | `r2_probe0`: both scorers M |
| R5 path_hooks | `path_hooks_initial` at the top-of-script cut | `r2_extra_hook`: both scorers M |
| N1–N6, export glue | per-unit scoring errors give U; external DLL path sanitized; role-aware verify-manifest; `score-unit`; disk and model-revision witnesses; original-row compatibility reported; standard basenames | Code review. `verify-manifest --roots <claude>` exits 0 (`role_local_structural_ok`). |

The new strictness adds no false-conflict risk on a correct run:
- The r2 handoff order (scorer read ≤ supervisor release < P2 exit, in both QPC and FILETIME) holds on conformant synthetic evidence.
- If the release record is absent, the result is U (`r2_no_release`).
- A late read is M (`r2_late_scorer_read`).

## 3. Startup, imports, privilege and caps on every process path

**Imports.** A static AST audit of all imports in r2 `win_coop`, `stage1a_worker`, `stage1a_supervisor`, `stage1a_scorer` and `bridge_exact` finds 0 non-stdlib imports. The only process creation is `_winapi.CreateProcess` in `win_coop.launch`; siblings load by exact path. Handle and privilege APIs are limited to:
- `OpenProcessToken` on self (read);
- `TerminateProcess` only on the owned, just-created suspended child, if job assignment fails;
- `DuplicateHandle` from owned-child handles.

There is no OpenProcess of unrelated processes, no debugger attach, no privilege change and no network use.

**Startup per process.**
- P1 (`-I -S -B`, launched by the coordinator task) and P2 (`-I -S -B`) assert that no site is loaded, so no `.pth` runs in them.
- P3 runs with site, with the 33-key launch environment and 32-key child environment including `SETUPTOOLS_USE_DISTUTILS=stdlib`, for both the standard argv and c01's `-I -s -P -B -u`. `-I` does not remove keys from `os.environ` (my D1-V3).
- The guard therefore covers every `.pth` execution path.

**Static state now** (my read-only intake, 2026-11-29T04:40Z; [gate/intake-pre-r2.json](gate/intake-pre-r2.json)):
- 65/65 pins match;
- `pyvenv.cfg` 328 B `351dd698…`;
- exactly one `.pth`, `Lib/site-packages/distutils-precedence.pth` `2638ce9e…`;
- no `._pth` and no customize module;
- model revision 18/18 metadata files;
- 20.9 GiB free.

**Privilege.** RID 8192, not elevated, not admin, is enforced inside P1, P2 and P3 and recorded for each. Both authoring CLIs are elevated, so the token is only established by the coordinator's limited entry.

**Ceilings** are unchanged: 5 units, 0 retries, 300 s route, 240 s preflight, 60 s per unit, 512 MiB job (`0x2200`), 32 MiB output, 4 MiB logs, 128 files, 2/1 GiB disk. The per-unit file count rises to about 16 (adding `supervisor-release.json`), about 89 in total.

## 4. Executed checks (normalized copies in [gate/](gate/))

| Check | Result |
| --- | --- |
| Author r2 `build_stage1a_artifacts.py --verify --repo` (export) | exit 0; 5 files, 44 cases |
| Author r2 `eval-offline` | 44/44 |
| Author r2 `eval-wp46-bridge` | 3/4, exit 1: XB2 declared-but-unprojected convention, unchanged from v1 |
| Author r2 `check-token` | exit 3 (this CLI is elevated) |
| Author r2 `verify-manifest --roots <claude>` | exit 0 before and after my r2 plan existed; `role_local_structural_ok` |
| **r2 e2e** (9 r2-format synthetic runs, author `score-run` and my adapter + `check.py`; expectations frozen in `408eda5b` before running) | **9/9 variants as expected for both scorers** on the first run: repaired, wrongcause, old_profile_u01, birth_outside, suspend0, probe0, extra_hook, no_release, late_scorer_read. In the repaired run both scorers give u01 P, u02 P, c01 M, c02 U, c03 M; all 5 control records are P; my u01/u02 have 0 missing atoms. Supplements: post-run share-read reads, raw commitments, DLL origins and P2 OS-7 all P. |
| v1-format e2e with the updated adapter (regression) | 4/4, unchanged |
| **Blind pre-opening fixtures** (`check.py`, profile and `units.json` unchanged since `686dc6d8`) | cases 32/32, bridge truths 17/17, routes 3/4. The one miss is my frozen R2 route fixture, which was not single-cause and has been kept since selftest-01. |
| My 17 pre-opening bridge truths via the author's r2 `eval-offline` | r2-01: 15/17. My converter dropped `scope`, so XB1h was evaluated; fixed in `5fdbd152`. r2-02: **16/17**. The sole difference is XB1g (author U, mine M; both fail closed). |
| Reviewer `repro.py pre` (my plan) | export digests verified; intake exit 0 |

**Blind vs new fixtures.** The blind (pre-opening) set is scored by unchanged `check.py` code, so its outcomes are unchanged. The new, post-exposure r2 fixtures exercise the adapter on r2 semantics; their outcomes are the 9/9 above. No pre-opening expectation was edited or retuned.

## 5. Classification of what remains

**Safety or feasibility blockers: none.**

**Measured success criteria.** These are scientific outcomes the route will measure, not reasons to withhold it:
1. Venv selection by `__PYVENV_LAUNCHER__` on the real Q0 venv (R-F9; observed only synthetically).
2. The guard's effect on the real `.pth` (C2's falsifier).
3. The full nested medium-token chain, which neither author has executed. First execution is the live route. A crash is recorded as a unit error with the remaining units unattempted and 0 retries. That is a feasibility outcome, not a safety risk: every process is owned, job-bounded with `KILL_ON_JOB_CLOSE`, and inert.
4. DLL origins under the live loader.

My frozen prediction remains u01 P, u02 P, c01 M, c02 U, c03 M ([units.json](../expectations/units.json)). A genuine M or U on any unit would be the result, not a reason to retune.

**Residual non-blocking notes.**
- `trace["clock"]="filetime_100ns"` mislabels the QPC `call`/`returned` fields. This is cosmetic; my adapter ignores the label.
- The original register rows `cpu.env.closed_allowlist_31` and `cpu.env.PATH` stay expected M, reported but not decision-scope.
- XB1g and XB2 bridge conventions.
- The Π₁ₐ accounting is unchanged from [review.md](review.md) §5: 105 rows; 97 bound, 5 pending, 3 contrary or superseded and reported; 107 decision obligations per unit.

**Deferred to Stage 2 (Rev_2).** D1–D3, assessed against the appendix in §6.

## 6. Exact-value XB1 appendix (64bc9894): separate verdict

**Accepted as a Stage-1a offline fix of the default-mode false pass.** It is not a Stage-2 binding.

| Mode | Observation |
| --- | --- |
| r2 default predicates (unchanged r2 scorer, inactive in Stage 1a) | **False P persists**: my XB1b (stage-2 `GPU-Z` with lease `GPU-Y`) gives P, and my EC11 (guard kept as `stdlib` at stage 2) gives P. Confirmed with the author's own `verify-regression-default-false-p` (all_verified true; WP-0046 bridge 3/4 preserved). |
| Required explicit-expectation mode (`bridge_exact.py`, separate frozen plan, exact-only, defaults disabled) | Author suite 27/27 (15 M, 8 U, 3 P, 1 deferred). **My 19 independently authored controls: 19/19.** Under my own plan with a reviewer-chosen tag (`GPU-7d1f-reviewer`), these behave as follows. |
| ↳ wrong values | The author's `GPU-Y` is M, and so are the case variant, trailing space and typed absent. The exact value is P. |
| ↳ no reference plan | U, never P (EC03/EC04), including for the wrong-UUID XB1b. |
| ↳ smuggled candidate predicate or lease | Ignored, M (EC05). |
| ↳ missing endpoint plus wrong value | M with both keys retained (EC08). A missing early endpoint alone is U. |
| ↳ guard endpoints | Guard kept at stage 2 is M (EC11); guard absent early is M (EC12). |
| ↳ plan contents | Declared key absent from the plan is U (EC13). A non-exact `in_set` plan is M_static_plan (EC18). A wrong plan digest pin is refused (exit 1, no verdict; EC19). |
| ↳ gates | Undeclared change without a plan is M, with the missing reference retained (EC15). Rev_2 false is M; preflight U is U. |
| Inactive Stage-2 boundary | At scope 1a the bridge is reported as deferred, even with wrong values (EC14; XB1h). |
| Independent historical comparison | My 17 pre-opening truths (`fixtures/bridge-expected.json`, unchanged, sha in `gate/bridge-exact-01.json`) under the author's plan give **16/17** full agreement. The sole difference is XB1g. WP-0046 XB1 (wrong early endpoint) is M. |

**Remaining for Stage 2 (Rev_2).** The real leased UUID must be bound in a separately frozen plan, and exact mode, not defaults, must be required at the bridge (D1). The single stage-2 guard value must be frozen (D2). The bridge conventions must be unified (D3). No device work was done.

## 7. Plans and commands (private absolute; public symbolic)

| File | sha256 | Purpose |
| --- | --- | --- |
| `@speed_root/WP-0047/claude/launch-plan.json` | `58d181a1a13201f50ff47f659cd17ecb4a99fcf20584b6f114ecb32af6d17361` | **Launch-only**, for the coordinator's limited entry: `{argv: [@base/python.exe, -I, -S, -B, @export/docs/research/WP-0047/r2/stage1a_supervisor.py, run, --roots <claude roots.json>, --out @run_root], cwd: @worktree, timeout: 300}` |
| `@speed_root/WP-0047/claude/ready-plan.json` | `f8049d67d1740604e8175c6e94fd61d6a034d1187a9e09d3f916b827b087d802` | Full plan: pins, paths, and steps pre / route / post. Public twin: [ready-plan-r2-public.json](ready-plan-r2-public.json). It was regenerated once so that its reviewer-tool pins match the committed tools; the intermediate `dd2de332…` was overwritten before any use. The `pre` step ran under that intermediate plan, and the two differ only in those tool pins. |
| `@speed_root/WP-0047/claude/ready-plan-d643007c.json` | `d6884519f721a7cffa7f8688fe1bc4d70b8132a40d18d20ab73f1544cddbc305` | Preserved earlier NOT-READY plan |
| `@aux` = `decisive-01-aux-r2/admission.json` | see [admission-binding-r2.json](admission-binding-r2.json) | Frozen A4 PATH rule, A5 OS values, 10 source digests, plan digest `24e5b6f8…` |

Sequence (`@run_root` = `decisive-01`, confirmed absent at 04:40Z):
1. **pre** (done): `@base/python.exe -I -S -B @worktree/docs/reviews/WP-0047/tools/repro.py pre --plan @speed_root/WP-0047/claude/ready-plan.json`, timeout 300.
2. **route** (coordinator only): run `launch-plan.json` through the limited ordinary-user entry.
3. **post**: `@base/python.exe -I -S -B @worktree/docs/reviews/WP-0047/tools/repro.py post --plan @speed_root/WP-0047/claude/ready-plan.json`, timeout 600. It runs the author's `score-run` from the export, my post intake, adapter and `check.py`, and writes a normalized summary. It launches no Q0 child.

**Shared vs separate.** The live collector (P1/P2/P3) is the author's exact r2 bytes. Separately implemented by me: the static intakes, the raw→obs adapter (raw files only), HMAC recomputation, module-origin re-hash, post-run share-read reads, raw-commitment re-hash, and `check.py` with full-record control matching.

## 8. Reviewer tooling and changes

| Commit | Content |
| --- | --- |
| `408eda5ba2f18a7da3d6c16ee533a9eb1bf5070a` | Gate tooling, r2 raw expectations, exact-bridge controls and plans, frozen before execution |
| `5fdbd1529a9048f835c244ad0b357c8edb16b640` | `bridge_cross` scope fix |
| This record's commit | Publication |

All post-exposure changes are labelled in the code:
- `--source-rel` options;
- the launch-only plan output;
- r2 adapter mappings (release-bounded hold; read open/close interval; recorded flush; P2 OS-7 supplement). An r2 unit without a release record yields U rather than falling back to P2's exit.

`check.py`, `profile.json`, `units.json` and all pre-opening fixtures and expectations are unchanged.

**Hygiene correction.** My earlier leak checks in `make_ready_plan.py` and `publish_prerun.py` spelled the local account name as a literal pattern; those versions are in `f0518d98`, which is immutable. From this commit on, the pattern is derived at run time, and no public file in this area contains it.
