# WP-0061 / 001: Non-author runtime and source review of the original instruction-sample extraction

- Report path: `docs/agent-reports/eld-owner-probe/WP-0061/001_2026-12-10_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0061, eld-owner-probe /001 (date updated to 2026-12-10 at `4271e9f5d8afb0ac2d0772d8ae75dc422b131e68`)
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`); high was requested; the runtime does not report effort
- Execution environment: Claude Code CLI on the original Windows 11 x64 PC, offline; Python 3.12.10; advapi32 saved-file ETW consumer; MSVC 14.51 `dumpbin`
- Published by: eld-coordinator (the author makes no commits)
- Timestamp: 2026-12-10T22:39:42Z (prepublication draft, SHA-256 `7fb20308…`, preserved by the chair); revised before publication by the same author after one author–chair reconciliation, on the same session, branch and archive
- Revision note: this revision changes text only. No trace was reread and no observation or primary count changed. See "Author–chair reconciliation" at the end.
- Repository / branch: eledgercare, `research/wp-0061-runtime`, worktree w061-claude
- Base revision: `4271e9f5d8afb0ac2d0772d8ae75dc422b131e68` (includes chair evidence `4f3fe1a2ae8e2e0c852a852d6257698f5a97f195` and supplementary image check `72830674`)
- Deliverable revision: uncommitted files under `docs/research/WP-0061/claude/` plus this report; the chair commits them
- Previous report: none by this author in WP-0061
- Related or reviewed reports: eld-coordinator WP-0061/004; eld-math-reviewer WP-0061/002 and /005
- Status: ready-for-review
- Next owner: eld-coordinator (/006 reconciliation and disposition)

## Summary

**Verdict for the named runtime/source gate: QUALIFIED ACCEPT.**

I wrote my own reader, using the native Windows saved-file API and sharing no code with the chair or Neon. I ran it on scratch duplicates of all 18 original ETLs: both qualification captures, the 15 completed scored captures and the recovered p05-1 merge. For every published base-event row it reproduced the original ordinal, QPC, CPU, event version, pointer width, payload size, lifetime flag, mode, module and relative address: 4,393 of 4,393 rows. The originals' hashes were unchanged before and after the run, and each duplicate was deleted.

Independently of the chair's DIA script, I bound the optimized CRC leaf to the half-open extent **[973856, 974316)**. Four sources agree on that extent, and no disjoint or cold fragment exists.

The qualifications concern how far the archive can be replayed and how the results are labelled. None of them changes a frozen primary count.

1. **The replay depends on a binary that has since changed.** `project.py` binds images by reading the live System32 path. The installed ntdll has changed since extraction (it now has a different SHA-256, PE stamp and RSDS GUID). Rerunning the frozen extractor today would not reproduce the published identities. The published rows remain valid. Future replays should bind to the content-addressed component-store copy the chair recovered.
2. **One p05-1 candidate status misdescribes its cause.** Two different fields are involved. All 189 p05-1 ntdll rows carry the public row field `reason = ntdll_build_unqualified`, which is accurate: the capture has no CodeView record. Separately, the candidate image binding inside those rows (`candidates[].status`) reads `image_header_mismatch`. That status comes from the chair's indexed TraceLog module record, whose ImageId (PE stamp) is 0 because the recovery merge contains no KernelTraceControl ImageID or RSDS events at all. The raw image-load record for the worker's ntdll in the same capture matches the pinned size, stamp and checksum. Attributing these rows to the archived build is my labelled conditional sensitivity (Section 3), not an observation.
3. **The wrapper sensitivity is incomplete but loses nothing.** It omits two pieces of CRC-path code: the `crc32` thunk and an unnamed callee of `crc32_z`. No sample in any of the 18 traces falls in either, so no count changes.
4. **The class rule is stricter than the evidence requires for 15 events.** Eleven p05-1 events are upper-half (kernel) addresses. Four user addresses lie in mapped images other than ntdll (three in p05-1, one libffi-8 address in p02-1). Under x64 Windows address-space rules these are K and H respectively, without needing build identity.

## Objective and acceptance criteria

