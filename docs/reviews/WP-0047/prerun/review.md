# WP-0047 Stage 1a: independent pre-run review of the observer candidate (supplemental record)

**Decision: NOT ADMITTED.** The exact reviewed candidate is `d643007c94383fbc8eed4d9e13420be1a8f1883a` (source frozen at `a60c5e39`; source-manifest sha256 `ed006a0e…7dda`). One source defect, B1, would make every decisive unit a false M, and one decision-logic defect, R1, lets controls pass for the wrong cause. The machine-usable fix list is [findings.json](findings.json).

- Reviewer: eld-rd-reviewer, claude-opus-5-5, high requested.
- This record is supplemental and is not the canonical `/002`.
- My own pre-exposure freeze is `e21cdcf3` (unchanged). This review's tooling commits are listed in §7.
- Scope: I launched no Q0 target unit and no Q0 child, and invoked no standalone Q0 interpreter. All checks are offline, static read-only or inert.

## 1. Inputs and byte identity

- The coordinator-supplied export (`peer-prereview/`): 18/18 files match `manifest.json`.
- Every published file equals its Git blob at `d643007c` (and at `a60c5e39`, where present). `a60c5e39..d643007c` adds three evidence files and changes no source.
- My private export (git archive of `docs/` and `evaluation/synthetic/` at `d643007c`, extracted to a new directory): 17/17 `docs/research/WP-0047` blobs equal Git, and 13/13 source-manifest digests match (`tools/export_peer.py`).
- `roots-commitments.json` at my worktree hashes to `a6a31454…01cc`, equal to the value frozen in `expected-live-schema.json`. My manifest `60d57a28…06e9` is an accepted commitment.

## 2. What I read and what it does

I read every line of `win_coop.py`, `stage1a_supervisor.py` and `stage1a_worker.py`, and `stage1a_scorer.py` (all of the scoring and bridge code).

**Topology.** The route is a chain of direct `CreateProcessW(0x08000006)` launches of `@base/python.exe`, each with its own job (`0x2200`, 512 MiB, read back):
1. P1 (outer recorder and scorer, `-I -S -B`) creates P2 (unit supervisor, `-I -S -B`).
2. P2 creates P3 (worker, `-s -P -B -u`, or `-I -B -u` for c01).

**Process references.** Every process handle is either the CreateProcess-returned handle of an owned child or a `CREATE_PROCESS_DEBUG_EVENT` handle of that same debuggee, joined by `CompareObjectHandles`. `DuplicateHandle` pulls read views only from those owned children. No unrelated process is opened, no debugger is attached to an existing process, and no privilege is changed.

**Custody.** The worker uses a two-step `ReOpenFile` handoff:
1. writer (`CREATE_NEW`, `FILE_SHARE_READ`);
2. read bridge (shares read and write), then the writer is closed;
3. a read-only view that shares read only, then the bridge is closed.

P2 pulls the views and seals the receipt with an HMAC. P1 pulls them again, verifies the HMAC, and fresh-opens each member with `FILE_SHARE_READ` only.

**Startup guard on all paths.**
- P1 and P2 run with `-I -S` and assert that `site` is absent, so they process no `.pth` at all.
- Only P3 has site. Its `e_launch` (33 keys) and child environment (32 keys) contain `SETUPTOOLS_USE_DISTUTILS=stdlib`.
- c01's `-I` keeps the key in `os.environ`, so the venv is still selected and the `.pth` branch stays guarded (my D1-V3; the author's DEV-DISC-04).
- The recursive globs in preflight and in each worker find exactly the pinned `Lib/site-packages/distutils-precedence.pth` and no customize or `._pth` file. They take about 2 s.
- No foreign DLL is loaded in Python processes on this host (my own process: 28 modules, 0 outside `@base`/SystemRoot).

**Ceilings and stops.**
- 300 s route wall; 240 s preflight with guard ticks; 60 s per unit (worker 50 s).
- File, byte, log and disk checks run between units.
- Zero retries: the route breaks on the first unit error and lists the rest as unattempted.
- `errors.json` and `capacities.json` are always written.

