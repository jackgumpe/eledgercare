# WP-0061 / 002: Independent Base-IP Count Reconstruction, Inference Challenge, and Policy Audit

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0061/002_2026-12-09_review_eld-math-reviewer.md`
- Sequence reservation: [INDEX.md](../../../../INDEX.md) WP-0061 (`8259bc93546b327966e65b1ffbffa0f7468505c0`, reserved at `492420f91ce46b0934a6e0164cdc1f7a008be8bb`, sealed constructor at `635c7f250a406ae7aad70878d62a848aa24b433d`)
- Category: review
- Author / agent ID: `eld-math-reviewer`
- Actual model / effort: Gemini 4 Neon (XHigh) (`gemini-4-neon-xhigh` requested; backend checkpoint and effort telemetry not exposed)
- Execution environment: Local Antigravity CLI, conversation `3e4a102a-9614-4f2f-97ca-b6990e22c714`, Windows, Python `3.12.10` (`python -I -B`)
- Published by: local authoring only; commit and publication pending via `eld-coordinator`
- Timestamp: `2026-12-09T03:34:51Z`
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0061-counts`
- Base revision: `635c7f250a406ae7aad70878d62a848aa24b433d` (reservation base `492420f91ce46b0934a6e0164cdc1f7a008be8bb`)
- Deliverable revision: `635c7f250a406ae7aad70878d62a848aa24b433d` (both sealed source files verified byte-exact; local untracked [count-return.json](../../../research/WP-0061/gemini/count-return.json) and this report await coordinator publication)
- Previous report: [WP-0060 / 002](../WP-0060/002_2026-12-08_review_eld-math-reviewer.md)
- Related or reviewed reports / evidence: [WP-0061 inputs](../../../coordination/WP-0061/inputs.json) (`handoff.pdf` SHA-256 `95b5b62eb4df3aaefb9e8908bb9036de8f510ce0f2b7a281f31d933c1eadea6f`), WP-0060 pinned public archive [observations.json.gz](../../../research/WP-0060/evidence/observations.json.gz) (`886628a187f6a49e891713136268e914f0615d87f719f1b16324e1806923a2d1`) and [endpoints.json.gz](../../../research/WP-0060/evidence/endpoints.json.gz) (`d212d2e08640abe5ac3d434521e111266949123cf1fe7c19ad0e2ba5d46c7a7d`), chair-supplied filtered `observations.json` (`39a81d9fc27f277ec2faea3a1b7a1c6b776997947c00d6e18d1bf44fd3073368`, private custody). Chair count code/results and Opus results were not opened.
- Status: ready-for-review
- Next owner: `eld-coordinator`

## Summary

**Scope: recorded `SampledProfile` base-event counts only, not continuous duration.** The unmodified sealed constructor [constructor.py](../../../research/WP-0061/gemini/constructor.py) (`635c7f250a406ae7aad70878d62a848aa24b433d`, SHA-256 `d3f2aa0f6d92522291a41d248ca227f43ab70182b43cf9d14a68b25a5a04392d`) ran cleanly via its official CLI entry on chair-supplied filtered `observations.json` (`18` runs, `4,393` base events; all event keys digest-bound in [count-return.json](../../../research/WP-0061/gemini/count-return.json), SHA-256 `c97874a005cd1fe496b4ba227dc5ce6b86ae1720ab8e3867f0d1881f823eaa38`). Exact accounting closure (`L_C + L_H + L_K + certain_unresolved == certain` and `certain + edge + outside == raw_total`) holds across all `54/54` run-windows (`18` runs × `phase1`/`phase2`/`union`).

1. **Qualification (`2/2` separate, zero unresolved):** `qv2-on` (`237` base, `167` compute certain: `C=161, H=2, K=4`) and `qv2-off` (`231` base, `164` compute certain: `C=157, H=2, K=5`) stay strictly apart from scored pairs. `qv2-on`'s `161` matches WP-0060's stack-leaf CRC witness count exactly.
2. **All 8 scored pairs (including recovered, unqualified `p05-1`):** Because `p05-1` lacks captured CodeView on all `9` images, has `stamp = 0` on all `4` user images, and lacks live collector counters (`complete_prior = complete_counters = False`), all `194/194` compute samples in `p05-1` remain qualified-unresolved (`C in [0, 194]`, `H in [0, 194]`, `K in [0, 11]`). Consequently, across all `8` pairs (`union`), the qualified `C` contrast sign is **unresolved**: sum **`[-93, +102]`**, exact mean **`[-93/8, +51/4]`** (`[-11.625, +12.75]` samples/workload). Qualified `H` is **`[+2, +197]`** (mean `[+0.25, +24.625]`) and `K` is **`[+15, +26]`** (mean `[+1.875, +3.25]`), both wholly positive on recorded events.
3. **Seven full-contract pairs (dropping incomplete Pair 5):** Across Pairs `{1, 2, 3, 4, 6, 7, 8}` (`1,268` ON vs `1,157` OFF compute-certain samples; only `1` unresolved compute event, `libffi-8` in `p02-1`), all three classes are wholly positive in `union`:
   - **`C` (CRC leaf `ntdll!crc32_sse42_simd_`):** sum **`[+87, +88]`**, exact mean **`[+87/7, +88/7]`** (`[+12.428571, +12.571429]`). Symmetric base-IP extraction confirms `1,212` `C` samples on the `7` complete ON runs vs `1,211` stack-leaf witnesses in WP-0060 (`+1` recovered on `p02-1` ordinal `177687`, the sole ON base event without an attached stack, at `ntdll` RVA `973947`), vs `1,125` on the `7` complete OFF runs.
   - **`H` (other user code):** sum **`[+5, +6]`**, exact mean **`[+5/7, +6/7]`** (`[+0.714286, +0.857143]`).
   - **`K` (verified kernel modules):** sum **`[+18, +18]`**, exact mean **`[+18/7, +18/7]`** (`+2.571429`). **`16/18` (`88.9%`) of the entire 7-pair `K` excess occurs in one run (`p06-2`: `17` vs `p06-1`: `1`)**, spread across `ntoskrnl` (`7`), `nvlddmkm.sys` (`6`), `usbxhci.sys` (`3`), and `ucx01000.sys` (`1`).