The assignment (INDEX WP-0061; the seven-page handoff, pages 2 and 6; the kickoff, item 2) asked me to review the chair's original base-event extraction as a non-author. I was to check the pointer, width, version and count; the QPC, PID/TID and lifetime limits; whether a stack is required or only optional; the high-bit cases; the captured ntdll RSDS against the local hash, DIA extents and independent PE `.pdata`; and the p05-1 recovered cases and same-instance metadata. I was also to state what is observed and what is model-dependent, give the strongest timing alternative and the next decision, and address the roles addendum and Fable only where a decision could change.

The gate passes if: (a) an independent reading of the originals reproduces the published rows; (b) the CRC extent is bound without approximating from the nearest symbol; and (c) custody and confidentiality are preserved.

## Change inventory

| Action | Path | Content |
| --- | --- | --- |
| Added | `docs/research/WP-0061/claude/etl_audit.py` | Independent native ETW reader and auditor. It works on hash-verified scratch duplicates and outputs aggregates only. |
| Added | `docs/research/WP-0061/claude/runtime-audit.json` | Filtered result for all 18 units: checks, row-by-row comparison, compute counts, custody receipts and exploratory stack delays. Boot time and image bases appear only as equality-group labels. |
| Added | `docs/research/WP-0061/claude/summarize_audit.py` | Tabulates the audit, paired counts, sign-flip enumeration and leave-one-out means. |
| Added | `docs/research/WP-0061/claude/stack_delay.py` | Exploratory per-workload totals of stack-record delay (ON only). |
| Added | `docs/research/WP-0061/claude/symbols_check.py` | Its own PE, `.pdata`, unwind-chain, MSF/PDB, S_PUB32 and section-contribution parsers, plus a `dumpbin` branch audit. |
| Added | `docs/research/WP-0061/claude/symbols-check.json` | The extent proof data, in RVAs only. |
| Added | `docs/research/WP-0061/claude/disasm_rva.py` | Prints any RVA range with image-relative operands. |
| Added | `docs/research/WP-0061/claude/public_regions.py` | Counts published rows in each CRC-path region, plus the p05-1 same-build sensitivity, using public data only. |
| Added | `docs/research/WP-0061/claude/p051_metadata.py` | Boolean-only check of the chair's private TraceLog ntdll record. |
| Added | `docs/research/WP-0061/claude/agents_patch_check.py` | Compares the Fable section across page 7, the addendum, the patch and HEAD. |
| Added | this report | — |

Nothing outside `docs/research/WP-0061/claude/` and this report was modified. The originals, copies, `maps.json`, `raw.tsv` and the component-store DLL/PDB were only read. Private scratch duplicates were deleted. One private run log and replay outputs remain in the private provider folder.

## 1. Where is the optimized CRC leaf? (symbol extent)

**Question.** Which half-open RVA set `E ⊂ [0, SizeOfImage)` of ntdll build `a0f81bf5…` holds the instructions of `crc32_sse42_simd_`? A sample with relative address `r = p − b` (where p is the observed pointer and b the image base, as on handoff page 2) belongs to class C exactly when `r ∈ E`.

**Image.** The current System32 ntdll is *not* the pinned build. It has SHA-256 `7506e16a…`, a different PE stamp and checksum, and RSDS `803c635f-…`/1. I therefore used the chair's copy recovered from the component store, in my private folder. It has SHA-256 `a0f81bf5c610c0ff…`, SizeOfImage 2,539,520, stamp 2,729,984,534, checksum 2,601,644 and RSDS `44294cbd-55e8-cd67-b3d5-6b689f03152d`/1. All of these equal `ranges.json`.

**PDB.** The PDB from the prior WP-0057 cache has SHA-256 `26d65ee8…`, identical to the chair's copy. Its GUID is `44294cbd-…`. The DBI-stream age is 1, equal to the RSDS age and to the age the chair's DIA reported. The PDB info-stream age is 4.

**Four independent sources, one extent.** All four agree on `E = [973856, 974316)`.

