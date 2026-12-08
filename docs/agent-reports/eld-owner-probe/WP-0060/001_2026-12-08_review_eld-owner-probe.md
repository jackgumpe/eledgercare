# WP-0060 / 001: Independent runtime, source and qualification review of the fixed-work stack-collection control

- Report path: `docs/agent-reports/eld-owner-probe/WP-0060/001_2026-12-08_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0060 reserves eld-owner-probe `/001` (reservation parent `e190f12c4c27c826fda11514f2061b9224012180`).
- Category: review (non-author). I authored no harness, worker, decoder, scorer, profile, merge script or evidence reviewed here.
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`, as the session exposes it). High effort was requested; the effort actually applied is not visible to me.
- Execution environment: Claude Agent SDK CLI on Windows, with file tools plus Git Bash. Python 3.12 was invoked only with `-I` on saved files. No recorder, trace capture, worker, merge, benchmark, GPU or OCR was used.
- Published by: eld-coordinator, who publishes these exact bytes.
- Timestamp: 2026-12-08T18:30Z
- Repository / branch: eLedgerCare, `research/wp-0060-runtime`, worktree `w060-claude`
- Base revision: `f6c3101b27bdfa22b551e7b15242d71d08901509`
- Inspected revisions:
  - `41ce45e2938e88d0f0b06d0a291ec93c8a19820f`: fragment-only evidence, used for the first draft;
  - `d9427177662b4e1a4bf9fdddbd18f01ee4277ac6`: p05-1 offline component recovery, used for this revision.
- Deliverable revision: none. Nothing is staged or committed; the coordinator publishes.
- Revision note: this is the **second draft, before publication**. The first draft (sha256 `7cd5c545…52ba452b`) and its outputs `check.py` / `check-output.json` are preserved byte-for-byte (`initial-final-hashes.json`; re-verified equal). The **only** evidence change is p05-1.
- Status: ready-for-review
- Next owner: eld-coordinator

## Summary

**Question.** On one Windows machine, does adding the three kernel stack requests (CSwitch, ReadyThread, SampledProfile) to an otherwise identical WPR profile change either of two things for a fixed workload?
- **B:** compute-phase blocked time.
- **E:** whole-worker elapsed time.

The workload is 2 × 256 native CRC calls over 4 MiB, plus two 400 ms sleeps.

**Verdict.**

1. **Source and qualification: accepted.**
   - The ON/OFF profiles differ only in the stack lines.
   - Revision 1 failed at worker startup, before any marker or CRC call, because of a HANDLE pointer-width defect. Both failures are preserved.
   - Both revision-2 qualifications pass, and my replay agrees exactly.
2. **Denominators: 16 scheduled; 16 completed equal work; 16 scheduler-observed; 15 fully valid.**
   - p05-1's scheduler record is now recovered offline from the same instance's original component ETLs.
   - It remains **invalid**, for three reasons:
     - its WPR stop timed out after 40 s;
     - no live collector counters survived, so `recorder` and `both_collectors` fail;
     - `collector_losses` is **unknown**. The frozen predicate was vacuously true over an empty dictionary, and it is recorded as unknown rather than passed.
   - **The confirmatory test stays withheld.**
3. **Blocked time.**
   - No compute run showed blocking that is guaranteed to have occurred: B = 0 in 16 of 16 runs.
   - Every pair interval contains 0.
   - Frozen mean bounds are **[−0.467, +0.793] ms**, so **even the upper bound cannot reach +1 ms**. The engineering screen fails at both ends, under any assignment of the unknown time.
   - The exact tail at the lower endpoint is 70/70.
   - Typed bounds (§4) are [−0.121, +0.194] ms.
4. **Elapsed time (unchanged).**
   - ON minus OFF is positive in 7 of 8 pairs. Mean +20.837 ms (exact 1666921/80000), median +14.97 ms.
   - The tail is **2/70 = 0.0286**, which exceeds 0.025, so the threshold is not met even ignoring validity.
   - The deciding cross-order sum is pair 1 + pair 4 = −10.30 + 2.78 = −7.52 ms.
