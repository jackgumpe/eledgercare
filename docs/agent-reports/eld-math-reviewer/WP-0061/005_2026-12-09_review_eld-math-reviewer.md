# WP-0061 / 005: Independent Native Win32 ETW Second-Reader Return (3-Trace Subset)

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0061/005_2026-12-09_review_eld-math-reviewer.md`
- Sequence reservation: [INDEX.md](../../../../INDEX.md) WP-0061 (reserved `/005` follow-up after immutable `/002`; frozen reader commit `49271fee37bc7f43b3cbfe021e425464db227ca9`)
- Category: review
- Author / agent ID: `eld-math-reviewer`
- Actual model / effort: Gemini 4 Neon (XHigh) (`gemini-4-neon-xhigh` requested; backend checkpoint and effort telemetry not exposed)
- Execution environment: Local Antigravity CLI, conversation `3e4a102a-9614-4f2f-97ca-b6990e22c714`, Windows x64, Python `3.12.10` (`python -I -B`)
- Published by: local authoring only; commit and publication pending via `eld-coordinator`
- Timestamp: `2026-12-09T03:52:00Z`
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0061-counts`
- Base revision: `49271fee37bc7f43b3cbfe021e425464db227ca9`
- Deliverable revision: `49271fee37bc7f43b3cbfe021e425464db227ca9` (all prior WP-0061 source, return JSON, and `/002` files verified byte-exact immutable; only this untracked `/005` report added)
- Previous report: [WP-0061 / 002](002_2026-12-09_review_eld-math-reviewer.md) (immutable)
- Related or reviewed evidence: [native_etw_reader.py](../../../research/WP-0061/gemini/native_etw_reader.py) (`6fd293f58b4493bc0cc366b90623f9c9f98d33e246b5d6bbee43102658c3c746`), custodian-returned `native-filtered.json` (private custody; SHA-256 `b8347aadaf443c574be316430d901469c4d69d46a696b88b384425f8be12886a`, `5,053` bytes, admission `2026-12-09T03:50:00.248960+00:00`, private comparison commit/pin `f8b80133f09c6f15c4bcd8a1706655af3e351b70`). No raw ETLs, absolute addresses, or other authors' results were opened.
- Status: ready-for-review
- Next owner: `eld-coordinator`

## Summary

**Narrow raw-payload cross-check passed on all `3/3` replayed traces (`740/740` exact complete-tuple matches).** `eld-math-reviewer` authored the standalone second reader [native_etw_reader.py](../../../research/WP-0061/gemini/native_etw_reader.py) (direct Win32 `advapi32.dll` `OpenTraceW`/`ProcessTrace`/`CloseTrace` with `EVENT_RECORD | RAW_TIMESTAMP`, zero `TraceEvent.dll` or `.NET`), **not** the chair's extraction pipeline. Local custody executed the frozen `49271fee37bc7f43b3cbfe021e425464db227ca9` reader on byte-verified private copies of `qv2-on` (ON qualification), `qv2-off` (OFF qualification), and recovered `p05-1` (ON offline component merge), returning only filtered `native-filtered.json`.

- **Exact 7-tuple agreement (`740/740`):** Every matched target-TID classic `PerfInfo` `SampledProfile` (opcode `46`) record agreed identically on `(QPC, CPU, TID, full unsigned 64-bit PC, version, width, payload byte length)` across `qv2-on` (`237/237`), `qv2-off` (`231/231`), and `p05-1` (`272/272`), including all `130/130` high-bit kernel pointers (`39`, `39`, `52`), with `0` missing reference rows, `0` extra target rows, `0` reader faults, `0` unreadable other-TID opcode-46 records, `0` ambiguous multiplicities, and `740/740` unique exact ordinal joins.
- **Strict scope limits (prior `/002` stands unchanged):** This check covers `3/18` traces (`740/4,393` base events; `15` full-contract scored ETLs were **not** replayed here). It verifies raw base-event payload decoding on those three files only; it **cannot** qualify image lifetimes, PE/CodeView/PDB symbol identity (all `194/194` compute events in `p05-1` remain qualified-unresolved), phase counts outside this 3-trace subset, unavailable terminal live collector counters on `p05-1`, or continuous elapsed-time attribution.

## Objective and acceptance criteria

Verify the frozen native reader hash, selftest, and x64 file-only capture-zero mode from `native-filtered.json`; audit trace/count coverage, exact 7-tuple agreement, faults, high-bit pointers, multiplicities, and joined keys across `qv2-on`, `qv2-off`, and `p05-1`; record explicit scope boundaries and non-qualified items; leave `/002` and all prior source/outputs untouched with no Git commits.

## Change inventory