4. **Sharp order asymmetry & zero boundary/wrapper sensitivity:** In the `7` complete pairs, **`98%` of `C` excess (`+86` of `+87..+88`) and `100%` of `K` excess (`+18` of `+18`) occur in `OFF-first` pairs (`{3, 4, 6, 8}`)** (`C = +86`, mean `+21.5`; `K = +18`, mean `+4.5`), whereas `ON-first` (`{1, 2, 7}`) shows `C in [+1, +2]` (mean `[+1/3, +2/3]`, and **negative** `[-10, -9]` in `compute1`) and `K = 0`. Across all `54` run-windows, **`edge == 0`** (minimum boundary margin `45` ticks = `4.5 us` on `qv2-off`), so **`common_offset == robust` identically everywhere**. Across all `4,393` base events, **`0` events** hit `crc32_z` or `RtlComputeCrc32`, so **`helper_sensitivity == primary` identically everywhere**.
5. **Elapsed-time attribution rejected; no Fable call justified:** The sampled `C` excess does **not** identify the cause of WP-0060's `+16.896 ms` running / `+3.546 ms` ready / `+20.837 ms` elapsed contrast (Model III non-identifiability, Eq. (5) assumption failures, empirical `R/N_cert` divergence in Pairs 4, 5, and 7, unprofiled `ready` time, `98%` order concentration, and a ~`20 ms` within-run `compute1` multi-core vs `compute2` single-core swing on identical fixed work). The smallest discriminating observation is a pinned-core (non-CPU-0) hardware cycle/instruction/frequency diagnostic with pre-stop collector counter persistence. **A Fable memo would not change this decision** (zero archive edge slack; no open mathematical proof obligation).
6. **Policy & post-return extractor audit:** Adopted [AGENTS.md](../../../../AGENTS.md) (`492420f9`) matches the supplied Fable pilot amendment byte-for-byte (`9fd97ade...`) within eLedgerCare scope. Post-lock inspection of the five copied extractor/projection source files (`source-audit/`, excluding `counts.py`) verified symmetric base-IP extraction and surfaced four minor source-audit notes (none invalidating the locked numerical return).

## Objective and acceptance criteria

1. Verify byte-exact integrity of sealed constructor `635c7f250a406ae7aad70878d62a848aa24b433d` before opening or scoring chair-supplied `observations.json`.
2. Execute the unmodified constructor through its official normal CLI entry, lock the raw and compact keyed returns before any source inspection, and verify all raw event keys, classes, run/phase totals, denominator closures, 8-pair and 7-pair (`drop p5`) bounds, `ON-first` vs `OFF-first` splits, common-offset tightening, and named-wrapper (`helper`) sensitivity.
3. Explicitly attribute chair-supplied inputs vs independently verified pins, separate observed (unqualified) counts from qualified bounds (notably `p05-1` and `p02-1` missing CodeView), challenge elapsed-time attribution, identify the smallest discriminating observation and Fable call disposition, audit the adopted Fable policy text, and record post-return extractor source-audit findings without touching raw ETLs, other authors' results, or Git history.

## Change inventory

| Action | Exact path or external resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Unchanged (sealed at `635c7f250a406ae7aad70878d62a848aa24b433d`) | [constructor.py](../../../research/WP-0061/gemini/constructor.py) | Pre-exposure independent Eq. (1)–(4) & common-offset constructor; SHA-256 `d3f2aa0f6d92522291a41d248ca227f43ab70182b43cf9d14a68b25a5a04392d` verified byte-exact | `recompute_offset`, `classify_event`, `score_windows`, `analyze`, `main` |
| Unchanged (sealed at `635c7f250a406ae7aad70878d62a848aa24b433d`) | [test_constructor.py](../../../research/WP-0061/gemini/test_constructor.py) | Pre-exposure oracle and edge-case verification suite; SHA-256 `fd5532fb62080de2b92e15530d54f90a82144c9cb7b4218b17db9120bb4f218a` verified byte-exact | `test_handoff_and_oracle`, `test_edge_cases`, `test_full_18_run_cli` |
| Added (local untracked) | [count-return.json](../../../research/WP-0061/gemini/count-return.json) | Compact digest-bound keyed numerical return (`145,082` bytes; SHA-256 `c97874a005cd1fe496b4ba227dc5ce6b86ae1720ab8e3867f0d1881f823eaa38`), locked prior to `/source-audit` | `qualification`, `scored_runs`, `pairs`, `all_pairs`, `full_pairs_drop_p5`, `discrepancies_and_observed_vs_qualified` |
| Added (local untracked) | [002_2026-12-09_review_eld-math-reviewer.md](002_2026-12-09_review_eld-math-reviewer.md) | This canonical independent review report (local authoring only; coordinator publishes) | `WP-0061 / 002` |
| Private scratch (outside repo) | Private `gemini/observations-return-raw.json` (`4e7ff2e796b6d5877fec7e0198696e820786a49ba0059d5300d406c78d595811`), `gemini/numerical-return-lock.json` (`096a584062fb17900a8e1a41940ba5fdd65554486b6c5a80443845f169322c98`) | Full unmodified CLI return and pre-`source-audit` cryptographic lock receipt | — |

## Decisions and rationale