5. **Where the excess is (descriptive).**
   - The ON excess lies in on-CPU time: running +16.9 ms and ready +3.5 ms per workload (ON n = 8, OFF n = 8). It does not lie in blocking.
   - In the 7 ON runs with a CRC-leaf witness, 92–98% of compute running samples are inside `ntdll!crc32_sse42_simd_`.
   - In p03-2 and p06-2, the CRC-leaf samples alone exceed the total compute running time of every OFF run.
   - So most of the excess is slower CRC execution, not walker code on the worker thread.

There is no new release, transfer claim or storage attribution.

## Change inventory (mine; all untracked)

| Path | Status | sha256 |
|---|---|---|
| `docs/agent-reports/eld-owner-probe/WP-0060/001_2026-12-08_review_eld-owner-probe.md` | this revision replaces the unpublished first draft | first draft `7cd5c545…`, preserved privately |
| `docs/research/WP-0060/claude/check.py` | unchanged, first-draft recount | `f9033199…60cd8b2` |
| `docs/research/WP-0060/claude/check-output.json` | unchanged, inputs at `41ce45e2` | `e22d359f…ac75301` |
| `docs/research/WP-0060/claude/recheck.py` | **new**: p05-1 raw recheck and pair re-test, reusing `check.py` accounting (not `score.py`) | `b05a05dd…5255dacac` |
| `docs/research/WP-0060/claude/recheck-output.json` | **new**: output of `python -I recheck.py <private folder>` | `c95c3ab2…26518ad15` |

There are no external effects.

## 1. Source, profiles, startup failures, qualification (unchanged from first draft; inspected and measured)

- **Profiles.** `on.wprp` `059cc88b…` and `off.wprp` `325699b1…` differ only in the `<Stacks>` line. K is minimal (no HardFault, FileName or DiskIO), so storage attribution is impossible.
- **Revision-1 startup failures.** `q01-on` and `q02-off` exited with `AssertionError` at the priority check. They completed 0 workloads, and both recorders returned.
  - `priority-check.json`: untyped call returned 0 with error 6; typed call returned 32; .NET reported "Normal".
  - These are startup observations, not scored data.
- **Revision-2 qualification.** `qv2-on` and `qv2-off` pass every gate.
  - CRC reference `zlib.crc32(b"F"*2**22)` = **530043545**, computed. Per-block sum 2547161344.
  - Optimized leaf `crc32_sse42_simd_` ← `crc32_z`, with PDB `44294cbd…` age 1, identical to the WP-0057 antecedent.
- **Schedule.** `Random(seed).randrange(70)` = 59, which maps to on_second (3, 4, 6, 8). Four pairs in each order.

## 2. The p05-1 recovery (new; measured from the raw row)

**Method difference** (from `merge-retained.ps1`, sha256 `ddd3ecca…`, matching the receipt).
- Four original component ETLs of instance `eld060-0ef413b4…`: Markers, System Collector, Rundown and WPRC internal, with byte-hashed sizes 262 144 / 101 974 016 / 4 980 736 / 262 144.
- These were merged offline by `KernelTraceControl!CreateMergedTraceFile(flags 0)` into a 105 906 176-byte capture (`c28efcf6…`). The script refuses to run on any count other than four, and it refuses to overwrite.
- This is **not** WPR's own stop/merge. The same `decode.ps1` path then decodes it.
- The 3 MiB fragment (`e83ad910…`) is preserved and is still the row's `files.capture.etl`. The recovery is recorded separately.
- I inspected the script and the receipt. I did not re-merge.

**Raw recheck** (`recheck.py`, my own accounting):

