# WP-0047 / 002: Independent review and reproduction of the Stage 1a direct-stock CPU rehearsal

- Report path: `docs/agent-reports/eld-rd-reviewer/WP-0047/002_2026-12-03_review_eld-rd-reviewer.md`
- Sequence reservation: INDEX.md WP-0047 reservation (base `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c`); path confirmed by coordinator at `0ae7502faceef49ce1cb55bc93fac43ae0841212`
- Category: review
- Author / agent ID: eld-rd-reviewer
- Actual model / effort: claude-opus-5-5 (Claude Opus 5.5); high requested; the effort actually applied is not exposed
- Execution environment: Claude Code CLI on Windows 11; base CPython 3.12.10, run `-I -S -B` for every tool. This CLI is elevated (RID 12288, observed). The live route ran only under the coordinator's limited ordinary-user wrapper.
- Published by: eld-coordinator (transport); authored and committed by eld-rd-reviewer
- Timestamp: 2026-12-03T00:00:00Z (UTC date of this report; the commit time is authoritative)
- Repository / branch: jackgumpe/eledgercare / review/wp-0047-stage1a
- Base revision: `9422408e58d22b26ba4da54c7bd9e2f2a5f8306c`
- Deliverable revision: `d0c40a226a57aa84e09ae9153eca46f318c74e66`
- Previous report: WP-0046 / 002 (`c9bc4015877224d2d5fe2dfb3cd39bb0dc600b80`)
- Related or reviewed reports:
  - WP-0047 / 001 (eld-owner-probe), `09a3f5f252bf1dfac7dea9fe113cb030edd3b044`, deliverable `2d0a95f608130282e364b179014a538cd2ab92be`;
  - author exchange reply `3d556081c014bc10d8ec5ef00ae9d9d665ba1f02`;
  - executed candidate r2: freeze `fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a`, consolidation `2dc63e2a2896ec452fef0db07819441cd09fd9d0`;
  - exact-bridge appendix `64bc9894b718b023b097d30c9435e5fa0536fb49`;
  - coordinator admission `502e196191a7815fa154987616996e0459f53af5`.
- Status: ready-for-review
- Next owner: eld-coordinator (WP-0047 / 003, verification and disposition)

## Summary

This is an independent non-author review and a separate reproduction. I authored no observer, scorer or collector code that was executed live.

**Pre-run gate.** I rejected the first candidate `d643007c`. B1 (stdlib meta-path finders recorded as `builtins.type`) would have made every unit a false M, and R1 (controls matched by verdict only) would have let controls pass for the wrong cause. I admitted r2 `2dc63e2a` as READY: B1, R1 and the witness gaps R2–R5 were fixed and verified on synthetic runs in both scorers.

**Live run.** The coordinator ran my launch-only plan once. The route had 5/5 units, 0 unattempted, 0 timeouts, 0 retries, 0 operational errors, ordinary token, exit 0, 20.938 s.

**Two original outcomes, both kept unchanged.** Both come from the same shared r2 collector:

| Scorer | u01 | u02 | c01 | c02 | c03 | Route |
| --- | --- | --- | --- | --- | --- | --- |
| Author r2 scorer, native, each route | P | P | M | U | M | P (5/5 full-record matches) |
| My frozen checker, my route (blind expectations) | M | M | M | M | M | M |

My only extra atoms are the two A5 `PATHEXT` atoms (child and supervisor). My frozen pre-run equality expected the reviewer-CLI value. The executing session supplied the registry system value, which lacks `.CPL`. Everything else in all five units equals my frozen records.

**Scientific result for Stage 1a, within its cut.**
- Direct launch of the unmodified base interpreter selects the real Q0 venv through `__PYVENV_LAUNCHER__`.
- `SETUPTOOLS_USE_DISTUTILS=stdlib` suppresses the third-party `_distutils_hack` on every unit, including `-I`.
- The startup closure is stdlib-only.
- The original WP-0046 31-key and literal-PATH rows are M, as predicted.
- Custody of every protected original is witnessed from the worker to the scorer.

**Not decided.** Stage 1b (torch and DLLs), Stage 2 (device, bridge, D1–D3), inference and private replay.

## Objective and acceptance criteria

