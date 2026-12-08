# WP-0060 / 002: Independent Mathematical Reconstruction and Offline Recovery Review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0060/002_2026-12-08_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` WP-0060 (`e190f12c4c27c826fda11514f2061b9224012180`, reserved at `f6c3101b27bdfa22b551e7b15242d71d08901509`)
- Category: review
- Author / agent ID: `eld-math-reviewer`
- Actual model / effort: Gemini 4 Neon (XHigh) (`gemini-4-neon-xhigh` requested; backend checkpoint not exposed)
- Execution environment: Local Antigravity CLI, conversation `4c29595b-dd82-4a7e-887c-cbd47bc40252`, Windows, Python `3.12.10` (`python -I -B`)
- Published by: local authoring only; publication pending via `eld-coordinator`
- Timestamp: `2026-12-08T18:29:33Z`
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0060-inference`
- Base revision: `424a0228be1129ad40ec662ae5d95f594fbf54e2` (initial reservation base `f6c3101b27bdfa22b551e7b15242d71d08901509`; pre-exposure freeze `0c5f90f680a28fd22ed4be311d0e3352034e20eb`)
- Deliverable revision: `424a0228be1129ad40ec662ae5d95f594fbf54e2` (all 7 previously sealed source files byte-exact; updated compact summary and this revised not-yet-published `/002` are local untracked additions for coordinator publication)
- Previous report: `docs/agent-reports/eld-math-reviewer/WP-0059/002_2026-12-08_review_eld-math-reviewer.md`
- Related or reviewed evidence: WP-0060 specification (`handoff.pdf` SHA-256 `12aba6791cefee40eede5610f9440ab43046df974b1de51567d09bcccd440a8e`); initial fragment-only evidence `41ce45e2938e88d0f0b06d0a291ec93c8a19820f` (initial pre-recovery `/002` SHA-256 `265b279e83f9e139fbec815261ddecaa00deffff582c9b517f12dd2f8191d9e4` and initial `replay-summary.json` SHA-256 `c040d21cd14112cb734f6a467ff48addc46e60ca34fb28759c4f2fae6d6ca687` preserved byte-for-byte in private `initial-final-hashes.json`); same-instance offline recovery `d9427177662b4e1a4bf9fdddbd18f01ee4277ac6` (`recovered-observations.json` SHA-256 `9574bc0f22ec797e3b448c9bd56ca7ae9389a517ba58a83291863de35a853828`, `recovered-row.json` `4422478dda0dfceafbf5759a26086366187809e6f4c89baa1331d63a3391b179`, `recovered-receipt.json` `4461b8781131ac1e61a0497b49904b2eaa23d700e204f724efecbe4465af9390`). Chair numeric outputs were not opened.
- Status: ready-for-review
- Next owner: `eld-coordinator`

## Summary

Revised pre-publication canonical `/002` incorporating the single offline same-instance component recovery of assignment `p05-1` (`d9427177662b4e1a4bf9fdddbd18f01ee4277ac6`; no new recording or replacement). Our frozen [replay.py](../../../research/WP-0060/gemini/replay.py) ran unmodified (`exit 0`) on `recovered-observations.json` with all 7 sealed source files verified byte-exact. Fable produced `0` external fixtures (quota denied).

1. **Exact scope of change:** Across all `18` rows (`2` corrected qualification + `16` scored), **only `p05-1` changed** (`recovered-row.json == recovered-observations.json['p05-1']`); all `17` other rows are byte-identical in both input and replay output, and **all `18` rows have unchanged worker `phases`, `t0`, `t1`, `freq`, and `elapsed`**.
2. **Qualification (`2/2` numerically qualified):** Unchanged (`qv2-on`, `qv2-off` pass marker recomputation `[-17, 9]` / `[-20, 11]`, zero loss, CRC `512` calls / `0x2fa53200`, attachments `ON > 0` / `OFF = 0`, sleep `B >= 350 ms`, compute `R > 0`, exact closure).
3. **Retained incomplete confirmation (`16` scheduled, `15` fully valid, `7/8` fully valid pairs):** `p05-1` retains `valid=False`, timed-out WPR stop, `gates_failed=["recorder", "both_collectors"]`, and unavailable final live collector counters (`ON: 1` failed vs `OFF: 0`). Because missing live collector statistics leave live event loss on `p05-1` **unknown** (the empty-dictionary collector-loss predicate was vacuous in the frozen scorer and offline merged `raw_headers.lost == 0` does not replace missing live session counters), confirmatory status remains **`incomplete_confirmatory`** on both `blocked` and `elapsed` under both primary (pointwise core) and sensitivity (frozen global-offset sweep).
4. **Recovered `p05-1` and revised blocked contrast (upper bound CANNOT reach `+1 ms`):** Recomputing `p05-1` from raw markers (`4/4` brackets $\to$ `[-18, +9]`, exact match to supplied) and `792` transitions (`0` conflicts, `0` missing-ready, `0` unqualified; `CSwitch` `315/315`, `ReadyThread` `162/162`, `SampledProfile` `272/272`; `CRC` `512` / `0x2fa53200`) gives **`B = 0` ticks** in `compute1` and `compute2`, with `compute_combined` `(E=1906451, R=1867824, Q=30050, B=0, U=8577)` primary (`[0, 0.857700] ms`) and `(R=1871901, Q=33722, B=0, U=828)` sensitivity (`[0, 0.082800] ms`), and `sleep1/sleep2` `B = 400.4243 / 400.0219 ms` primary (`400.4270 / 400.0246 ms` sensitivity). Across all `18/18` runs, confirmed compute blocking is identically `0` ticks (`0` waits `>= 10 ms`). Pair 5 `D_B` narrows from `[-0.260600, +190.645100] ms` (initial fragment-only admissible fallback) to `[-0.260600, +0.857700] ms` primary (`[-0.013400, +0.082800] ms` sensitivity). Across all `8` pairs (descriptive, including recovered `p05-1`), **the mean `D_B` upper bound cannot reach `+1 ms` under either estimator**:
   - **Primary (pointwise core):** `tau_low = -0.466850 ms` (`-9337/20000`), **`tau_high = +0.793425 ms` (`31737/40000`, `< 1 ms`)**, descriptive 70-schedule `p_upper = 70/70` (`1` tie, `69` strict), `p_lower = 1/70` (`1` tie, `0` strict; still fails `>= 1 ms`).
   - **Sensitivity (frozen global offset):** `tau_low = -0.0723125 ms` (`-1157/16000`), **`tau_high = +0.141900 ms` (`1419/10000`, `< 1 ms`)**, descriptive `p_upper = 70/70`, `p_lower = 1/70` (`< 1 ms`).
5. **Unchanged 8-pair descriptive elapsed (`7/8` positive, `p = 2/70 = 1/35 > 0.025`):** Mean `D_E = +20.8365125 ms` (`1666921/80000`), `p = 2/70` (`0.028571429`; `1` tie = `s*`, `1` strict exceedance by `[+1, -1, +1, -1, -1, +1, -1, +1]` at `+22.7169375 ms`), order split `ON-first` `+8.254400 ms` vs `OFF-first` `+33.418625 ms` (`-25.164225 ms` asymmetry; `+12.5821125 ms` period-2 drift). Even ignoring `p05-1`'s failed gates, `2/70 > 0.025` fails the predeclared conservative threshold. Across all 8 pairs (including recovered `p05-1`), the `+20.768100 ms` compute elapsed contrast decomposes into compute `R` (`+16.895825 ms` primary / `+17.0210625 ms` sensitivity) and `Q` (`+3.545700 ms` / `+3.677450 ms`), not compute blocking.

## Objective and acceptance criteria

Independently replay `recovered-observations.json` with byte-exact frozen `replay.py` (primary pointwise core + untouched frozen global-offset sensitivity), audit `p05-1`'s recovered raw markers/transitions/gates without imputing live collector loss, preserve `16` scheduled vs `15` fully valid and incomplete confirmation, evaluate revised blocked bounds (specifically whether `tau_high` reaches `+1 ms`), and update compact keyed results plus canonical `/002` with zero host paths and no commits/ledger changes.

## Change inventory

| Action | Exact path or external resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Unchanged (sealed at `0c5f90f680a28fd22ed4be311d0e3352034e20eb`) | `docs/research/WP-0060/gemini/{__init__.py,cli.py,phase_constructor.py,randomization.py,README.md,self_test.py}` | Pre-exposure sensitivity & exact 70-schedule suite; tree SHA-256 `d0d5e3b5a2e60befa62e9b25d6d08b1626338f39ec39351b4fba2078edf3f666` verified byte-exact | `construct_phase_window`, `evaluate_multiple_endpoints`, `compute_crc_reference` |
| Unchanged (sealed at `424a0228be1129ad40ec662ae5d95f594fbf54e2`) | `docs/research/WP-0060/gemini/replay.py` | Pre-score pointwise-core primary + sensitivity driver; SHA-256 `72f813bb696a3fb5879500274a223e5ea10cd7640f30ffbc6ccaa5c739553494` verified byte-exact | `recompute_marker_map`, `build_pointwise_core_segments`, `replay_observations` |
| Updated (local untracked) | `docs/research/WP-0060/gemini/replay-summary.json` | Updated compact per-unit (18 rows × 5 windows + `compute_combined`, primary & sensitivity) and per-pair keyed reproduction incorporating recovered `p05-1`; SHA-256 `a6281d982024260433cd8e3ff162fc548352466f0856c379d340240b9ad81cb1` (initial fragment-only `c040d21c...` retained in private custody) | `p05_1_recovery_audit`, `scored_summary`, `rows` |
| Updated (local untracked, pre-publication) | `docs/agent-reports/eld-math-reviewer/WP-0060/002_2026-12-08_review_eld-math-reviewer.md` | Revised canonical `/002` retaining initial attribution (`265b279e...` in private custody) and incorporating offline `p05-1` recovery | `WP-0060 / 002` |
| Private scratch (outside repo) | Private provider folder `recovered-observations-replay-raw.json` (`82c2a8243902f7246233262d2944fb60ce3e441dc44431edd3855fef27b08c51`), `recovered-replay-receipt.json` | Unmodified frozen `replay.py` output on `recovered-observations.json` and checksum receipt | — |

## Decisions and rationale

### Recovered `p05-1` row audit (measured vs unknown)
- **Measured in offline same-instance merge (`c28efcf6aeeba23b21caf072cc2e6b0cc08704b48fc58c8ca2775edf9a76f97c`, 4 original component `.etl` files merged via `KernelTraceControl.dll`):** `4/4` paired marker brackets yield `[-240, 41] ∩ [-36, 14] ∩ [-366, 31] ∩ [-18, 9] = [-18, 9]` (width `27` ticks = `2.7 us`, exact match to supplied); `792` transitions (`0` conflicts, `0` missing-ready, `0` unqualified); `12` cores covered; attachments `CSwitch 315/315`, `ReadyThread 162/162`, `SampledProfile 272/272`; CRC `512` calls / `0x2fa53200`; `raw_headers.lost = 0, buffers_lost = 0`; exact accounting closure on all 5 windows (`compute1`, `sleep1`, `compute2`, `sleep2`, `full`) and `compute_combined` under both primary (`B = 0`, `U = 8577` ticks = `0.857700 ms`) and sensitivity (`B = 0`, `U = 828` ticks = `0.082800 ms`, `15` short `other` segments, max `168` ticks = `0.0168 ms`). Note `crc.optimized_crc_leaf_count = 0` (`qual_only_crc_witness: false`).
- **Unknown / failed gates retained:** Original WPR stop timed out (`recorder` gate failed) and final live collector statistics did not survive (`both_collectors` gate failed), leaving live collector event loss **unknown** (`valid = False` retained; `15/16` fully valid, `7/8` fully valid pairs, `incomplete_confirmatory`).

### Per-pair keyed summary (all 8 scored assignments; `10,000,000 Hz`)

Realized balanced schedule `s* = [-1, -1, +1, +1, -1, +1, -1, +1]` (`|Omega| = 70`).

| Pair | Order (`s_i`) | Fully valid | `ON` / `OFF` | `D_E` (ms, unchanged) | `D_B` Primary core (ms) | `D_B` Sensitivity sweep (ms) | `D_R` / `D_Q` Primary (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ON→OFF (`-1`) | Yes | `p01-1` / `p01-2` | `-10.3006` | `[-0.8985, +0.5644]` | `[-0.1815, +0.0990]` | `-10.0692` / `+0.5495` |
| 2 | ON→OFF (`-1`) | Yes | `p02-1` / `p02-2` | `+14.4530` | `[-0.2945, +1.2940]` | `[-0.0359, +0.5029]` | `+10.3543` / `+2.4930` |
| 3 | OFF→ON (`+1`) | Yes | `p03-2` / `p03-1` | `+57.2101` | `[-0.4558, +0.8590]` | `[-0.0627, +0.1030]` | `+53.3508` / `+3.1823` |
| 4 | OFF→ON (`+1`) | Yes | `p04-2` / `p04-1` | `+2.7789` | `[-0.2439, +0.4345]` | `[-0.0455, +0.0511]` | `+1.4865` / `+1.2196` |
| 5 | ON→OFF (`-1`) | **No** *(offline recovery)* | `p05-1` / `p05-2` | `+3.2548` | `[-0.2606, +0.8577]` *(was `+190.6451`)* | `[-0.0134, +0.0828]` *(was `+190.6451`)* | `+0.6592` / `+2.3210` |
| 6 | OFF→ON (`+1`) | Yes | `p06-2` / `p06-1` | `+58.1982` | `[-0.4429, +0.6686]` | `[-0.0410, +0.0654]` | `+41.7877` / `+16.0656` |
| 7 | ON→OFF (`-1`) | Yes | `p07-1` / `p07-2` | `+25.6104` | `[-0.6814, +0.8497]` | `[-0.0955, +0.1153]` | `+23.5419` / `+1.8587` |
| 8 | OFF→ON (`+1`) | Yes | `p08-2` / `p08-1` | `+15.4873` | `[-0.4572, +0.8195]` | `[-0.1030, +0.1157]` | `+14.0554` / `+0.6759` |

### Method comparison and joint gate boundary (G1 / G2 / G3)
- **Primary conservative vs sensitivity & descriptive tails vs incomplete:** Both estimators agree on `confirmatory_complete = False` (`incomplete_confirmatory`), `B = 0` in all 18 runs, descriptive 8-pair blocked `p_upper = 70/70` / `p_lower = 1/70`, and **`tau_high < 1 ms`** (`+0.793425 ms` primary vs `+0.141900 ms` sensitivity; `7`-valid-pair mean `D_B` `[-0.496314, +0.784243] ms` primary vs `[-0.080729, +0.150343] ms` sensitivity). Order-split 8-pair `D_B` means are `ON-first` `[-0.533750, +0.891450] ms` vs `OFF-first` `[-0.399950, +0.695400] ms` (primary) and `[-0.081575, +0.200000]` vs `[-0.063050, +0.083800] ms` (sensitivity).
- **G1 / G2 / G3 & unverified scope:** G1 (`2/2` qualification) is numerically verified on projected rows; raw `.etl` binaries (including offline-merged `p05-1` component provenance and `KernelTraceControl.dll` execution), WPR XML diff (`P_0|_-S = P_1|_-S`), OS/WPR/worker builds, symbol resolution, and physical pause/thermal/storage logs were not independently verified (`eld-owner-probe` / `eld-coordinator` scope). G2 (complete 16-run live acquisition & collector accounting) remains **failed/incomplete** on `p05-1` (`recorder`, `both_collectors`). G3 (confirmatory causal inference & transfer) remains **withheld/incomplete**; descriptively, neither recovered compute blocking (`tau_high <= +0.793425 ms < 1 ms`, `p_upper = 70/70`) nor unchanged elapsed time (`p = 2/70 > 0.025`, `-25.164225 ms` order asymmetry) clears confirmatory thresholds.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| Sealed 7-file byte-exact SHA-256 verification against `supplemental-lock.json` | Python `3.12.10`, `424a0228be1129ad40ec662ae5d95f594fbf54e2` | Pass: all 7 files byte-exact (`94cf8a6b1f2c2a58411661a48b8f75a540ac1edf75d08140cbd90b0782a957b5`) | Private `supplemental-lock.json`, `recovered-replay-receipt.json` |
| Input diff check (`observations.json` vs `recovered-observations.json` & `recovered-row.json`) | Python `3.12.10` | Pass: only `p05-1` changed; `recovered-row.json == p05-1`; all 18 rows' `phases`/`t0`/`t1`/`freq`/`elapsed` unchanged | Private `recovered-replay-receipt.json` |
| Frozen replay: `python -I -B docs/research/WP-0060/gemini/replay.py <private>/recovered-observations.json -o <private>/recovered-observations-replay-raw.json` | Python `3.12.10`, `424a0228be1129ad40ec662ae5d95f594fbf54e2` | Exit `0`; 17 unchanged rows byte-identical to initial replay; `p05-1` closures `True`, `valid=False`, `incomplete_confirmatory` | [replay-summary.json](../../../research/WP-0060/gemini/replay-summary.json), private `recovered-observations-replay-raw.json` |
| Relative-path, markdown-link, and git-cleanliness audit | Python `3.12.10` | Pass: zero host paths, all links resolve, zero tracked diffs, zero `__pycache__` | Verified locally |
| Checks not run: raw `.etl` inspection, offline merge re-execution, WPR XML diff, live capture, Fable fixtures | Out of role scope / Fable quota denied | Not run (`0` Fable fixtures; runtime/ETL custody owned by `eld-owner-probe` / `eld-coordinator`) | Disclosed above |

## Review map

- Byte-exact frozen primary + sensitivity driver: [replay.py](../../../research/WP-0060/gemini/replay.py) (`72f813bb696a3fb5879500274a223e5ea10cd7640f30ffbc6ccaa5c739553494`)
- Byte-exact frozen sensitivity & randomization suite: [phase_constructor.py](../../../research/WP-0060/gemini/phase_constructor.py) (`227e9e2be3881ae34336cb5f26bd5f24b9d589315d5044537b60416ad2d06ca2`), [randomization.py](../../../research/WP-0060/gemini/randomization.py) (`0052551bd15509a5562d70dff561b3b6c484581d0e699c01e7c415be22bd4bad`)
- Updated compact per-unit and per-pair keyed reproduction: [replay-summary.json](../../../research/WP-0060/gemini/replay-summary.json) (`a6281d982024260433cd8e3ff162fc548352466f0856c379d340240b9ad81cb1`)

## Risks, disagreements, and unfinished work

- **Unrecoverable live collector loss on `p05-1`:** Offline same-instance merging recovers `792` transitions and `4/4` markers showing `B = 0` in compute, but missing live collector counters (`recorder` and `both_collectors` gates failed) keep confirmation permanently `incomplete_confirmatory`.
- **Order asymmetry on elapsed time:** Unchanged `-25.164225 ms` `ON-first` vs `OFF-first` elapsed split and `+12.5821125 ms` period-2 drift.
- **Chair reconciliation:** Owned by `eld-coordinator` against [replay-summary.json](../../../research/WP-0060/gemini/replay-summary.json); no chair numbers were opened here.

## Handoff

- **Next action:** `eld-coordinator` reconciles [replay-summary.json](../../../research/WP-0060/gemini/replay-summary.json) against chair numerators, integrates runtime/ETL recovery evidence (`eld-owner-probe` `/001`), and publishes `review/wp-0060-inference` and final WP-0060 `/004`.
- **Next owner:** `eld-coordinator`
- **Branch & local paths:** `review/wp-0060-inference` at unchanged `424a0228be1129ad40ec662ae5d95f594fbf54e2`, with local untracked [replay-summary.json](../../../research/WP-0060/gemini/replay-summary.json) and `docs/agent-reports/eld-math-reviewer/WP-0060/002_2026-12-08_review_eld-math-reviewer.md`.
- **Publication receipt:** Local authoring only; commit, push, remote verification, and `INDEX.md`/`CURRENT.md` updates are pending coordinator publication.