### 1. Custody boundary: chair-supplied inputs vs independent verification

All numerical outputs rely on the following explicit provenance split:
- **Chair-supplied filtered inputs** (private `observations.json`, SHA-256 `39a81d9fc27f277ec2faea3a1b7a1c6b776997947c00d6e18d1bf44fd3073368`, `3,724,829` bytes; derived privately from local retained ETLs and symbols):
  1. Per-run filtered `SampledProfile` base-event rows (`4,393` total across `18` runs; keys `(trace_sha256, ordinal)` plus `q, cpu, version=2, width=8, bytes=16, mode, rva, module, identity, reason, in_lifetime, source_tid_matches, payload_equal, high_bit, stack_comparison, etlx_pc_match, candidates, prior_crc_leaf_match`). All `4,393` keys and projections are digest-bound under SHA-256 `all_4393_event_keys_sha256` in [count-return.json](../../../research/WP-0061/gemini/count-return.json).
  2. Per-run relative image bindings (`images` dictionary with `image_size, stamp, checksum, guid, age, start, end, binding` and local disk PE/RSDS verification metadata).
  3. `ntdll` symbol extents (`leaf: [[973856, 974316]]` for `crc32_sse42_simd_`; `helper: [[972944, 973809], [1067040, 1067045]]` for `crc32_z` and `RtlComputeCrc32`; `pdb_guid: 44294cbd-55e8-cd67-b3d5-6b689f03152d`, `pdb_age: 1`, `pdb_sha256: 26d65ee88992ad9c3b258142f7dd3aac3b56f9e271587d9043d01dab3552163c`, `ntdll` SHA-256 `a0f81bf5c610c0ff0a550adc020a58446f214790c748057bb575042e972e6a34`).
  4. Run provenance metadata (`trace_sha256`, `worker_sha256`, `pin_role`, `headers`, `life`, `checks`, `comparison`, `complete_prior`, `complete_counters`).
- **Independently verified by `eld-math-reviewer` without trusting chair counts:**
  1. Cross-checked all `18/18` runs against WP-0060 pinned public [observations.json.gz](../../../research/WP-0060/evidence/observations.json.gz) (`886628a1...`): exact match on every run's `arm`, `pair`, `period`, `qualification`, `freq` (`10,000,000 Hz`), `worker_marks`, `trace_marks`, `compute1`/`compute2` phase endpoints, whole-worker `SampledProfile` base counts (`2,060` scored ON, `1,865` scored OFF, `237` `qv2-on`, `231` `qv2-off`; `4,393` total), expected marker offsets, and `complete_prior == complete_counters == valid`.
  2. Recomputed all `18` marker brackets, all `4,393` event keys (`0` duplicate `(trace_sha256, ordinal)` keys, `0` duplicate timestamps, `0` identity conflicts), all `54` run-window Equations (1)–(3) bounds, certain denominators, unresolved fractions, common-offset tightening, named-wrapper sensitivity, and Eq. (4) paired contrasts using unmodified sealed [constructor.py](../../../research/WP-0061/gemini/constructor.py).
  3. **Unverified direct-binary boundary:** Raw `.etl` binaries, local `ntdll.dll`/`ntdll.pdb` files on disk, and live execution of `BaseSamples.cs`/`extract.ps1`/`symbol-names.ps1` remain in chair / `eld-owner-probe` custody and were not executed here.

### 2. Per-run qualified counts, denominators, and closure (all 18 runs)

Every run has `edge == 0` in `phase1`, `phase2`, and `union` (minimum distance from any event to any compute boundary across all `18` runs is `45` ticks = `4.5 us`, on `qv2-off` `compute1` start), `closure_ok == True` across all `54/54` windows, `common_offset == robust` identically everywhere, and `0` helper hits (`helper_sensitivity == primary` everywhere).

#### Qualification runs (kept strictly separate from scored contrasts)

| Run | Arm | Offset `[v,w]` | Raw | Compute1 (`C / H / K`, unres) | Compute2 (`C / H / K`, unres) | Union Certain | Outside | Union Qualified `[L, U]` (`C`, `H`, `K`) | Certain Shares (`C / H / K / unres`) |
| --- | --- | --- | ---: | --- | --- | ---: | ---: | --- | --- |
| `qv2-on` | ON | `[-17, 9]` | 237 | `92` (`88 / 1 / 3`, 0) | `75` (`73 / 1 / 1`, 0) | 167 | 70 | `[161,161]`, `[2,2]`, `[4,4]` | `161/167`, `2/167`, `4/167`, `0/1` |
| `qv2-off` | OFF | `[-20, 11]` | 231 | `90` (`83 / 2 / 5`, 0) | `74` (`74 / 0 / 0`, 0) | 164 | 67 | `[157,157]`, `[2,2]`, `[5,5]` | `157/164`, `1/82`, `5/164`, `0/1` |

#### Scored runs (16 fixed-work runs; `15` full contract, `p05-1` recovered incomplete)