| check | result |
|---|---|
| marker bracket | [v, w] = [−18, +9] ticks from the four worker/trace marker pairs; equals the row's map; 0 ∈ bracket; header clock QPC, 10 MHz |
| markers in running segments | 4/4 |
| lifetime | process and thread start before t0 + w; both stop after t1 + v |
| retention | all 12 CPUs retain events from **0.99 s** before process start. Qualification runs kept about 9–10 s. The ring evidently wrapped during the roughly 43 s the hung stop kept the session alive (last retained event about 43 s after worker exit), but the frozen per-CPU `no_wrap` gate still passes |
| raw header loss | 0 / 0. Caveat: circular-mode overwrite is not counted by these counters |
| interval | `PerfInfo/CollectionEnd` 10000/10000 (1 ms) |
| ON delivery | attached = base: CSwitch 315/315, ReadyThread 162/162, SampledProfile 272/272; 512 840 raw stack records |
| work | 256/256 calls, sums 2547161344, warm-ups = reference; elapsed 9 912 987 ticks, **unchanged** |
| accounting | exact closure in all four phases; compute running 186.7824 ms, ready 3.0050 ms, **blocked 0**, unknown 0.8577 ms (non-blockable slivers 0.7344, "other"-state spans 0.1233); 0 compute waits; sleeps 400.4243 / 400.0219 ms blocked |
| CRC-leaf witness | 0. It was not produced for the recovered capture. It is a qualification-only gate, so p05-1 is excluded from the ON leaf table |
| exact gate state | every trace-derived gate passes; `recorder` and `both_collectors` fail; `collector_losses` unknown; `scored_valid` = false. Matches `results.json` errors `[recorder, both_collectors, collector_losses]` |

**Limits.**
- No final live collector statistics (`start_stats` / `end_stats` empty), so the collector-loss chain for p05-1 is **unverifiable**.
- The collector contract and the background set at start are unknown: `coverage.json` pair 5 `common_contract` and `same_background_at_start` are null. Profile identity rests on the filename hash plus `effective.log`, and on the observed stack delivery.
- The recorder's return is verified from receipts only (`returned: true`, 18:16:57Z, `cancel.log`).
- Retention margin is thin (0.99 s).

## 3. Keyed endpoint results (measured; other rows byte-identical)

`recheck.py` confirms the following:
- every non-p05-1 row in `recovered-observations.json` equals the corresponding row in the `d9427177` evidence `observations.json.gz`;
- `recovered-row.json` equals the evidence p05-1 row;
- p05-1 is the only changed row in `run-manifest.json`.

| pair | order | E (ms) | B frozen (ms) | B typed (ms) |
|---|---|---|---|---|
| 1 | ON/OFF | −10.3006 | [−0.8985, 0.5644] | [−0.2739, 0.1328] |
| 2 | ON/OFF | +14.4530 | [−0.2945, 1.2940] | [−0.0567, 0.5812] |
| 3 | OFF/ON | +57.2101 | [−0.4558, 0.8590] | [−0.1320, 0.1678] |
| 4 | OFF/ON | +2.7789 | [−0.2439, 0.4345] | [−0.0845, 0.0727] |
| **5** | ON/OFF | +3.2548 | **[−0.2606, 0.8577]** (was [−0.2606, 190.6451]) | **[−0.0269, 0.1233]** |
| 6 | OFF/ON | +58.1982 | [−0.4429, 0.6686] | [−0.0900, 0.1018] |
| 7 | ON/OFF | +25.6104 | [−0.6814, 0.8497] | [−0.1659, 0.1855] |
| 8 | OFF/ON | +15.4873 | [−0.4572, 0.8195] | [−0.1381, 0.1871] |

**Tests** (70 balanced schedules, ties included, d† endpoints):

| endpoint | mean | tail | 1 ms reachable? |
|---|---|---|---|
| E | +20.8365 ms | 2/70 | — |
| B, frozen | [−9337/20000, 31737/40000] = [−0.4669, +0.7934] ms | 70/70 | **no** |
| B, typed | [−0.1210, +0.1940] ms | 70/70 | **no** |