**Tokens.** P1, P2 and P3 each require RID 8192, not elevated, not admin. Both authoring CLIs are elevated (author RID 12288, documented; mine RID 12288, observed with `check-token`, exit 3). The medium-token behaviour of the nested chain has therefore never been executed by either party. Its first execution will be the coordinator's limited-entry route.

## 3. Defects

**B1 (blocking).** `sys.meta_path` contains the finder classes themselves. `type(f)` is therefore `type`, and the worker records `builtins.type` three times, while the frozen expectation (and the scorer) uses `_frozen_importlib.BuiltinImporter`, `…FrozenImporter` and `_frozen_importlib_external.PathFinder`.
- Observed inertly with a `-I -S` one-liner.
- On synthetic raw runs in the author's exact formats, the author's own `score-run` scores every unit M on `meta_path.0–2`. c02 becomes M instead of U, and the route cannot qualify. Five cold units would be spent on a guaranteed failure.

**R1 (blocking for the decision).** `score_run` matches the controls by verdict alone. The frozen `expected_per_unit_records` already carry the exact conflict and missing keys, but they are not used.
- Synthetic `wrongcause` run: c01 carries an extra `PYTHONPATH` and c03 omits the wrong member.
- The author's route still qualifies (`route_qualified_stage1a: true`). My full-record matcher rejects it.

**R2–R5 (required for my independent witnesses; the fixes are one record or one benign probe each).**
- R2: a FILETIME pair around `CreateProcess`, so the birth bracket uses one clock. WP-0045 precedent: 4/4 live.
- R3: ResumeThread's previous suspend count.
- R4: a write-open probe returning 32 while the views are held. WP-0045 precedent: `denied == 32`.
- R5: `sys.path_hooks` captured at the startup cut.

Without these I score exactly 6 atoms U per standard unit, and my u01/u02 verdict would be U (fallback F-R2R5 in findings.json). I am not waiving them.

**Recommended N1–N6** and **Stage-2 deferrals D1–D3** are listed in findings.json. The most consequential deferral is D1: the default CUDA late predicate accepts any `GPU-…` value, so the XB1b wrong-UUID probe passes. It must be bound to the lease at `Rev_2`.

## 4. Executed checks (all `-I -S -B`; private outputs, normalized copies in `results/`)

| Check | Result |
| --- | --- |
| Author `build_stage1a_artifacts.py --verify` (export) | exit 0; `pi_1a_total` 106, 0 hard-unbound |
| Author `eval-offline` on 35 frozen cases | 35/35 |
| Author `eval-wp46-bridge` on WP-0046 XB1–XB4 | 3/4, exit 1, as in the author's own record. XB2 adds missing `bridge.CUDA_VISIBLE_DEVICES` (declared-but-unprojected delta convention); no false P. |
| Author `check-token` (this CLI) | exit 3: RID 12288, elevated 1, admin true. Not evidence for the live route. |
| Author `verify-manifest --roots <claude>` | exit 0 before my plan existed. After my `ready-plan.json` existed: ValueError, plan-digest mismatch (N3). |
| My 17 bridge truth cases via the author's `eval-offline` | 14/17 full agreement. Every wrong, missing and missing-plus-conflict combination agrees. Differences: XB1g U vs M and XB1h "deferred" (both predicted), XB1j preflight-U→M (not predicted). None is a false P. Default-predicate probe XB1b: P (D1). |
| `prerun_e2e` (four synthetic raw runs; author `score-run` and my adapter + `check.py`) | e2e-01: 3/4. In the as_frozen variant my comparator compared lists in emission order against a sorted list; the sets were identical. Fixed in `658c451e`. e2e-02: 4/4 as frozen in `prerun/raw-expected.json`, for both scorers. |
| My self-test after the disclosed `check.py` amendment (selftest-03) | cases 32/32, bridge 17/17, routes 3/4: the same frozen R2 fixture miss as before, unchanged |
| `repro.py pre` / `post` on test plans (synthetic repaired run) | Both scorers give u01 P, u02 P, c01 M, c02 U, c03 M. Reviewer route P; author qualified true; static state unchanged pre→post. |