| Run | Pair.Per | Arm | Full | Offset `[v,w]` | Raw | P1 / P2 Certain | Union Certain | Out | Union `C` | Union `H` | Union `K` | Unres | Certain `C` Share |
| --- | --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- | --- | ---: | --- |
| `p01-1` | 1.1 | ON | Yes | `[-17, 9]` | 243 | 91 / 77 | 168 | 75 | `[163, 163]` | `[2, 2]` | `[3, 3]` | 0 | `163/168` |
| `p01-2` | 1.2 | OFF | Yes | `[-18, 10]` | 248 | 101 / 80 | 181 | 67 | `[178, 178]` | `[1, 1]` | `[2, 2]` | 0 | `178/181` |
| `p02-1` | 2.1 | ON | Yes | `[-17, 10]` | 240 | 89 / 73 | 162 | 78 | `[155, 156]` | `[2, 3]` | `[4, 4]` | 1 | `155/162` *(u=`1/162`)* |
| `p02-2` | 2.2 | OFF | Yes | `[-17, 9]` | 218 | 81 / 73 | 154 | 64 | `[150, 150]` | `[2, 2]` | `[2, 2]` | 0 | `75/77` |
| `p03-1` | 3.1 | OFF | Yes | `[-22, 11]` | 231 | 92 / 74 | 166 | 65 | `[160, 160]` | `[3, 3]` | `[3, 3]` | 0 | `80/83` |
| `p03-2` | 3.2 | ON | Yes | `[-26, 10]` | 289 | 116 / 101 | 217 | 72 | `[213, 213]` | `[1, 1]` | `[3, 3]` | 0 | `213/217` |
| `p04-1` | 4.1 | OFF | Yes | `[-17, 9]` | 229 | 87 / 73 | 160 | 69 | `[157, 157]` | `[0, 0]` | `[3, 3]` | 0 | `157/160` |
| `p04-2` | 4.2 | ON | Yes | `[-18, 9]` | 230 | 84 / 74 | 158 | 72 | `[151, 151]` | `[2, 2]` | `[5, 5]` | 0 | `151/158` |
| `p05-1` | 5.1 | ON | **No** | `[-18, 9]` | 272 | 115 / 79 | 194 | 78 | `[0, 194]` | `[0, 194]` | `[0, 11]` | **194** | `0/1` *(u=`1/1`)* |
| `p05-2` | 5.2 | OFF | Yes | `[-17, 10]` | 250 | 103 / 83 | 186 | 64 | `[180, 180]` | `[3, 3]` | `[3, 3]` | 0 | `30/31` |
| `p06-1` | 6.1 | OFF | Yes | `[-24, 11]` | 234 | 93 / 79 | 172 | 62 | `[169, 169]` | `[2, 2]` | `[1, 1]` | 0 | `169/172` |
| `p06-2` | 6.2 | ON | Yes | `[-17, 9]` | 293 | 130 / 88 | 218 | 75 | `[198, 198]` | `[3, 3]` | `[17, 17]` | 0 | `99/109` |
| `p07-1` | 7.1 | ON | Yes | `[-18, 9]` | 250 | 90 / 84 | 174 | 76 | `[168, 168]` | `[3, 3]` | `[3, 3]` | 0 | `28/29` |
| `p07-2` | 7.2 | OFF | Yes | `[-21, 11]` | 232 | 91 / 74 | 165 | 67 | `[157, 157]` | `[2, 2]` | `[6, 6]` | 0 | `157/165` |
| `p08-1` | 8.1 | OFF | Yes | `[-18, 9]` | 223 | 86 / 73 | 159 | 64 | `[154, 154]` | `[1, 1]` | `[4, 4]` | 0 | `154/159` |
| `p08-2` | 8.2 | ON | Yes | `[-23, 11]` | 243 | 96 / 75 | 171 | 72 | `[164, 164]` | `[3, 3]` | `[4, 4]` | 0 | `164/171` |

#### Pooled arm totals and certain denominators (`union`; `edge == 0` throughout)

| Cohort / Arm | Raw | Certain | Out | Unresolved | `C` `[L, U]` | `H` `[L, U]` | `K` `[L, U]` | Certain Fractions (`C`, `H`, `K`, `unresolved`) |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| All 8 ON | 2,060 | 1,462 | 598 | 195 | `[1212, 1407]` | `[16, 211]` | `[39, 50]` | `606/731`, `8/731`, `39/1462`, `195/1462` |
| All 8 OFF | 1,865 | 1,343 | 522 | 0 | `[1305, 1305]` | `[14, 14]` | `[24, 24]` | `1305/1343`, `14/1343`, `24/1343`, `0/1` |
| Full 7 ON (drop p5) | 1,788 | 1,268 | 520 | 1 | `[1212, 1213]` | `[16, 17]` | `[39, 39]` | `303/317`, `4/317`, `39/1268`, `1/1268` |
| Full 7 OFF (drop p5) | 1,615 | 1,157 | 458 | 0 | `[1125, 1125]` | `[11, 11]` | `[21, 21]` | `1125/1157`, `11/1157`, `21/1157`, `0/1` |

### 3. Paired contrasts (Eq. 4), 8-pair vs 7-pair, order splits, and phase splits

All `robust`, `common_offset`, and `helper_sensitivity` contrasts are identically equal.

| Pair | Order | ON / OFF | Full | `phase1` (`C`, `H`, `K`) | `phase2` (`C`, `H`, `K`) | `union` (`C`, `H`, `K`) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | ON-first | `p01-1`/`p01-2` | Yes | `[-14,-14]`, `[1,1]`, `[3,3]` | `[-1,-1]`, `[0,0]`, `[-2,-2]` | **`[-15,-15]`**, `[1,1]`, `[1,1]` |
| 2 | ON-first | `p02-1`/`p02-2` | Yes | `[4,5]`, `[1,2]`, `[2,2]` | `[1,1]`, `[-1,-1]`, `[0,0]` | **`[5,6]`**, `[0,1]`, `[2,2]` |
| 3 | OFF-first | `p03-2`/`p03-1` | Yes | `[27,27]`, `[-3,-3]`, `[0,0]` | `[26,26]`, `[1,1]`, `[0,0]` | **`[53,53]`**, `[-2,-2]`, `[0,0]` |
| 4 | OFF-first | `p04-2`/`p04-1` | Yes | `[-7,-7]`, `[1,1]`, `[3,3]` | `[1,1]`, `[1,1]`, `[-1,-1]` | **`[-6,-6]`**, `[2,2]`, `[2,2]` |
| 5 | ON-first | `p05-1`/`p05-2` | **No** | `[-99,16]`, `[-2,113]`, `[-2,9]` | `[-81,-2]`, `[-1,78]`, `[-1,-1]` | **`[-180,14]`**, `[-3,191]`, `[-3,8]` |
| 6 | OFF-first | `p06-2`/`p06-1` | Yes | `[30,30]`, `[-1,-1]`, `[8,8]` | `[-1,-1]`, `[2,2]`, `[8,8]` | **`[29,29]`**, `[1,1]`, **`[16,16]`** |
| 7 | ON-first | `p07-1`/`p07-2` | Yes | `[0,0]`, `[1,1]`, `[-2,-2]` | `[11,11]`, `[0,0]`, `[-1,-1]` | **`[11,11]`**, `[1,1]`, `[-3,-3]` |
| 8 | OFF-first | `p08-2`/`p08-1` | Yes | `[9,9]`, `[1,1]`, `[0,0]` | `[1,1]`, `[1,1]`, `[0,0]` | **`[10,10]`**, `[2,2]`, `[0,0]` |