| Evidence | Result |
| --- | --- |
| PDB S_PUB32 (my own MSF parser; not DIA) | One public at 973856. Previous public: `crc32_z` at 972944. Next public: `crc32_avx512_simd_` at 974324. Adjacency only; no length is inferred from it. |
| PE `.pdata` RUNTIME_FUNCTION | Exactly [973856, 974316). Unwind v1, flags 0 (not chained). Of the 5,668 entries, none chains to it, so there is no disjoint or cold fragment. No entry overlaps it. |
| DBI section contribution | Exactly [973856, 974316), compiland `crc32_simd.obj`, containing only this public. |
| `dumpbin` linear disassembly | 104 instructions, one `ret`. All 4 direct branches land inside. The last byte (974315) is an `int 3`, so it can never be a sampled IP. Eight `0xCC` bytes follow before the next entry. |
| Chair's DIA (as published) | One fragment, 973856 + 460 bytes. Agrees. |

**Boundary case.** An address `r = 974316` lies outside E; it is `0xCC` padding before `crc32_avx512_simd_`. Any `r` in the 47-byte gap [973809, 973856) before E is also outside E. That gap is not all padding: it holds 7 padding bytes, the unnamed helper [973816, 973847) described below, and 9 more padding bytes.

**Wrapper nuance.** The workload's call chain is:

- `RtlComputeCrc32`, a 5-byte `jmp` at [1067040, 1067045), has no `.pdata` entry and lives in compiland `checksum.obj`. It jumps to `crc32`, not to `crc32_z`.
- `crc32` lives at [1057156, 1057172) in `crc32.obj` and has no `.pdata` entry. It does `test rdx,rdx; je; mov r8d,r8d; jmp crc32_z`.
- `crc32_z`, at [972944, 973809), calls `crc32_sse42_simd_` directly if `len ≥ 64` and the SIMD flag is set, or `crc32_avx512_simd_` if the AVX-512 flag is set and `len ≥ 256`.
- `crc32_z` also calls, five times, an unnamed static leaf at [973816, 973847) with no `.pdata` entry: a byte-wise table CRC in `crc32.obj`.

The chair's "including_named_wrappers" sensitivity adds only `crc32_z` and `RtlComputeCrc32`. Across all 18 traces, **zero** published rows fall in `crc32_z`, the unnamed callee, `crc32`, `RtlComputeCrc32` or `crc32_avx512_simd_`. Every ntdll CRC-path sample is inside E. The omission is therefore inconsequential here, but a broader "CRC code" class should name all five pieces. Source: `public_regions.py`.

## 2. Did the chair read the right base event? (runtime)

**Method.** `etl_audit.py` uses OpenTraceW, ProcessTrace and CloseTrace with EVENT_RECORD|RAW_TIMESTAMP (never REAL_TIME). It counts every callback as an ordinal and decodes the following:

- **SampledProfile:** PerfInfo, opcode 46. The pointer and payload TID are read at native width.
- **StackWalk:** opcode 32.
- **Image:** opcodes 10, 2, 3 and 4.
- **Process and Thread:** opcodes 1 and 2.
- **KernelTraceControl RSDS:** opcode 36.
- **Worker markers.**

The worker PID/TID come from the chair's public evidence. They are corroborated because the marker events' own header PID/TID equal them, and the marker times match the manifest.

**Observed on all 18 originals** (regenerated by me; `runtime-audit.json`):

