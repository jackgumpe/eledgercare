# WP-0047 Stage 1a: reviewer review and reproduction plan (frozen before exposure)

Owner: eld-rd-reviewer (claude-opus-5-5; high requested). Route `claude`, run root `@run_root` = `decisive-01` under my private scratch. I have no live unit, no Q0 child and no peer exposure before this freeze.

## 1. Roles and independence

| Element | Source | Independence |
| --- | --- | --- |
| Expected profile, unit records, fixtures, bridge cases | mine (`expectations/`, `fixtures/`) | Derived from WP-0046 register-r2, the coordinator intake and my read-only intake only. |
| Static preflight hashing | mine (`tools/static_intake.py`), run immediately before my route | Independent of the author's preflight. |
| Launch code (recorder, supervisor, worker) | **the author's exact reviewed observer**, if I use it; disclosed as shared | Shared source. My own route, roots, run root and raw evidence. |
| Adapter from raw evidence to `wp47-claude-obs/1` | mine, written after exposure, disclosed as post-exposure | Reads only raw files: receipts, events, member bytes, seal and key. It never reads the author's P/M/U labels. |
| Scoring | mine (`tools/check.py`) | Every atom is computed from instances, timestamps, digests and sets. |
| HMAC verification | mine, with the unit's private key | Recomputes the tag over the sealed body. |
| Post-run integrity read | mine, with a fresh `FILE_SHARE_READ`-only handle per member | Byte equality to the seal. It does not count as a custody-overlap witness. |

Copying the author's verdict is not reproduction. My verdict for a unit counts only if `check.py` derives it from that unit's raw evidence.

## 2. Schedule and ceilings (published, unchanged)

The schedule is five serial cold units in the order u01, u02, c01, c02, c03, with concurrency 1, 0 retries and no stock unit before freeze.

Ceilings:
- 300 s route, 240 s preflight and 60 s per unit;
- job commit limit 536,870,912 B with `KILL_ON_JOB_CLOSE`;
- 32 MiB output, 4 MiB logs, 128 files;
- at least 2 GiB disk free at start and at least 1 GiB during;
- 0 GPU leases, 0 CUDA calls, 0 torch imports.

My static preflight took 8.1 s.

- **u01, u02:** standard `a*` with K, decisive. Expected P.
- **c01:** `["-I"] + a*` with K. Expected M with exactly the 5 conflicts in `units.json`.
- **c02:** standard command; the observer omits `sys.flags` from the startup receipt. Expected U with exactly the 18 `flags.*` atoms missing.
- **c03:** standard command; `rehearsal-payload.bin` omitted from both I and R. Expected M with `inventory.omit.rehearsal-payload.bin`. `inventory.unsealed.rehearsal-payload.bin` is also allowed if the file exists on disk.

Stop rules:
- **Before the first launch:** any K5 preflight change (`pyvenv.cfg`, `.pth`, customize, `._pth`); any static-pin mismatch; a non-ordinary token in any live receipt; a ceiling overrun.
- **During the route:** a decisive unit that exits non-zero or raises an unhandled exception stops the route. The remaining units are recorded as unattempted and are never retried.
- **Controls:** a control's verdict is recorded and does not stop the remaining controls.
- **Always:** partial artifacts are fenced and hashed.

## 3. Admission prerequisites (coordinator)

The coordinator:
1. launches the route through its limited scheduled-task entry with an ordinary non-admin medium token;
2. serializes it as the sole active CPU route;
3. binds the exact source commit and file digests, input digests, complete argv per unit, the PATH value (A4), the 7 OS values (A5), my `profile.json` and `units.json` digests, and the plan artifact digest.

I verify the actual token inside each live receipt (recorder, supervisor, worker, scorer). The elevation state of this CLI session is not evidence.

## 4. Raw witnesses the candidate must emit (pre-run review checklist)

An absent field yields U on the listed atoms, so a candidate that omits any of these fails review before launch.