#### Exact aggregate paired means (sum and exact rational mean per fixed workload, `union`)

| Summary group (`n` pairs, IDs) | `C` sum / exact mean | `H` sum / exact mean | `K` sum / exact mean |
| --- | --- | --- | --- |
| **All 8 overall** (`1..8`) | `[-93, 102]` / `[-93/8, 51/4]` (`[-11.625, +12.75]`) | `[2, 197]` / `[1/4, 197/8]` (`[+0.25, +24.625]`) | `[15, 26]` / `[15/8, 13/4]` (`[+1.875, +3.25]`) |
| All 8 `ON-first` (`1,2,5,7`) | `[-179, 16]` / `[-179/4, 4/1]` (`[-44.75, +4.0]`) | `[-1, 194]` / `[-1/4, 97/2]` (`[-0.25, +48.5]`) | `[-3, 8]` / `[-3/4, 2/1]` (`[-0.75, +2.0]`) |
| All 8 `OFF-first` (`3,4,6,8`) | `[86, 86]` / `[43/2, 43/2]` (`+21.5`) | `[3, 3]` / `[3/4, 3/4]` (`+0.75`) | `[18, 18]` / `[9/2, 9/2]` (`+4.5`) |
| **Full 7 drop p5** (`1..4,6..8`) | **`[87, 88]` / `[87/7, 88/7]`** (`[+12.428571, +12.571429]`) | **`[5, 6]` / `[5/7, 6/7]`** (`[+0.714286, +0.857143]`) | **`[18, 18]` / `[18/7, 18/7]`** (`+2.571429`) |
| Full 7 `ON-first` (`1,2,7`) | `[1, 2]` / `[1/3, 2/3]` (`[+0.333333, +0.666667]`) | `[2, 3]` / `[2/3, 1/1]` (`[+0.666667, +1.0]`) | `[0, 0]` / `[0/1, 0/1]` (`0.0`) |
| Full 7 `OFF-first` (`3,4,6,8`) | `[86, 86]` / `[43/2, 43/2]` (`+21.5`) | `[3, 3]` / `[3/4, 3/4]` (`+0.75`) | `[18, 18]` / `[9/2, 9/2]` (`+4.5`) |

Per-phase 7-pair totals (`phase1` / `phase2`): `C` = `[49, 50]` (`[7, 50/7]`) / `[38, 38]` (`38/7`), `H` = `[1, 2]` / `[4, 4]`, `K` = `[14, 14]` / `[4, 4]`. Note that in `ON-first` 7-pair `phase1`, `C` is strictly negative (`[-10, -9]`, mean `[-10/3, -3]`), reversing to `+11` in `phase2`.

### 4. Discrepancies, unresolved fields, and observed vs qualified evidence

1. **Recovered `p05-1` (qualified unresolved vs observed unqualified):**
   - **Qualified status:** `complete_prior = complete_counters = False` (WPR export timed out; live collector counters absent). In the offline merge of the four original component ETLs, **all 9 captured image records have zero CodeView (`guid = 00000000-0000-0000-0000-000000000000, age = 0`)**, and **all 4 user images (`ntdll`, `python312`, `ucrtbase`, `_ctypes.pyd`) also record `stamp = 0`** against non-zero local PE timestamps (`image_header_mismatch`; `ntdll` marked `ntdll_build_unqualified`, `size`/`checksum` match local disk). All `5` kernel images (`ntoskrnl`, `fltmgr.sys`, `nvlddmkm.sys`, `wdf01000.sys`, `dxgmms2.sys`) match `size`/`stamp`/`checksum` locally but lack captured CodeView (`no_matching_captured_codeview`, `identity = "missing"`). Thus all `194/194` compute samples stay unresolved (`183` `user_only` $\to \{C,H\}$; `11` kernel `missing` $\to \{C,H,K\}$), giving qualified bounds `C in [0, 194]`, `H in [0, 194]`, `K in [0, 11]`.
   - **Observed (unqualified, strictly non-promoting):** Descriptively, `p05-1`'s `272/272` base PCs agree with attached stack leaves (`comparison: {"agrees": 272}`), and its `194` compute samples have observed RVAs distributed as **`180` in `ntdll` RVAs `[973941, 974074]`** (all inside `[973856, 974316)`; `103` in `compute1`, `77` in `compute2`), **`3` in other user images** (`ucrtbase` 1, `_ctypes.pyd` 1, `python312` 1), and **`11` in kernel images** (`ntoskrnl` 7, `nvlddmkm.sys` 2, `wdf01000.sys` 1, `dxgmms2.sys` 1, all in `compute1`). Against `p05-2` OFF (`C=180, H=3, K=3`), those unqualified descriptive differences would be `(0, 0, +8)` — but they **cannot** narrow qualified `L_c` or repair `p05-1`'s missing CodeView, mismatched user headers, or missing live loss counters.