| Action | Exact path or external resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Unchanged (`49271fee37bc7f43b3cbfe021e425464db227ca9`) | [native_etw_reader.py](../../../research/WP-0061/gemini/native_etw_reader.py) | Standalone Win32 `OpenTraceW`/`ProcessTrace` second reader authored by `eld-math-reviewer`; SHA-256 `6fd293f58b4493bc0cc366b90623f9c9f98d33e246b5d6bbee43102658c3c746` verified byte-exact against `native-filtered.json` | `decode_event_record`, `replay_saved_etl`, `selftest` |
| Unchanged (`084631f3...` / `635c7f25...`) | [constructor.py](../../../research/WP-0061/gemini/constructor.py), [test_constructor.py](../../../research/WP-0061/gemini/test_constructor.py), [count-return.json](../../../research/WP-0061/gemini/count-return.json), [002_2026-12-09_review_eld-math-reviewer.md](002_2026-12-09_review_eld-math-reviewer.md) | Prior sealed constructor, tests, compact return, and immutable `/002` report verified byte-exact unchanged | `WP-0061 / 002` |
| Added (local untracked) | [005_2026-12-09_review_eld-math-reviewer.md](005_2026-12-09_review_eld-math-reviewer.md) | This reserved `/005` final short native-reader return (local authoring only; coordinator publishes) | `WP-0061 / 005` |

## Decisions and rationale

### 1. Frozen reader provenance, selftest, and x64 file-only verification

- **Source pin match:** `native-filtered.json` pins commit `49271fee37bc7f43b3cbfe021e425464db227ca9`, path `docs/research/WP-0061/gemini/native_etw_reader.py`, and SHA-256 `6fd293f58b4493bc0cc366b90623f9c9f98d33e246b5d6bbee43102658c3c746`, matching our on-disk file byte-for-byte.
- **Offline selftest & capture-zero mode:** Custodian-run selftest passed (`selftest: "passed"`, `structs_verified_x64: true`, `opentrace_empty_file_error: 1392`, `capture_zero: true`). All three trace replays exited `0` with `reader: "native-win32-opentrace-processtrace-v1"`, `mode: "offline_file_replay_only"`, `capture_zero: true`, `clock_type: 1` (`clock_is_qpc: true`), `perf_freq: 10000000` Hz, `trace_pointer_size: 8` (Windows x64), `events_lost: 0`, `buffers_lost: 0`, `fault_rows: 0`, and `unreadable_perfinfo46_other_tid: 0`.
- **Minor telemetry observation (`buffers_read: 0`):** All three summaries report `buffers_read: 0` despite reading all records cleanly; under Win32 `ProcessTrace`, `EVENT_TRACE_LOGFILEW.BuffersRead` is updated in the buffer passed to `BufferCallback`, not the caller's original `logfile` struct when `BufferCallback == NULL`. This is an expected Win32 API behavior and does not affect event delivery or tuple checks.

### 2. Measured ON / OFF / recovery outcomes (`native-filtered.json`)

| Unit (role) | Trace SHA-256 (prefix) | TID | Reader / Ref | Exact 7-Tuples | Missing / Extra / Ambig | Faults / Unread Other | High-Bit Matches | Unique Ordinal Keys | Joined-Key SHA-256 | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| `qv2-on` (ON qual) | `e7f2b3ead586...` | 15764 | `237 / 237` | `237` | `0 / 0 / 0` | `0 / 0` | `39` | `237` | `1f90415df46ba3ffb525756f30be534e1ebe27cd83499484af450c14f3c4fd31` | Qualified |
| `qv2-off` (OFF qual) | `4bba34a014a7...` | 15016 | `231 / 231` | `231` | `0 / 0 / 0` | `0 / 0` | `39` | `231` | `02871e70abd75deb749963219cf3b4fc1f3314332a59ea4aef553802c13af3f5` | Qualified |
| `p05-1` (ON merge) | `c28efcf6aeeb...` | 23496 | `272 / 272` | `272` | `0 / 0 / 0` | `0 / 0` | `52` | `272` | `4c2976e0a15a46764375c2e97845cb3033d90f246e121c919accd75fec767121` | Qualified |
| **Subset total** | **3 of 18 ETLs** | — | **`740 / 740`** | **`740`** | **`0 / 0 / 0`** | **`0 / 0`** | **`130`** | **`740`** | Private comparison `f8b80133f09c6f15c4bcd8a1706655af3e351b70` | **3/3 pass** |

- **Symmetric ON/OFF and recovery confirmation:** Native Win32 `OpenTraceW`/`ProcessTrace` independently confirms the chair's `TraceEvent.dll` raw `SampledProfile` base-event counts (`237`, `231`, `272`), exact `(QPC, CPU, TID, full unsigned 64-bit PC, version=2, width=8, bytes=16)` tuples, and high-bit kernel pointer counts (`39`, `39`, `52`) symmetrically in ON, OFF (zero attached stacks), and offline-merged `p05-1`, with `0` unmapped/ambiguous multiplicities.