| Check | Result |
| --- | --- |
| Custody | Each original matched its manifest SHA-256 before the run; the duplicate equalled the original; the original was unchanged after; the scratch copy was deleted. 18/18. Total events per file equal the chair's `all_events` where published (for example 780,780 for qv2-on and 901,957 for the p05-1 merge). |
| Header | Pointer size 8, clock type 1 (QPC), 10 MHz, 0 events lost, 0 buffers lost, ProcessTrace status 0, 0 callback errors. |
| Base count | ON/OFF scored 2,060 / 1,865; qualification 237 / 231. All equal `expected_count`. |
| Payload | 4,393 of 4,393 rows are version 2, width 8, 16 bytes. No pointer is zero or missing; none is non-canonical. |
| Published-row comparison | For each unit, the ordinal set equals the chair's. Ordinal, QPC, CPU, version, width, bytes, lifetime flag, mode, module and relative address are equal for 4,393/4,393 rows. The chair's TraceEvent `AllEvents` ordinal is identical to the native callback index. This is a direct row-by-row check against the public table. The relative address compared is my own absolute pointer minus my own image-load base, set against the chair's published RVA. I did not compare full absolute pointers with the chair's private extraction; the public table publishes none, and Neon's /005 covers that comparison for three traces. |
| PID/TID | All 4,393 target SampledProfile headers carry PID and TID 0xFFFFFFFF, so worker identity comes **only** from the payload TID. 47 TID-matched rows fall outside the recorded process/thread lifetime (scored 23/18, qualification 3/3). Under the public clock brackets, none of the 47 can fall in either compute window. |
| Lifetimes and markers | Process and thread start/stop, and all four markers, equal the manifest in every unit. |
| High bit | Scored ON 335 and OFF 257 (qualification 39/39). Every one lies inside exactly one kernel-mode image at its event time. Every low address lies inside exactly one worker image; no unmapped or overlapping cases. |
| Stacks | Stacks are optional to the classification. OFF captures contain **no** StackWalk records on any thread. ON: 2,059 of 2,060 scored samples have same-timestamp worker stack records, and in every case one record's first frame equals the base pointer. Zero same-event leaf mismatches, including all 272 in p05-1. The single sample without a stack is in p02-1; the chair's README identifies it as ordinal 177687, at a C address. |
| Captured ntdll identity | In 17 of 18 units the worker ntdll image-load record matches the pinned size, stamp and checksum, and a DbgID_RSDS record at that base carries the pinned GUID/age. In p05-1 the image-load record matches, but the merge contains **zero** KernelTraceControl events of any kind (no ImageID, no RSDS). |
| Same instance | All 18 captures share one logfile BootTime, one worker ntdll load base and one ntoskrnl load base. I publish only the equality group. |

**Compute-window class counts** use the public phase windows and clock brackets. No edge events occur in any of the 18 runs.

| Scored arm | Certain | C | H | K | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| ON, strict (captured CodeView required for ntdll) | 1,462 | 1,212 | 20 | 50 | 180 {C,H} |
| ON, p05-1 bound by its image-load record | 1,462 | 1,392 | 20 | 50 | 0 |
| OFF | 1,343 | 1,305 | 14 | 24 | 0 |

The strict ON row reproduces the chair's C = 1,212 and OFF exactly. The chair's ON row (H 16, K 39, unresolved 195) differs only in 15 events: 11 p05-1 upper-half addresses become K, and 3 p05-1 plus 1 p02-1 user addresses in other images become H. The decomposition is exact: 16 + 4 = 20, 39 + 11 = 50, and 195 − 15 = 180.

## 3. What these results do and do not establish

**Observed** (directly regenerated from the originals):

- The base pointers, the counts and the per-row identity of the chair's projection.
- The extent of E.
- That every CRC-path sample lies inside E.
- That no same-event stack leaf disagrees.
- p05-1's matching image-load record and its missing KTC records.
- The same-boot / same-base equality of all 18 captures.

**Conditional on stated architecture assumptions:**

- *Upper-half pointers are K.* On x64 Windows, user mode cannot execute at canonical upper-half addresses. Kernel mode cannot execute at user addresses when SMEP is enforced; this is assumed, not observed.
- *A user pointer inside a different mapped image cannot be in E.* E is an RVA set within the ntdll mapping, and two images cannot overlap in one address space at one time. Image identity is irrelevant to this exclusion.
- *p05-1's ntdll is the pinned build (labelled conditional sensitivity, not the frozen primary).* This rests on three things together. First, the observed raw image-load record matches; its PE stamp plus SizeOfImage form the symbol-server key for the binary, and the checksum also matches. Second, p05-1 shares an observed BootTime and load base with 17 captures that do carry the pinned RSDS. Third, the KnownDLLs model, under which one boot maps a single ntdll section for every process.

  *Counterexample that would break it:* a p05-1 capture from a different boot, or a hot-patched ntdll with an unchanged header. The first is excluded by the observed BootTime equality. The second is not excluded by this archive.