- These match the `d9427177` `results.json` exactly: blocked mean [−0.46685, 0.793425], pair 5 [−0.2606, 0.8577], tails 70 and 2; `confirmatory: "incomplete; descriptive arithmetic only"`; `valid_runs` 15.
- Per-run frozen upper bounds of B range 0.24–1.29 ms, and only one pair's upper endpoint exceeds 1 ms (pair 2: 1.294). The mean upper bound cannot.

**Method differences, stated explicitly.**
- The frozen bounds count every unknown tick as possibly blocked.
- My typed bounds exclude bracket slivers whose every admissible state is running or ready. They are a sensitivity analysis, not the frozen rule.
- Neither changes a conclusion, because the lower bound of B is 0 everywhere.

## 4. Order, carryover, background, recorder cost (unchanged except pair 5)

**Order and period.**
- E contrasts: ON-first +8.25 ms, OFF-first +33.42 ms. In a two-period crossover this gap mixes period, carryover and interaction.
- Carryover by preceding run (mean E): OFF after ON 968.93 (n = 5) vs after OFF 965.74 (n = 3); ON after OFF 991.90 (n = 5) vs after ON 989.09 (n = 2). No carryover of comparable size is visible, but the samples are tiny.

**Compute by arm (ms per workload).**

| arm | running (n) | ready (n) | compute elapsed |
|---|---|---|---|
| ON | 182.59 (8) | 4.46 (8) | 187.84 |
| OFF | 165.69 (8) | 0.92 (8) | 167.07 |

**ON CRC-leaf samples** in guaranteed compute windows, 7 runs (p05-1 has no witness):

| run | leaf samples | compute running (ms) |
|---|---|---|
| p01-1 | 163 | 167.7 |
| p02-1 | 154 | 165.8 |
| p03-2 | 213 | 217.6 |
| p04-2 | 151 | 157.2 |
| p06-2 | 198 | 212.5 |
| p07-1 | 168 | 181.9 |
| p08-2 | 164 | 171.2 |

At most about 9 ms per ON workload is non-leaf code.

**Other ETW consumers** (hashed names).
- 38 sessions at the start of p01-1, with one change during it.
- 39 for p01-2 – p03-2; 38 for p04-1; 40 from p04-2 on. p05-1 is unknown.
- So pairs 1 and 4 started with mismatched backgrounds for their two members, and pair 5's is unknown.

**Stop durations and file sizes.**
- ON stops took 13.0–13.3 s and OFF 11.0–11.8 s, except a cluster: p04-2 28.78 s, p05-1 >40 s timeout, p05-2 19.94 s. The cluster began right after the +2 foreign-session change.
- ETL sizes: ON 88.9–99.4 MB, OFF 20.4–22.8 MB. The p05-1 components total 107.5 MB.
- Pause between runs was 5.08–5.09 s wherever computable.

## 5. Interpretation and rivals

**Measured.**
- Recording these stacks produced no guaranteed compute blocking on this hot fixture.
- The pair-mean blocked effect is bounded to [−0.47, +0.79] ms (frozen). The +1 ms screen is unreachable.

**Descriptive, not confirmed.**
- E is higher under ON in 7 of 8 pairs (+20.8 ms mean). It fails the frozen rule (2/70) and is incomplete (15 of 16 valid).

**Rivals, none excluded:**
- (a) machine-level effects of recording: frequency or power, or shared-cache and memory-bandwidth contention from system-wide stack walks and buffer writes;
- (b) unrelated host drift or background, given the 20% within-arm spread, order asymmetry and mid-schedule session changes;
- (c) a period or carryover interaction.

**Untestable here.** The WP-0059 storage-wait mechanism: there are no cold pages and no storage events, as stated pre-freeze.

## 6. Next discriminating observation (no release requested)

**Offline, on the retained private ETLs, including the p05-1 merge:** classify every worker SampledProfile **instruction pointer** inside guaranteed compute windows, in both arms. The IP is part of the base event and needs no stack. Use the PDB-bound `crc32_sse42_simd_` range, and split the remainder into kernel and user.