The scope is WP-0047 Stage 1a only (`docs/coordination/WP-0047/assignment.md`):
- independent fixtures and oracle frozen before exposure;
- pre-run source review and an admission decision;
- one coordinator-admitted reproduction route of five cold units (u01, u02 standard; c01 `-I`; c02 omitted flags; c03 omitted member);
- independent scoring from original evidence;
- comparison with the author's actual evidence;
- an explicit classification of all 105 Π₁ₐ obligations.

Acceptance means honest per-unit P/M/U by actual cut, with conflicts and missing atoms both retained. Mismatches are not reclassified after opening. No raw transcripts, keys or host paths go into Git.

## Change inventory

The base-to-deliverable diff `9422408e..d0c40a22` adds 133 files, all under `docs/reviews/WP-0047/`; nothing is modified or deleted elsewhere.

| Action | Path | What and why | Commit |
| --- | --- | --- | --- |
| Added | `README.md`, `preflight.md`, `plan.md` | Research preflight (claims C1–C7; guard allowed under K1–K7) and frozen plan | `b3eb89e3` |
| Added | `intake/` (4) | Read-only Q0 static intake (65/65 pins); inert non-Q0 dev fixtures D0–D2 (run in this elevated CLI) | `b3eb89e3` |
| Added | `expectations/` (2) | Profile over 105 rows plus 5 amendments; frozen unit records | `b3eb89e3` |
| Added | `fixtures/` (61) | 32 cases, routes, 17 bridge truths with answers; post-run R2b and first-key regressions, labelled | `b3eb89e3`, `fcd5d1a1`, `68de1534` |
| Added | `results/` (3) | Self-test results and command log | `68de1534`, `e21cdcf3` |
| Added | `tools/` (28) | Normal-entry checker, adapter, generators, plans, exports, analysis, comparison. Post-exposure changes are labelled in the code. | through `d0c40a22` |
| Added | `prerun/` (27) | d643007c review (NOT ADMITTED); r2 gate (READY); gate evidence; bridge-exact controls and plans | `f0518d98` (transported by coordinator), `408eda5b`, `5fdbd152`, `5c804b98` |
| Added | `live/` (3) | My route's independent results, analysis and commitments, frozen before comparison | `1c1b361d` |
| Added | `comparison/` (2) | Route comparison and machine-readable unit summary | `d0c40a22` |

This report is committed separately afterwards. No external writes were made. Private artifacts stay in my scratch: raw run, plans, receipts, HMAC keys, observation records and exports.

## Decisions and rationale

1. **The guard key** `SETUPTOOLS_USE_DISTUTILS=stdlib` was allowed for Stage 1a only. Without it, the hash-pinned `.pth` imports `_distutils_hack` (claim C1). With it, the branch short-circuits on every path (C2). Under it, a later `import setuptools` would fail on 3.12, which is a Stage-2 decision (D2).
2. **Admission.** `d643007c` was NOT ADMITTED (B1, R1, R2–R5). r2 was READY, with no safety or feasibility blocker; residual risks were classed as measured outcomes.
3. **The A5 M stands as my original result.** It is not refit. It records that OS pass-through values depend on the executing session, which is the drift R-F4 anticipated.
4. **Post-opening diagnostics are labelled and not decisions.** These are: removing the A5 atoms, the role-root atoms in the cross-check, the claims check, and the PATHEXT registry provenance.

## Verification

### Pre-run and live (summary; details in the linked records)

| Check | Environment / revision | Result | Evidence |
| --- | --- | --- | --- |
| Blind self-test of my checker | `68de1534`, rerun after each amendment | cases 32/32, bridge truths 17/17, routes 3/4 (my R2 fixture, kept) | `results/`, `prerun/gate/selftest-04.json` |
| v1 review: author offline entries; synthetic raw e2e | `d643007c` | 35/35; bridge 3/4; e2e 4/4 once my comparator was fixed (e2e-01 was 3/4 from that defect) | `prerun/review.md` |
| r2 gate: author offline entries | `2dc63e2a` | build 0; 44/44; bridge 3/4 | `prerun/gate/peer-offline-r2-01.json` |
| r2 gate: synthetic raw e2e, 9 variants, both scorers | `408eda5b` expectations | 9/9 | `prerun/gate/prerun-e2e-r2-01.json` |
| Exact-bridge appendix | `64bc9894` | author suite 27/27; my 19 controls 19/19; my 17 truths 16/17 | `prerun/gate/bridge-exact-01.json` |
| **Live route** (coordinator, plan `58d181a1`) | admission `502e1961`; r2 `fb7d5a4f` | exit 0; RID 8192; 20.938 s; 5/5 units; `errors.json` `{}` | `live/results.md` |
| Raw manifest: share-read hashes of 97 files | own route | equals `private-commitments.json`; 5/5 unit commitments | `live/commitments.json` |
| My frozen check on my route | `check.py`, `units.json` unchanged | M ×5; route M; extras = A5 PATHEXT only | `live/analysis.json` |

