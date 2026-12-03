# WP-0047 Stage 1a: route comparison after opening (eld-rd-reviewer)

## Bases

| Item | Value |
| --- | --- |
| My independent evidence (frozen before comparison) | `1c1b361dcb4bbdb21719f53a770e81ac3febea3c` |
| Author canonical `/001` | `09a3f5f252bf1dfac7dea9fe113cb030edd3b044` (deliverable `2d0a95f6`) |
| Author exchange reply | `3d556081c014bc10d8ec5ef00ae9d9d665ba1f02` |
| Exports verified | 64/64 and 65/65 files equal their manifests and Git |
| Executed source, both routes | r2 `fb7d5a4f`, unchanged through `3d556081` |
| Machine-readable rows | [unit-summary.json](unit-summary.json), from `tools/compare_routes.py` and `tools/claims_check.py` |

All work here is offline. No launch was made.

Under the explicit authorization, I read the author route's original raw directory read-only, and only that directory. Its 97 files (662,618 B) equal the author's `private-commitments.json`, and every unit's `raw-commitments.json` matches.

## 1. Per-unit outcomes by route and scorer

Provenance is kept separate in every row:
- **native** means written inside the live run;
- **offline** means re-executed by me afterwards;
- **cross-check** is post-opening.

| Route / scorer | u01 | u02 | c01 | c02 | c03 | Route | Full-record match | Verdict-only match |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude, my frozen `check.py` (blind expectations) | M | M | M | M | M | M | 0/5 | 2/5 |
| claude, author r2 scorer native | P | P | M | U | M | P (qualified) | 5/5 | 5/5 |
| claude, author r2 scorer offline rescore | P | P | M | U | M | P | 5/5 | 5/5 |
| gemini, author r2 scorer native | P | P | M | U | M | P (qualified) | 5/5 | 5/5 |
| gemini, author r2 scorer offline rescore (mine; equal to native) | P | P | M | U | M | P | 5/5 | 5/5 |
| gemini, my frozen `check.py` cross-check (post-opening) | M | M | M | M | M | M | 0/5 | 2/5 |

Every extra conflict in my rows is classified; none is unexplained:
- **A5 `PATHEXT`:** `PATHEXT.child_env` and `PATHEXT.supervisor_env`, in every unit of both routes.
- **Role-root, cross-check only:** `entry_script` (the author's worker ran from the author's worktree) and `coordinator_roots_manifest` (the author's pin is `78761a3b…`, mine `60d57a28…`).

Without those atoms, every unit of both routes equals my frozen record (P/P/M/U/M). That statement is a post-opening diagnostic, not a rescoring; the prebound verdicts stay as above.

In c02 under my scorer, the 2 PATHEXT conflicts and all 18 `cpu.hash_effective::flags.*` missing atoms are both retained, so the verdict is M. The first conflict is `PATHEXT.child_env` and the first finding is `flags.bytes_warning`. Under the author's scorer, c02 is a pure U (18 missing, 0 conflicts).

**Earliest observable boundary.** The route value enters at P1's OS receipt (recorder entry, before the preflight). My atoms evaluate it per unit, and my obligation order puts c01's `interpreter_options` and c03's `inventory.omit` ahead of it.

**Timings (collector capacities):**

| Route | Wall | Preflight | Units | Unattempted | `errors.json` |
| --- | --- | --- | --- | --- | --- |
| claude | 20.141 s | 10.265 s | 1.859–2.000 s | 0 | `{}` |
| gemini | 21.703 s | 10.531 s | 1.922–2.765 s | 0 | `{}` |

Both routes ran 97 files, with peak job commit 43.4 MB. My wrapper receipt reports 20.938 s; the author's wrapper value of 22.515 s is author-reported and I did not read its receipt.

## 2. PATHEXT: value, provenance, and the two predicates

| Source | Value | Digest |
| --- | --- | --- |
| Both live routes: P1 receipt = P2 own capture = P3 launch = P3 child | `.COM;.EXE;.BAT;.CMD;.VBS;.VBE;.JS;.JSE;.WSF;.WSH;.MSC` (11) | `50036ff8…` |
| Registry `HKLM\…\Session Manager\Environment` (read-only lookup); `HKCU\Environment` has no PATHEXT | the same 11 | — |
| My reviewer CLI session (elevated, RID 12288), pre and post intake: the frozen A5 reference | the 11 plus `.CPL` (12) | `a6e17897…` |

- **Supervisor-relative propagation** (author R-F4; my `cache_and_os_keys_18` and supplement) is P in both routes. It cannot detect cross-session drift: P2's environment is built from P1's receipt, and P3's launch environment is built from the same receipt. Equality is therefore by construction and shows lossless propagation, not correctness against a reference.
- **My pre-frozen equality (A5)** is M on PATHEXT only. That is my original prediction failing on a real session difference.
- **Correction to the author's attribution** (reply §2, `/001` D-POST-01). The data do not show that a medium-token session "omits `.CPL`". The route value **is** the registry-defined system value. The extra `.CPL` belongs to my CLI session's inherited environment; which ancestor added it is not observed. Elevation itself is not shown to change PATHEXT.

## 3. Author claims checked against the bytes

| Claim | Receipt | Classification |
| --- | --- | --- |
| "ordinary token … on all 15 processes" (`/001`, analysis §4) | 11 distinct Python processes per route (1 recorder, 5 supervisors, 5 workers); 15 token **records** (P1 recorded per unit); all ordinary | count conflates records with processes |
| `conhost.exe` explains `job_total_processes` 4/2 (D-POST-02) | Counts are 4 (outer) and 2 (worker) on 10/10 edges per route; 1 creation event; all debug pids are the child; **no process-image enumeration is recorded** | inference, not observation |
| Coarse-return FILETIME lag "on u01/worker" (D-POST-03) | `birth ≤ returned_ft_coarse` fails on 4 author edges (u01.worker, c02.outer, c02.worker, c03.outer) and 1 of mine (c02.worker). The admitted bracket (coarse before, precise after) holds 10/10 in both routes. | understated; the bracket itself is sound |
| analysis §3 prose: base 103,192 B, launcher `589bf9be…`/275,920 B, `pyvenv.cfg` 273 B | The author's own `preflight.json` (and mine) record 104,952 B, `0b471133…`/274,424 B and 328 B | transcription errors; machine records correct |
| "all 106 rows observed P on u01/u02" plus "2 rows M under unamended text" | Under the amended rows P; the original `closed_allowlist_31` and `PATH` are M (both scorers agree) | wording only |
| `error-*.json` benign | 20 files (10 per route), each `SystemExit: 0`; real worker and supervisor exit codes are 0 on 20/20 | spurious diagnostics, not failures |

## 4. Shared-collector limits (same-route biases)

Both scorers read the same raw bytes from the same r2 collector, so neither can detect a common-mode collector error. Such errors would include:
- P2's self-record of the launch environment;
- P1 acting as both recorder and scorer;
- the single-copy nonce;
- the `flushed` field;
- write-probe results reported by the collector.

My independent parts are the raw manifests, post-run share-read reads, HMAC recomputation, module re-hash, static intakes, and frozen scoring.

## 5. Bridge conventions (offline, unchanged)

- The r2 default predicates still falsely pass XB1b (stage-2 `GPU-Z` against lease `GPU-Y`).
- The exact-value entry rejects it. On my 17 truths it agrees 16/17; the only difference is XB1g (author U, mine M; both fail closed).
- WP-0046 XB2 is 3/4 under the author's declared-unprojected convention.
- None of these was exercised live, since the bridge is a Stage 2 matter.