**Paired consequences (exact rational means per fixed workload):**

| Variant | Pairs | C | H | K |
| --- | ---: | --- | --- | --- |
| Chair primary | 7 | [87/7, 88/7] | [5/7, 6/7] | 18/7 |
| Chair primary | 8 | [−93/8, 51/4] | [1/4, 197/8] | [15/8, 13/4] |
| Disjoint-image and architecture rule only | 7 | 87/7 | 6/7 | 18/7 |
| Plus p05-1 bound by its image-load record (labelled sensitivity) | 8 | 87/8 | 3/4 | 13/4 |

The eight-pair sign ambiguity in C comes **entirely** from the missing CodeView record in one recovered merge. Under the sensitivity, pair 5 contributes C = 180 − 180 = 0, H = 0 and K = +8.

**How reliable is the seven/eight contrast?** As a count of retained samples it is exact. As evidence of an effect it is weak:

- Per-pair C for the seven complete pairs is −15, +5, +53, −6, +29, +11, +10. Five of seven are positive.
- Pair 3 alone contributes 53 of the 87.
- Leave-one-out means range from 17/3 (dropping pair 3) to 17.
- An exact sign-flip enumeration gives P(sum ≥ 87) = 15/128 for seven pairs and 30/256 for eight. This assumes the pairs are exchangeable and the differences are symmetric under no effect, so it is model-dependent.
- The OFF-first pairs carry +86 of the 87.
- **Order model.** Assume a homogeneous additive two-period model: each pair's ON−OFF difference equals the treatment effect τ, plus π if ON ran second, minus π if ON ran first. Then the OFF-first mean m₁ = τ + π and the ON-first mean m₂ = τ − π identify τ = (m₁ + m₂)/2 and π = (m₁ − m₂)/2 algebraically.
  - With the four OFF-first pairs (m₁ = 43/2) and the three complete ON-first pairs (m₂ = 1/3 under the disjoint-image rule; the chair's bounds are [1/3, 2/3]), τ = 131/12 ≈ 10.9 and π = 127/12 ≈ 10.6 (chair's upper end: 133/12 and 125/12).
  - With pair 5 at its sensitivity value of 0 (m₂ = 1/4), τ = 87/8 and π = 85/8.
  - These are algebraic decompositions, not causal estimates. The groups have only 3–4 pairs with large spread, and heterogeneity across pairs, carryover between runs and sampling uncertainty are all unmodelled. The data neither establish nor exclude either term.

## 4. Strongest alternative for the timing excess

The extra compute samples per complete workload are about +111/7 ≈ 15.9, split C 87, H 6, K 18. This is close to the +16.9 ms of extra running at the nominal 1 ms period. However, residence still cannot be inferred from it (handoff page 5, counterexample).

**Exploratory descriptive clock quantity (not in the frozen protocol; ON only; computed after the scored data were opened).**

*Definitions.* Take a worker base sample at QPC tick q that is certainly inside compute. Let S(q) be the set of StackWalk records with StackThread equal to the worker TID and EventTimeStamp equal to q. Each record s has its own header timestamp t_s. Define:

- first(q) = min over s in S(q) of (t_s − q)
- last(q) = max over s in S(q) of (t_s − q)

A "non-sample" record is a worker StackWalk record whose EventTimeStamp is certainly inside compute but equals no worker base-sample q. Its lag is t_s − EventTimeStamp.

*Values.* These are counts and sums over the eight scored ON runs, including p05-1, as means per run:

- 1,461 certain-compute samples have a non-empty S(q). There are 1,462 certain-compute samples; the one without a stack is in p02-1.
- The mean per run of Σ first(q) is 1.655 ms, and Σ last(q) is the same in every run. So in compute, every sample's records share one header time, and "last" adds nothing.
- Per-run medians of first(q) are 6.8–8.6 µs; per-run p99 is at most 55.8 µs; no lag is negative.
- Non-sample records average 289.875 per run (records, not samples), with a mean lag sum of 3.722 ms per run.

*What these numbers are.* They are emission lags between two timestamps. They are not measured costs.