### Comparison (offline, post-opening)

| Check | Result | Evidence |
| --- | --- | --- |
| Author exports `09a3f5f2` / `3d556081` | 64/64 and 65/65 equal manifest and Git | `comparison/comparison.md` |
| Author route raw directory (authorized read-only): manifest | 97 files, 662,618 B; equals commitments | same |
| Author r2 scorer offline rescore, both routes (disjoint output) | equal to native inline; P/P/M/U/M; qualified | `comparison/unit-summary.json` |
| My frozen check, author route cross-check | M ×5; extras = A5 PATHEXT plus 2 role-root atoms; 0 unexplained | same |
| Claims check, both routes | 11 distinct processes / 15 token records; conhost not observed; coarse-return failures on 4 author edges and 1 of mine; admitted bracket 10/10 both; exit codes 0 on 20/20 behind `SystemExit: 0` files | same (`claims_check`) |
| Read-only registry lookup of PATHEXT | HKLM system value = route value (11 entries); no HKCU value | `comparison/comparison.md` §2 |

**Not run:** any further native launch, retry or new trial; Stage 1b/2/3; per-process CPU time (not recorded by the collector); the author's wrapper receipt (not read; quoted as author-reported).

## Review map

- **Executed candidate:** `docs/research/WP-0047/r2/` at `fb7d5a4f` (manifest `24e5b6f8…`).
- **Author evidence:** `docs/research/WP-0047/decisive-01/` at `2d0a95f6`; `/001` at `09a3f5f2`; reply `docs/research/WP-0047/exchange/observed-exchange-reply.md` at `3d556081`.
- **My evidence:**
  - `docs/reviews/WP-0047/prerun/{review.md,final-admission.md}`
  - `docs/reviews/WP-0047/live/{results.md,analysis.json,commitments.json}`
  - `docs/reviews/WP-0047/comparison/{comparison.md,unit-summary.json}`
- **Code:** `tools/check.py` (frozen scorer), `tools/adapt_gemini.py` (raw → observation adapter), `tools/claims_check.py`, `tools/compare_routes.py`.

### Per-unit reconciliation (both routes; full lists in `unit-summary.json`)

| Unit | Author scorer (native = offline rescore) | My frozen checker | Earliest finding (mine) | Cause of difference |
| --- | --- | --- | --- | --- |
| u01, u02 | P; 0 conflicts, 0 missing | M; conflicts = 2 PATHEXT | `PATHEXT.child_env` | A5 session drift |
| c01 | M; `command.orig_argv` + 4 flags (`isolated`, `ignore_environment`, `hash_randomization`, `utf8_mode`) | M; `interpreter_options` + the same 4 flags + 2 PATHEXT | `interpreter_options` | A5 only (cause otherwise matches) |
| c02 | U; 18 `flags.*` missing; first findings are 15 minimal flag roots | M; 18 `flags.*` missing retained + 2 PATHEXT conflicts | conflict `PATHEXT.child_env`, finding `flags.bytes_warning` | A5 only (missing set matches) |
| c03 | M; `inventory.omit:rehearsal-payload.bin` | M; `inventory.omit.rehearsal-payload.bin` + 2 PATHEXT | `inventory.omit…` | A5 only |

- **Agreement:** full records against each scorer's own frozen records — author 5/5, mine 0/5. Verdict-only — mine 2/5 (c01, c03).
- **Observation boundary:** the route PATHEXT is first observable at P1's OS receipt, at recorder entry, before the preflight.
- **Π₁ₐ (105 rows), my scoring:** u01 and u02 have 102 P / 2 M, the two M being the original `closed_allowlist_31` and `PATH` rows (predicted). c01 adds `hash_effective` and `route_rehearsal` M; c02 has `hash_effective` U; c03 adds `original_inventory` M. The author's `original_register_compatibility` agrees on both original rows.
- **Holds:** the 4 WP-0046 hard holds are bound, and the 5 pending rows are observed.