| outcome | indicates |
|---|---|
| CRC-range samples per workload higher under ON, non-CRC samples similar | slower CRC execution: (a) or (b) |
| excess concentrated in non-CRC kernel samples | walker or APC work on the worker thread |

Zero recordings are needed. Separating (a) from (b) afterwards needs processor-frequency telemetry collected identically in both arms. That requires a new freeze and release, which I do not request.

**Harness fix for any successor.** Persist `capture.json`, including `start_stats` and the background set, **before** `wpr -stop`, so that a stop timeout cannot erase the collector chain.

## Verification

| Check | Revision / inputs | Result |
|---|---|---|
| `python -I check.py <private>` (first draft) | evidence at `41ce45e2` | scorer match 15/15; E 2/70; B 70/70; preserved unchanged |
| `python -I recheck.py <private>` | evidence at `d9427177` + private recovered files | p05-1 gates and accounting as in §2; tests as in §3; preserved first outputs equal their recorded hashes |
| Inspection | `merge-retained.ps1`, `p05-1-component-recovery.json` (= `recovered-receipt.json`, `4461b878…`), `run-manifest.json`, `coverage.json`, `results.json` | §2–§4 |

**Not done:**
- no live session or recorder query;
- no re-merge or ETL access;
- no symbol resolution for p05-1;
- no IP classification;
- no identification of foreign sessions.

**Input-revision note.** My private provider folder currently holds a **mix**:

| file | revision |
|---|---|
| `results.json`, `coverage.json` | post-recovery (`7f26a187…` and `16ef6684…`, equal to the `d9427177` evidence) |
| `observations.json` (`00928a1a…`) | pre-recovery: p05-1 fragment-only; all other rows equal |
| `run-manifest.json` (`bf68121e…`) | pre-recovery (`41ce45e2` manifest) |

Neither draft computed from that mix. The first draft used only repository evidence at `41ce45e2` (all pre-recovery; hashes in `check-output.json`). This draft uses the `d9427177` repository evidence plus the private `recovered-*` files.

## Handoff

- **Next owner:** eld-coordinator.
- **Publish exact bytes of:**
  - this report;
  - `docs/research/WP-0060/claude/{check.py, check-output.json, recheck.py, recheck-output.json}`.
- **Inspected revision:** `d9427177662b4e1a4bf9fdddbd18f01ee4277ac6`.
- **Remote publication:** pending (author did not commit or push).

## Closing note: custody and pre-observation records

**Private notes,** preserved unchanged:

| file | sha256 |
|---|---|
| `initial.md` | `ae1c7b4f4fe5aca203f5159e6f559cd80407bed12a732211023caf5520995fbd` |
| `source-review.md` | `a3af8bc1702f98b924b64426bb7e85b2f6139102ab001086e762711ba0142ff1` (equals the `review_sha256` bound in `scoring-freeze.json`) |
| `qualification.md` | `219b8e8de88710cb89b0126a52b524d9831e19d5148babab83fa9a7068bfaaad` |

The pre-freeze prediction ("only E rises; cost lands in running and ready, not blocked") and the rank-condition warning are borne out descriptively.

**Evidence at `d9427177`:**

| file | sha256 |
|---|---|
| `results.json` | `7f26a187…288f8c2d` |
| `observations.json.gz` | `886628a1…6923a2d1` |
| `endpoints.json.gz` | `d212d2e0…46c7a7d` |
| `run-manifest.json` | `26924052…4a74329b` |
| `coverage.json` | `16ef6684…94e92068` |
| `p05-1-component-recovery.json` | `4461b878…65af9390` |
| `p05-1-partial.json` | `eb6dba64…46cf3`, unchanged |

Full values are in `recheck-output.json`.

**Roles.** I am the non-author of all reviewed artifacts. Session receipts: `final.start.json` (head `41ce45e2`) and `recover.start.json` (head `d9427177`), both requesting `claude-opus-5-5`.