- The archive does not establish that all recorder work for a sample lies inside [q, t_s].
- It does not establish that the lag is spent on the worker's CPU or charged to the worker's running time.
- It does not establish that the records are complete.

They therefore supply no measured upper bound on stack-walk cost and no partition of the +16.896 ms.

*Mathematical conditional only.* Suppose (i) all recorder work attributable to the base sample at q executes on the worker's CPU within [q, q + last(q)], and (ii) no other recorder work is charged to the worker's running time during compute. Then the recorder time charged to the worker is at most Σ last(q), a mean of 1.655 ms per scored ON workload.

Neither (i) nor (ii) is evidenced. Interrupt entry before q, buffer work after t_s, deferred user-stack capture and work on other CPUs all lie outside these intervals. I make no bound claim involving the non-sample lags, whose interval semantics are unknown.

**Competing mechanisms.** Two mechanisms produce mostly-CRC extra samples with the same IP distribution, so the archive cannot separate them:

- **(A) Recorder work charged to the worker outside its user-mode CRC instructions.** For example interrupt time, stack capture or buffer management while the worker is current.
- **(B) The worker's own CRC instructions take longer under recording load.** This can happen in two ways:
  - **(B1) Stalls at fixed frequency.** Cache, TLB or memory-bandwidth interference from about 400k system-wide StackWalk records per ON capture, roughly 2.3× the OFF event volume.
  - **(B2) Lower effective core frequency.** Power or thermal response to the higher system load.

Each can coexist with the order or position effect above.

**Smallest discriminating observation, with conditional predictions.** For the worker thread during the fixed 512-call CRC phase, measure user-mode-filtered retired instructions, unhalted core cycles and unhalted reference cycles, ON versus OFF, in counterbalanced order with a fixed frequency policy recorded.

- **Validity check:** user-mode retired instructions should be equal across arms, because the work is fixed.
- **Under (A) alone:** user-mode instructions and user-mode core and reference cycles are unchanged. The excess appears only as non-user-mode or interrupt time on the worker.
- **Under (B1) alone:** user-mode core cycles and CPI rise, and the core/reference ratio is unchanged.
- **Under (B2) alone:** the core/reference ratio *falls*. User-mode reference cycles rise. CPI measured in core cycles need not rise; it can even fall for memory-bound code, because memory latency spans fewer core cycles at a lower clock.

Neither CPI nor the core/reference ratio has a universal direction across the (B) variants. The decisive quantity is user-mode reference cycles (equivalently, user time) for fixed work, which is unchanged under (A) and increased under (B). The other ratios then separate B1 from B2.

These predictions assume the counters are correctly scoped to the worker thread and to user mode, and that counter skid at mode transitions is negligible. Counter collection also perturbs the system and would need its own ON/OFF symmetry.

This needs a new, separately authorized recording, after the chair's recorder-durability prerequisite. No archive analysis can substitute for it.

## 5. Roles addendum and Fable

**AGENTS.md.** At HEAD the Fable section equals the page-7 text, `AGENTS-Fable-amendment.md` and the lines the patch adds (whitespace-normalized). The patch base blob is `548da881…` as stated, and the patch reverse-applies cleanly to HEAD, so it was adopted exactly. No decision depends on this.

**Fable.** A memo would not change the next decision. The archive limit is explicit, and the discriminating observation above is a measurement, not an open proof. I concur with recording the pilot as unspent for WP-0061.

## Verification

All commands were run offline from `docs/` in w061-claude at base `4271e9f5`, with Python 3.12.10. Every check below was **regenerated** by me unless it says otherwise.