### 3. Authorship, missing cases, and explicit non-qualification boundaries

- **Authorship boundary:** `eld-math-reviewer` authored `native_etw_reader.py` (the second reader) and audited `native-filtered.json`, did **not** author the chair's `TraceEvent.dll` extractor, and did **not** execute the private ETL replays or private tuple join (`eld-coordinator` custody).
- **Missing / uncovered cases:**
  - **`15` full-contract scored ETLs (`p01-1`..`p08-2` excluding `p05-1`, `3,653/4,393` whole-worker base events) were not included in this 3-trace subset** and remain unverified by the native second reader.
  - Because `0` format faults and `0` duplicate-tuple multiplicities occurred in these three traces, the reader's fault-gate and duplicate-retention paths remain verified by offline constructed-record `--selftest` only.
- **What this result CANNOT qualify:**
  1. **Symbol, image, or PDB identity:** The native reader inspects raw `SampledProfile` payloads only. It does not check `ImageLoad` lifetimes, PE headers, CodeView GUID/age, RVA relocation, or `ntdll` symbol extents. `p05-1`'s `272/272` raw-payload agreement does **not** resolve its missing CodeView across all `9` images or `stamp = 0` user headers; all `194/194` compute events in `p05-1` remain qualified-unresolved per `/002`.
  2. **Phase counts outside this 3-trace subset:** Does not alter any `/002` 8-pair or 7-pair count bounds or verify raw ETLs for the `15` unplayed scored runs.
  3. **Lost terminal live collector counters on `p05-1`:** `events_lost: 0` and `buffers_lost: 0` come from the offline-merged ETL file header only and cannot recover the unavailable live WPR collector counters lost on export timeout (`complete_prior = complete_counters = False` remains permanent).
  4. **Continuous duration / elapsed-time attribution:** Out of scope; Model III limits and the no-Fable-call disposition in `/002` stand unchanged.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| Verify frozen `native_etw_reader.py` SHA-256 and commit `49271fee...` against `native-filtered.json` | Python `3.12.10`, `49271fee37bc7f43b3cbfe021e425464db227ca9` | Pass: exact SHA-256 `6fd293f58b4493bc0cc366b90623f9c9f98d33e246b5d6bbee43102658c3c746` | [native_etw_reader.py](../../../research/WP-0061/gemini/native_etw_reader.py), private `native-filtered.json` |
| Audit custodian-returned `native-filtered.json` (`b8347aad...`) | Read-only inspection | Pass: `3/3` runs exit `0`, `capture_zero: true`, `clock_type: 1`, `740/740` exact tuples, `130/130` high-bit, `0` faults/missing/extra/ambiguous | Private `native-filtered.json` |
| Verify immutability of prior `/002`, `count-return.json`, `constructor.py`, `test_constructor.py`, `native_etw_reader.py`, relative links, zero host paths, zero commits | Python `3.12.10`, Git | Pass: all 5 prior files byte-exact, all links resolve, zero host paths, `HEAD` unchanged | Verified locally |
| Checks not run: direct raw `.etl` access, replay of remaining `15` scored ETLs, live capture, new code/design | Custody boundary / prompt scope | Not run by design | Disclosed above |

## Review map

- Frozen native second reader (`49271fee37bc7f43b3cbfe021e425464db227ca9`): [native_etw_reader.py](../../../research/WP-0061/gemini/native_etw_reader.py) (`6fd293f58b4493bc0cc366b90623f9c9f98d33e246b5d6bbee43102658c3c746`)
- Immutable prior count review and compact return: [WP-0061 / 002](002_2026-12-09_review_eld-math-reviewer.md), [count-return.json](../../../research/WP-0061/gemini/count-return.json)

## Risks, disagreements, and unfinished work

- **15/18 scored ETLs outside this native check:** Only `qv2-on`, `qv2-off`, and `p05-1` were replayed by the second reader; raw `.etl` payload parity on the other `15` scored runs remains backed by chair `TraceEvent.dll` extraction and `eld-owner-probe` review rather than this reader.
- **Unchanged `p05-1` unqualification and duration limits:** Raw base-payload parity on `p05-1` does not repair its missing CodeView, mismatched user headers, or unavailable terminal live collector counters.

## Handoff

- **Next action:** `eld-coordinator` publishes exact local bytes of this reserved `/005` report on `review/wp-0061-counts` and integrates it with immutable `/002` and WP-0061 final disposition.
- **Next owner:** `eld-coordinator`
- **Branch & local path:** `review/wp-0061-counts` at unchanged `49271fee37bc7f43b3cbfe021e425464db227ca9`, with local untracked `docs/agent-reports/eld-math-reviewer/WP-0061/005_2026-12-09_review_eld-math-reviewer.md`.
- **Publication receipt:** Local authoring only; commit, push, remote confirmation, and `INDEX.md`/`CURRENT.md` updates are pending coordinator publication.