2. **Missing CodeView on `libffi-8` in `p02-1` (sole unresolved compute event outside `p05-1`):** Ordinal `162151` (`q = 976176336056`, `compute1`, `module = "libffi-8"`, `rva = 4323`, `stack_comparison = "agrees"`). The local disk binary (`sha256: eff52743...`, `size=45056`, `stamp=1675978835`, `checksum=93842`) genuinely carries **no RSDS debug directory (`rsds: []`)**, so ETW captured `guid = 0000..., age = 0` (`no_matching_captured_codeview`). Conservatively kept as `identity = "user_only"` $\to \{C, H\}$ (`1/162` unresolved in `p02-1`), producing the 1-sample interval width `[155, 156]` on `p02-1` `C` and `[87, 88]` on 7-pair `C`.
3. **Recovery of the 1 missing-stack ON event (`p02-1` ordinal `177687`):** `q = 976176704841`, `module = "ntdll"`, `rva = 973947` (inside `[973856, 974316)`), `stack_comparison = "no_stack"`. This single event accounts for the exact `+1` difference between WP-0061's `1,212` confirmed ON `C` samples on the `7` complete ON runs and WP-0060's `1,211` stack-dependent CRC witnesses (`2,059/2,060` attached ON stacks).
4. **Module composition of qualified compute `H` and `K`:**
   - Qualified scored `H`: ON (`16` total: `python312` 12, `_ctypes.pyd` 2, `ucrtbase` 1, plus `1` non-leaf `ntdll` event on `p06-2` ordinal `229062` at RVA `118515`, outside both `leaf` and `helper`) vs OFF (`14` total across 8 runs / `11` across 7: `python312` 11, `_ctypes.pyd` 3).
   - Qualified scored `K`: ON (`39` total across 7 complete runs: `ntoskrnl` 21, `nvlddmkm.sys` 11, `usbxhci.sys` 4, `dxgmms2.sys` 2, `ucx01000.sys` 1) vs OFF (`24` across 8 runs / `21` across 7: `nvlddmkm.sys` 16, `ntoskrnl` 5, `dxgmms2.sys` 2, `cng.sys` 1). Notably, GPU/USB driver DPCs (`nvlddmkm`, `dxgmms2`, `usbxhci`, `ucx01000`) appear heavily in `K`, and `p06-2` alone accounts for `17` ON kernel samples (`+16` vs `p06-1`).
5. **Post-thread-end `in_lifetime = False` (`47` events):** All `47` occur strictly `after_thread_end` in kernel teardown (`0` inside compute phases), leaving compute bounds completely unaffected while preserving exact whole-worker base-count parity (`2,060` ON / `1,865` OFF). Similarly, all `29` `prior_crc_leaf_match` hits outside compute occur `before_compute1` (the 8 warm-up CRC calls).

### 5. Challenge to elapsed-time attribution, smallest discriminating observation, and Fable disposition

**Does the sampled excess identify elapsed-time attribution? No.** Five independent lines of mathematical and empirical evidence defeat attributing WP-0060's `+16.896 ms` compute running / `+3.546 ms` ready / `+20.837 ms` elapsed contrast to any single class from these counts:
1. **Unresolved 8-pair sign on `C`:** Under strict qualification, the 8-pair `C` contrast spans `[-93, +102]` (mean `[-11.625, +12.75]`).
2. **Model III deterministic non-identifiability (Handoff p.5):** Point samples at nominal `1 ms` cadence yield zero deterministic continuous-time lower bound (`[0.4, 4.0] ms` counterexample). In particular, synchronous stack-walk work executed **immediately after** latching a `SampledProfile` IP, or during `CSwitch`/`ReadyThread` transitions, sits in the intersample shadow and does not increment `K` at the sampled instant.
3. **Empirical violation of Eq. (5) proportionality (`R / N_cert` drift) and unprofiled `ready` time:** Cross-checking WP-0060 pinned [endpoints.json.gz](../../../research/WP-0060/evidence/endpoints.json.gz) against `N_cert` exposes direct per-pair divergence:
   - **Pair 7 (`ON-first`):** $\Delta N_{\text{cert}} = +9$ ($\Delta C = +11, \Delta H = +1, \Delta K = -3$), yet **$\Delta R = +23.542\text{ ms}$** (`R/N_cert` shifts from `0.9599` OFF to `1.0455 ms/sample` ON — `~14.5 ms` of extra running time with no matching sample excess).
   - **Pair 4 (`OFF-first`):** $\Delta N_{\text{cert}} = -2$ ($\Delta C = -6, \Delta H = +2, \Delta K = +2$), yet **$\Delta R = +1.486\text{ ms}$** (opposite sign to $\Delta C$ and $\Delta N_{\text{cert}}$).
   - **Pair 5 (`ON-first`):** $\Delta N_{\text{cert}} = +8$, yet **$\Delta R = +0.659\text{ ms}$** (`R/N_cert = 0.9628` ON vs `1.0007` OFF).
   - Across all `8` pairs, mean $\Delta N_{\text{cert}} = +14.875$ vs $\Delta R = +16.896\text{ ms}$, plus `+3.546 ms` of `ready` time (`\Delta Q`) that receives **zero** `SampledProfile` events because ready threads are not executing on a CPU.