| Command | Result |
| --- | --- |
| `python -I -B research/WP-0061/claude/symbols_check.py --dll <private build-qualification/ntdll.dll> --pdb <WP-0057 cache ntdll.pdb> --disasm <dumpbin>` | Section 1 table; `symbols-check.json`. The first run against the live System32 file exposed the build change; `match.guid` was false. |
| `python -I -B research/WP-0061/claude/etl_audit.py --repo <worktree> --copies <private copies> --scratch <private claude/scratch> --out research/WP-0061/claude/runtime-audit.json` | 18/18 units, 0 callback errors, custody true. The p05-1 copy is under `copies/p05-1`, while the manifest names `p05-1-recovery`; the reader falls back to the unit ID only after the hash matches. |
| `python -I -B research/WP-0061/claude/summarize_audit.py` | Section 2 and 3 tables, sign-flip and leave-one-out results. |
| `python -I -B research/WP-0061/claude/stack_delay.py` | Section 4 figures. The script prints a mean per run of the Σ first and Σ last lags. Its "delay" label means emission lag. |
| `python -I -B research/WP-0061/claude/public_regions.py` | Zero rows in any CRC-path region outside E; p05-1 candidate breakdown. Uses public data only. |
| `python -I -B research/WP-0061/claude/p051_metadata.py coordination/WP-0061/ranges.json <private p05-1, p05-2 maps.json>` | p05-1: size and checksum equal, stamp 0, GUID/age unequal. p05-2: all equal. Booleans only. |
| `python -I -B research/WP-0061/counts.py` | Output parsed as JSON equals parsed `evidence/results.json` (Python `==` on the loaded objects). This was not a byte comparison. |
| `python -I -B research/WP-0061/reconcile.py` | Completes; keyed class/phase hash `3fde81d3…`. |
| `python -I -B research/WP-0061/claude/agents_patch_check.py <worktree> <source/bundle> <source/handoff.txt>` | All seven comparisons true. |

**Inspected, not regenerated:**

- `capture-image-audit.json`: the per-component p05-1 counts. My reader covers the merge only, not the four components or the interrupted export.
- Neon's `independent-native-replay.json`.
- The chair's DIA output in `ranges.json`. I did not run `symbol-names.ps1`; my extent comes from independent parsers.

**Not run:**

- Any capture, device, OCR or GPU work.
- Any administrative command.
- Kernel-image identity against current on-disk kernel files. ntoskrnl has likely changed too, and the K class here rests on the upper-half rule.

## Review map