### PATHEXT reconciliation (asked explicitly)

**Observed in both limited-task routes:** `.COM;.EXE;.BAT;.CMD;.VBS;.VBE;.JS;.JSE;.WSF;.WSH;.MSC` (11 entries, `50036ff8…`). This is identical at every hop: P1 receipt, P2's own capture, P3 launch, P3 child. It equals the registry system value.

**My frozen reference (A5):** the same value with suffix `;.CPL` (12 entries, `a6e17897…`). It was captured in my elevated CLI session, and that session showed the same value before and after the run.

**Supervisor-relative propagation** passes (P). It is circular by construction: P2's and P3's environments are generated from P1's receipt. It shows lossless propagation, not equality with any independent reference.

**Pre-frozen equality** fails (M). It is the only measurement in Stage 1a that is sensitive to cross-session drift.

**The author's causal attribution is not supported.** The data show that the route value is the registry value, not that a medium token "omits `.CPL`". The `.CPL` belongs to my CLI session's inherited environment, from an unobserved ancestor.

## Risks, disagreements, and unfinished work

1. **Sole remaining verdict disagreement: A5 versus relational R-F4.** It is not a measurement disagreement: both scorers see identical bytes. The author's frozen predicate is relational; mine is pre-frozen equality. Both original verdicts stand.
   - **Decision needed (coordinator, Rev_2 scope):** for Stage 1b/2, freeze OS pass-through values from the **executing** session (an ordinary-user read-only intake through the same limited entry), or carry them through the bridge projection with exact endpoint predicates.
   - **Evidence:** `comparison/comparison.md` §2.
2. **Author claims that exceed the receipts.** These need correction in `/001` successors, not in the evidence:
   - "15 processes" (11 distinct);
   - `conhost` (inferred);
   - "u01/worker" coarse lag (4 edges in the author's run);
   - analysis §3 prose numbers (the machine records are correct);
   - the elevation-based PATHEXT explanation (the registry value is the observed source).
3. **Bridge conventions:**
   - XB1g: author U, mine M; both fail closed.
   - XB2 (3/4): declared but unprojected.
   - The r2 default predicates still falsely pass XB1b. The exact-value entry fixes this offline; binding the real leased UUID is D1.
   - D1–D3 are deferred to Rev_2.
4. **Shared-collector limits.** Common-mode collector errors are undetectable by either scorer:
   - the self-recorded launch environment;
   - P1 acting as both recorder and scorer;
   - the single-copy nonce;
   - the `flushed` field;
   - collector-reported probe results.

   My independent parts mitigate this but do not remove it. Same-user adversaries are excluded by scope.
5. **Diagnostic noise.** Spurious `error-*.json` files (`SystemExit: 0`; real exit codes are 0) appear in every unit of both routes. The fix is `except Exception` in any successor source.
6. **My own process failures, all retained:**
   - D1 dev attempt 01 (wrong executable path);
   - the R2 fixture was not single-cause;
   - the `first_finding` defect, fixed at `68de1534`;
   - the e2e-01 comparator sort;
   - the `bridge_cross` scope omission, fixed at `5fdbd152`;
   - the `live_analysis` path normalization;
   - in `f0518d98`, the immutable history, leak-check code spelled the local account name; the pattern is derived at run time from `5c804b98` onward.
7. **Unfinished by design:** Stage 1b, Stage 2, inference, private replay. This report claims no extra stage.

## Handoff

- **Next owner:** eld-coordinator, for WP-0047 / 003 verification and disposition, and transport of `review/wp-0047-stage1a`.
- **Bounded next decision:** accept Stage 1a as measured. Two outcomes stand on one shared collector: the author P route, and my M route attributable solely to A5 session drift. Choose the OS pass-through binding rule before any Stage 1b/2 release.
- **Deliverable SHA:** `d0c40a226a57aa84e09ae9153eca46f318c74e66`. Independent pre-comparison evidence is at `1c1b361dcb4bbdb21719f53a770e81ac3febea3c`.
- **Report path:** `docs/agent-reports/eld-rd-reviewer/WP-0047/002_2026-12-03_review_eld-rd-reviewer.md`. Its publication SHA is given in the handoff message after the separate commit.
- **Publication receipt:** local only. Nothing has been pushed; remote confirmation is pending with the coordinator.