4. **In-leaf `C` excess does not distinguish mechanism:** All `16` workers executed the identical fixed `512 × 4 MiB` CRC contract (`0x2fa53200`). Observing `+53` `C` samples in Pair 3 (`\Delta K = 0`, `\Delta R = +53.351 ms`) means the worker was sampled longer inside `crc32_sse42_simd_`, which is consistent with **slower execution rate** (CPU frequency/P-state throttling, SMT sibling contention, cross-core migration, cache/TLB eviction from stack walks, or period-2 export carryover) rather than extra CRC work.
5. **Within-run core-migration swing & `98%` order concentration:** In `observations.json`, `compute1` migrates across `8–12` logical CPUs (`81–130` samples for 256 CRC calls), whereas calm single-core `compute2` runs on CPU `2` (`p02-1`, `p02-2`, `p03-1`, `p04-1`, `p04-2`, `p05-1`) cluster tightly at `73–79` samples — a ~`20 ms` within-run execution-rate swing on **unchanged arm and workload**. In Pair 3 `compute2`, `p03-1` OFF stayed on CPU `2` (`74` samples), whereas `p03-2` ON migrated across CPUs `{0, 1, 2, 3, 4}` (`101` samples, `+27` in `compute2` alone). Combined with `98%` of 7-pair `C` excess and `100%` of `K` excess occurring in `OFF-first` (period-2 ON), host scheduling/frequency/carryover remains confounded with stack collection.