**Relative links** (they resolve from this report's directory):

- My evidence: [runtime-audit.json](../../../research/WP-0061/claude/runtime-audit.json), [symbols-check.json](../../../research/WP-0061/claude/symbols-check.json), [etl_audit.py](../../../research/WP-0061/claude/etl_audit.py), [symbols_check.py](../../../research/WP-0061/claude/symbols_check.py)
- Chair's pins: [ranges.json](../../../coordination/WP-0061/ranges.json), [trace-manifest.json](../../../coordination/WP-0061/trace-manifest.json), [capture-image-audit.json](../../../coordination/WP-0061/capture-image-audit.json), [counts README](../../../research/WP-0061/README.md)
- Related reports, as paths from the INDEX reservations. These are not links: this worktree's checkout of `docs/agent-reports/` contains only `eld-owner-probe/`, so I could not resolve them.
  - `docs/agent-reports/eld-coordinator/WP-0061/004_2026-12-09_verification_eld-coordinator.md`
  - `docs/agent-reports/eld-math-reviewer/WP-0061/002_2026-12-09_review_eld-math-reviewer.md`
  - `docs/agent-reports/eld-math-reviewer/WP-0061/005_2026-12-09_review_eld-math-reviewer.md`

**Reviewed chair source** (SHA-256):

- `BaseSamples.cs` `2bfdc421…`
- `extract.ps1` `c8267f57…`
- `project.py` `65ec24bd…`
- `pefacts.py` `33695bbb…`
- `counts.py` `25e61e7d…`
- `symbol-names.ps1` `e1f9c4bf…`
- `ImageIdentity.cs` `424cd60e…`
- `check-image.ps1` `9b60e8a9…`
- `ranges.json` `5e0892e8…`
- `trace-manifest.json` `8a28ea9f…` (equal to the chair's resume-custody archive manifest)
- `capture-image-audit.json` `add5a725…`
- `results.json` `fbff7406…`

**Source observations:**

- `BaseSamples.cs` filters on payload TID and reads native-width IP/TID at offsets 0 and `width`. This is correct for the v2 16-byte layout. The marker join requires the worker's header PID/TID.
- In `project.py`, `bind_image` reads `m["path"]` live, which produced qualification 1 above. The `-1` decoded-PID allowance applies only inside the lifetime.
- `symbol-names.ps1` records fragments only when the count is 1. My `.pdata` chain scan confirms there is no second fragment.

**My deliverables** (SHA-256 at writing):

- `etl_audit.py` `96980561…`
- `runtime-audit.json` `74226d94…`
- `symbols_check.py` `971e2709…`
- `symbols-check.json` `5450d255…`
- `summarize_audit.py` `784dfee4…`
- `stack_delay.py` `0e035386…`
- `public_regions.py` `252e71d3…`
- `disasm_rva.py` `0a172318…`
- `agents_patch_check.py` `04fec15f…`
- `p051_metadata.py` `0eb68539…`

## Risks, disagreements, and unfinished work

- **Replay fragility** (qualification 1). Before any reuse, bind images by content hash to archived copies. Record the current-host drift in the receipt.
- **Candidate status** (qualification 2). The public row field `reason = ntdll_build_unqualified` is accurate. The `candidates[].status = image_header_mismatch` inside those rows reflects the indexed TraceLog ImageId of 0, not the raw image-load header. A corrective note in the receipt, such as `codeview_absent_from_merge; raw_image_load_header_matches; indexed_imageid_zero`, would record this without altering the immutable evidence.
- **p05-1 binding.** I recommend publishing the image-load-record binding as a labelled sensitivity, not as a replacement for the frozen primary. Whether to adopt it is the chair's decision.
- **Two of my own errors, corrected before these results.** My first disassembly regex dropped operand-less `ret` lines and treated symbol-name call operands as indirect. Both were fixed, and every result above comes from the corrected scripts.
- **Scope.** The exploratory stack-delay figures came after the scored data were opened. They are descriptive only and must not enter a confirmatory decision.

## Author–chair reconciliation (2026-12-10, before publication)

The chair raised four points on draft `7fb20308…`. All four are resolved; no dissent remains. The QUALIFIED ACCEPT and all original observations stand.

1. **p05-1 fields.** Separated the public row field (`reason = ntdll_build_unqualified`, accurate) from the candidate image binding (`candidates[].status = image_header_mismatch`, caused by the indexed ImageId of 0). Verified from public evidence: 189 of 189 p05-1 ntdll rows. The archived-build attribution is kept as a labelled conditional sensitivity.
2. **Stack lags.** Restated as an ON-only descriptive clock quantity with exact definitions of first and last. I checked the count: 1,461 samples, and Σ first = Σ last in every run. I withdrew the "at most about 5.4 of 16.9 ms" inference. The only bound left is an explicit mathematical conditional on assumptions (i) and (ii), which are unevidenced. I make no partition of +16.896 ms.
3. **Counter predictions.** Replaced the claim that CPI or the core/reference ratio rises under (B) with predictions conditional on mechanism. (B2) can lower the core/reference ratio and need not raise CPI; user-mode reference cycles per fixed work discriminate (A) from (B). For τ and π, gave the algebraic identification under a homogeneous additive two-period model, with its limits.
4. **Literals and links.** Rechecked them:
   - **Changed:** "byte-for-byte" became "parsed-JSON equal" for `counts.py`. The [973809, 973856) gap is not all padding. The symbol-server key is stamp plus SizeOfImage, with the checksum as an additional match. The sentence about which PDB age is used for matching now states only observed equalities. Header PID/TID 0xFFFFFFFF now explicitly covers all 4,393 samples. "Outside compute" for the 47 out-of-lifetime rows was rechecked under the public clock brackets, with zero possible.
   - **Added:** eight relative links to evidence and source files, each verified to resolve; three related-report paths, left unlinked because they are absent from this worktree's checkout; and the distinction between my direct per-row RVA check and an absolute-pointer comparison.
   - **Rechecked, unchanged:** the SHA labels against `sha256sum`.

## Handoff

The chair should commit `docs/research/WP-0061/claude/*` and this report with eld-owner-probe attribution, and reconcile in /006.

I have no commits, no pushes and no remote effects. Private outputs remain only in the private provider folder: run log, replay JSON and a short readiness note. No raw ETL, absolute address, host path or system-wide row is present in the public files.