## 5. Π₁ₐ accounting

All 105 WP-0046 Π₁ₐ keys are present in the author's register, plus the guard row (106). The author labels all 106 bound.

My frozen profile classifies the same 105 rows:
- 97 bound;
- 5 pending (source pin and four live rows waiting on the candidate, plus `limits` waiting on admission);
- 3 contrary or superseded but reported: `cpu.env.closed_allowlist_31` (expected M), `cpu.env.PATH` (expected M under A4) and `cpu.controls` (register c01 record).

Five declared amendments (A1–A5) bring the decision scope to 107 obligations per unit. The author amended those three rows in place under the WP-0046 keys, with explicit notes and predeclared deviations DEV-01…05. That is explicit, but nothing in its scorer evaluates the original 31-key text (N6).

The candidate's raw evidence feeds all of my atoms except R2–R5. Where the candidate does not observe something, I take it from my own independent static intake: observed static digests, the model revision from `.cache` metadata, the `.pth` and customize inventories, and free disk.

c01 uses `-I -B -u`, not the `-I -s -P -B -u` my frozen record assumed. The outcome is the same: the identical four flags plus the interpreter-option atom (D0). My frozen `units.json` stays unchanged.

## 6. Reproduction route (after release only)

`ready-plan.json` (private; sha256 `d6884519…c305`; public twin [ready-plan-public.json](ready-plan-public.json)) has three steps:
- **pre:** `repro.py pre`. Verifies the export digests and runs my static intake. Refuses if `decisive-01` exists.
- **route:** coordinator limited entry only. `@base/python.exe -I -S -B @export/docs/research/WP-0047/stage1a_supervisor.py run --roots <claude roots> --out @run_root`, timeout 300, cwd `@worktree`.
- **post:** `repro.py post`. Runs the author's rescore, my static intake again, my adapter and `check.py`, and writes a normalized summary.

**Shared vs separate.** The live collector (P1/P2/P3) is the author's exact bytes. Separately implemented by me:
- static intake before and after the route;
- the raw→obs adapter, which reads raw files only, never the author's labels;
- HMAC recomputation;
- module-origin re-hashing under my roots;
- post-run `FILE_SHARE_READ`-only member reads;
- raw-commitment re-hashing;
- `check.py` scoring with full-record control matching.

**Paths.** `@source` in my roots (my review area) differs from the executed export directory, so the author's summary field `source_dir_matches_roots_source` is expected to be false. The executed bytes are pinned by digest. No roots amendment is requested: the frozen candidate accepts only committed manifests, so a new roots file would be rejected.

`decisive-01` does not exist. The admission binding (A4 PATH rule, A5 OS values, 13 source digests, plan digest) is frozen in `decisive-01-aux/admission.json`, with a public normalized copy in [admission-binding-d643007c.json](admission-binding-d643007c.json).

The plan is **NOT READY** and is bound to `d643007c` only. After a repaired freeze I will:
- review the diff against `d643007c`;
- regenerate the export, admission and plan;
- re-run `prerun_e2e` (updating `raw_fixtures.py` only if the repaired field names differ from findings.json, and saying so) and `bridge_cross`.

## 7. Changes in this review

My frozen pre-exposure artifacts (`expectations/`, `fixtures/` and earlier results) are unchanged. The tooling commits are:
- `686dc6d8`: tooling and raw expectations, frozen before execution;
- `658c451e`: comparator sort fix;
- `cc472c12`: `repro.py`;
- the publication commit for this record.

Changes to earlier tools:
- `check.py` gains one disclosed alternative FILETIME witness source for the birth bracket. Nothing is relaxed, and selftest-03 shows no regression.
- `static_intake.py` now also records observed digests, free disk and UTC time.

Nothing was pushed.