**Smallest discriminating observation:** Before any new timed CRC attribution claim (and after fixing WP-0060's collector-counter persistence on export timeout), run a small unscored, balanced, **single-core-pinned (non-CPU-0, e.g., CPU `2`)** diagnostic with adequate inter-run cooldown that records per-phase **hardware retired instructions, unhalted core cycles, and reference cycles/frequency** alongside ON/OFF stack collection:
- Constant instructions + constant core cycles + higher wall/reference time $\implies$ clock-frequency/power throttling or carryover (not stack-walk instruction cost).
- Constant instructions + higher core cycles (lower IPC) inside CRC $\implies$ microarchitectural/cache/TLB/SMT slowdown in `crc32_sse42_simd_`.
- Constant user CRC cycles/instructions while running time still rises $\implies$ intersample kernel/stack-walk shadow.
- Collapse of the `+20 ms` order asymmetry and `compute1`/`compute2` gap under core pinning + cooldown $\implies$ migration/DPC/carryover confounding.

**Fable memo disposition: Do NOT spend a Fable call.** Per the adopted Fable pilot rule, Fable is engaged only when a design choice, open proof obligation, or ambiguous experiment could change an architectural decision. Here: (i) all archive bounds are mathematically tight (`0` edge events, `common_offset == robust`, `helper_sensitivity == primary`, only `1` unresolved compute event outside `p05-1`); (ii) `p05-1`'s `194/194` unqualification is a missing-CodeView/header custody limit, not an analytical slack; and (iii) Model III already proves no archive-only bound can recover continuous intersample residence or separate IPC/frequency slowdown from intersample recorder work without hardware cycle/affinity telemetry. A Fable memo would add no decision-relevant change; close the offline archive study without spending a Fable call.

### 6. Independent policy audit (`AGENTS.md` Fable pilot amendment)

Verified commit `492420f91ce46b0934a6e0164cdc1f7a008be8bb` against pinned prior blob `548da8813482a2598d437a63501f3c82820c7daa` (`8259bc93`) and the supplied amendment files:
- `source/amendment.md` and `source/bundle/AGENTS-Fable-amendment.md` are byte-identical (`SHA-256: 9fd97adeb57d981be1fd57dda06950e10932566b859c010b6a2331f8f9bce1f9`), matching page 7 of `handoff.txt` and `source/bundle/AGENTS-Fable.patch` (`9b925e675bdc2d5cfc44746e224bc63c8e6c7803e9e86e905cd6f8bf7918f244`).
- The adopted section `## Fable research architect pilot for eLedgerCare` in [AGENTS.md](../../../../AGENTS.md) is an **exact byte match** to `AGENTS-Fable-amendment.md`, remains strictly scoped to eLedgerCare (no upstream Workspace Ledger authority), preserves single-memo budgeting, independent non-author verification, honest provider/model/usage disclosure, and historical preservation of the zero-fixture WP-0060 Fable outcome.

### 7. Post-return extractor source audit (read ONLY after locking `count-return.json`)

After sealing `observations-return-raw.json`, [count-return.json](../../../research/WP-0061/gemini/count-return.json), and private `numerical-return-lock.json`, inspected the five copied extraction/projection/symbol source files in private `source-audit/` (`BaseSamples.cs` `2bfdc421...`, `extract.ps1` `c8267f57...`, `pefacts.py` `33695bbb...`, `project.py` `65ec24bd...`, `symbol-names.ps1` `e1f9c4bf...`; did **not** open `counts.py`):
- **Symmetric base-IP extraction confirmed:** `BaseSamples.cs` iterates raw `ETWTraceEventSource.AllEvents` identically for ON and OFF, reading raw unsigned 64-bit IP (`BitConverter.ToUInt64(bytes, 0)`) and target TID (`ToUInt32(bytes, width)`) independently of stack lookup, and `project.py` checks raw-vs-typed payload parity (`payload_equal`), unique ordinals, and stack-leaf corroboration.
- **Dual symbol-extent corroboration confirmed:** `symbol-names.ps1` (DIA `IDiaSession`) and `pefacts.py` (PE `.pdata` directory 3) independently verify single-fragment, unsplit half-open extents for `crc32_sse42_simd_` (`[973856, 974316)`) and `crc32_z` (`[972944, 973809)`), plus DIA extent `[1067040, 1067045)` for `RtlComputeCrc32`.
- **Four minor source-audit notes (none altering the locked WP-0061 counts):**
  1. `project.py` line 63 compares `target_tid == decoded_tid` as decimal strings (benign because line 61 enforces `int(target_tid) == int(decoded_tid) == w["tid"]`).
  2. `project.py` line 23 (`not captured[1]`) would reject a hypothetical valid PDB with `age == 0`; benign here because every qualified RSDS image has `age == 1` and `libffi-8` genuinely has `rsds: []`.
  3. `project.py` lines 55–56 retain `decoded_pid == w["pid"]` events even when `in_lifetime == False`, explaining the `47` post-thread-end kernel teardown events (`0` in compute) while matching WP-0060 whole-worker base counts.
  4. `symbol-names.ps1` line 33 only calls `getFunctionFragments_RVA` when `count == 1`; benign here because all three symbols had `fragment_count == 1, split == 0`, but would need array sizing by `count` for future PGO-split builds.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| Verify sealed constructor/test byte-exact SHA-256 against `freeze-lock.json` | Python `3.12.10`, `635c7f250a406ae7aad70878d62a848aa24b433d` | Pass: `constructor.py` (`d3f2aa0f...`) and `test_constructor.py` (`fd5532fb...`) byte-exact | Private `freeze-lock.json` |
| Official CLI execution: `python -I -B docs/research/WP-0061/gemini/constructor.py <private>/observations.json -o <private>/observations-return-raw.json` | Python `3.12.10`, `635c7f250a406ae7aad70878d62a848aa24b433d` | Exit `0`; `312,299` B output (`4e7ff2e7...`); `54/54` closures `True`, `0` edges, `0` helper hits, `0` identity conflicts | [count-return.json](../../../research/WP-0061/gemini/count-return.json), private `observations-return-raw.json` |
| Cross-check all `18` runs against WP-0060 public `observations.json.gz` & `endpoints.json.gz` | Python `3.12.10` | Pass: exact match on `18/18` base counts (`4,393`), compute phases, markers, offsets, validity; `R/N_cert` & CPU distributions audited | [count-return.json](../../../research/WP-0061/gemini/count-return.json) |
| Independent policy text check (`AGENTS.md` `492420f9` vs `source/amendment.md` & `AGENTS-Fable.patch`) | Python `3.12.10`, Git | Pass: exact byte match to `9fd97ade...` on top of prior blob `548da881...` | [AGENTS.md](../../../../AGENTS.md) |
| Post-lock source audit of copied extractor/projection files (`source-audit/{BaseSamples.cs,extract.ps1,pefacts.py,project.py,symbol-names.ps1}`) | Read-only inspection after `numerical-return-lock.json` | Pass: symmetric base-IP extraction verified; 4 minor non-blocking notes recorded; `counts.py` not opened | Private `numerical-return-lock.json` |
| Checks not run: raw `.etl` inspection, live `extract.ps1`/`symbol-names.ps1` execution, chair `counts.py`/results, Opus results, new captures | Out of role scope / independence boundary | Not run by design | Disclosed above |

## Review map

- Unmodified sealed constructor (`635c7f250a406ae7aad70878d62a848aa24b433d`): [constructor.py](../../../research/WP-0061/gemini/constructor.py) (`d3f2aa0f6d92522291a41d248ca227f43ab70182b43cf9d14a68b25a5a04392d`)
- Unmodified sealed tests (`635c7f250a406ae7aad70878d62a848aa24b433d`): [test_constructor.py](../../../research/WP-0061/gemini/test_constructor.py) (`fd5532fb62080de2b92e15530d54f90a82144c9cb7b4218b17db9120bb4f218a`)
- Compact digest-bound keyed numerical return: [count-return.json](../../../research/WP-0061/gemini/count-return.json) (`c97874a005cd1fe496b4ba227dc5ce6b86ae1720ab8e3867f0d1881f823eaa38`)
- Adopted Fable pilot text audited: [AGENTS.md](../../../../AGENTS.md) (`492420f91ce46b0934a6e0164cdc1f7a008be8bb`)

## Risks, disagreements, and unfinished work

- **Permanent unqualification of `p05-1`:** Missing CodeView on all `9` images, zero PE timestamps on all `4` user images, and missing live collector counters leave all `194/194` compute samples in `p05-1` qualified-unresolved and keep the 8-pair `C` contrast sign unresolved (`[-93, +102]`). Descriptive observed `p05-1` RVAs (`180` in leaf, `3` other user, `11` kernel) must not be conflated with qualified bounds.
- **No continuous-time causal attribution from archive counts:** Even in the `7` complete pairs (`C in [+87, +88]`), Model III non-identifiability, `R/N_cert` divergence, unprofiled `ready` time, `98%` `OFF-first` concentration, and ~`20 ms` within-run core-migration swings prevent attributing WP-0060's elapsed-time difference to CRC work vs recorder shadow vs host scheduling/frequency carryover.
- **Chair & Opus reconciliation pending:** `eld-coordinator` reconciles [count-return.json](../../../research/WP-0061/gemini/count-return.json) against chair counts and `eld-owner-probe` runtime/symbol review (`/001`).

## Handoff

- **Next action:** `eld-coordinator` reconciles [count-return.json](../../../research/WP-0061/gemini/count-return.json) against chair counts, integrates `eld-owner-probe` `/001`, publishes `review/wp-0061-counts` exact bytes, updates `INDEX.md`/`CURRENT.md`, and issues final WP-0061 `/004` disposition (closing without a Fable memo).
- **Next owner:** `eld-coordinator`
- **Branch & local paths:** `review/wp-0061-counts` at unchanged `635c7f250a406ae7aad70878d62a848aa24b433d`, with local untracked [count-return.json](../../../research/WP-0061/gemini/count-return.json) and `docs/agent-reports/eld-math-reviewer/WP-0061/002_2026-12-09_review_eld-math-reviewer.md`.
- **Publication receipt:** Local authoring only; commit, push, remote confirmation, and ledger updates are pending coordinator publication.