| Witness | Raw fields | Atoms |
| --- | --- | --- |
| W1 caller | outer recorder's own creation record for the supervisor `[pid, creation FILETIME]`; supervisor self-instance; thread id of the `CreateProcess` call | `cpu.route_rehearsal::caller` |
| W2 lifetime | returned `hProcess` instance; `CREATE_PROCESS_DEBUG_EVENT` instance; `CompareObjectHandles` result; worker self-instance; one FILETIME clock for t_before, birth, t_returned, t_resumed, worker start/end, exit event, finish; ResumeThread count; exit code; debug-event pids; job limit flags, memory limit and membership | `child_join`, `order.*`, `suspend_count`, `job.*`, `exit_code`, `debug_scope` |
| W3 file | per member: writer instance, `CREATE_NEW`, `FILE_SHARE_READ`, flush; `(volume serial, file index)` at worker, supervisor view and scorer; link count; filesystem name; write-probe error 32 while held; transfer time ≤ writer close time | `member.<k>.*` |
| W4 origin | sealed body (caller, child, unit, nonce, member identities and digests); tag; private key path for my verification | `seal.hmac`, `seal.binding`, `sha_chain` |
| W5 scorer | scorer token; fresh open with `OPEN_EXISTING`, `GENERIC_READ`, `FILE_SHARE_READ` only; open/close times bracketed by the supervisor hold; read digest | `scorer_share`, `overlap`, `identity_chain` |
| W6 module origins | the `__spec__.origin` (or file) of every `sys.modules` entry at cut1a; `sys.meta_path`; `sys.path_hooks`; ordered `sys.path` | `module.<name>.origin`, A3, `sys_path.<i>` |
| W7 environment | complete `lpEnvironment` as passed; complete child `os.environ` at cut1a; supervisor's own 7 OS values | A1, A2, A4, A5, env rows, sentinels |
| W8 flags and metadata | the 18 `sys.flags` fields typed (bool vs int); `importlib.metadata` name→version map; `find_spec` results for the 3 forbidden names | `cpu.hash_effective`, dist rows |
| W9 resources | unit wall seconds; peak job commit; output, log and file counts; disk free at start and minimum | `limits` |

## 5. Pre-run source and fixture review of the author's candidate (next turn)

1. Verify that the author's frozen commit and file digests equal the admission binding.
2. Read every line of the recorder, supervisor, worker and scorer.
3. Confirm:
   - the worker imports only stdlib;
   - no `.pth` or startup mutation, monkeypatching or masking of origins;
   - no use of `-S`;
   - `K` handled per K1–K7 (preflight §4);
   - `cpu.env.closed_allowlist_31` reported, not rebound;
   - PATH concrete;
   - c01/c02/c03 perturbations exactly as in §2;
   - custody scoped to I∩E;
   - the bridge relation with per-delta predicates, deferred at s=1a.
4. Run my fixtures and bridge cases through the author's scorer (through my adapter, if the schemas differ) and the author's fixtures through mine. Report agreement both ways and every disagreement with its discriminating case.
5. Give a written allow or block with precise fixes. Only then does the route proceed to admission.

## 6. Comparison and reconciliation

After both parties freeze:
1. For each unit, compare my derived verdict, conflict set and missing set with (a) my frozen `units.json` and (b) the author's published unit records.
2. Report agreement counts and differences, including my own failed predictions, without rewriting them.
3. Resolve a disagreement by one exchange and one evidence reconciliation, then escalate with pinned evidence.

## 7. Decision rule

V₁ₐ = P iff u01 and u02 are each P over the 107 decision-scope obligations, all three controls match their frozen records exactly, and distinct process instances and original objects across the five units are each P.

Original-register rows are reported alongside. `cpu.env.closed_allowlist_31` is expected M on every unit, and `cpu.env.PATH` is expected M under the A4 proposal. These are disclosed consequences of the declared amendments.

The decision does not extend to Stage 1b or Stage 2, torch, DLLs, the GPU, the model or private replay.
