# WP-0076/003 Independent evidence reconstruction of balanced router timing

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0076/003_2026-12-22_review_eld-math-reviewer.md` (`INDEX.md` WP-0076/003)
- **Category** review · **Author** `eld-math-reviewer` · **UTC** 2026-12-22T11:15:51Z
- **Route** Gemini Neon via Antigravity CLI (extra high requested, backend/effort unexposed locally, chair records actual route/session) · **Session** `ca95b2b2-a6f7-4f6f-86ff-6a553e2b2822`
- **Branch and base** `jackgumpe/eledgercare` `review/wp-0076-replay` (`w076-gemini`, clean) at `2d175a2c724aac0ad4ad08383ca0cf1ce798379d` (packet base `46afa6fd674fdb9e2beeaca4809e024e2d1ab7e2`, `/001` `af8f6a4a49dff0374af9f53f2e0dd197345799a1`, source `b6e361d9f6f512924fe8073b77d20ec3b943fd29`, `/002` `192210379437aa5a0a3636fcc23ca4bd5feafaf9`, release `f3851465a0a70f4dc51c2aeaeab9005562331a0c`)
- **Status** accepted (inline only, chair publishes verbatim on owned branch, receipt pending) · **Next owner** `eld-coordinator`

## Disposition and independence

**ACCEPT** the WP-0076 design, saved evidence and `unresolved` verdict. No release blockers exist and no source or evidence corrections are needed. My role authored `WP-0075/003` and `WP-0075/007`, narrowing the hurdle and `autocast` boundaries later used here. I authored none of `/001`, WP-0076 code, release or evidence, so this review is independent.

## What the results support

**Outer spans and ranking.** Preparation `P` and selection `S` nearly tie in host time on the 16-hit sample (medians `132.373` vs `128.473 ms` in B, `135.139` vs `132.215 ms` in C, each `17–18%` of `T`). All six B gaps `S-P` are negative (`-5.215` to `-1.185 ms`, median `-3.254 ms`), yet the smallest lead `1.185 ms` (Block 3) sits below `R_B=4.030 ms` (Blocks 5, 3), leaving `outer_only` unresolved. Five C gaps are negative (`-5.423` to `-0.661 ms`, median `-2.344 ms`) while Block 4 C flips to `+0.654 ms`, giving `R_C=6.077 ms` (Blocks 4, 6) and `H=4.884 ms` (Block 4). Neither direction clears `E=6.077 ms` or sensitivity `D=41.748 ms` (`C-B` in `T`, Block 4). Astra's `/001` prediction stands and WP-0074's positive leads (`+0.341`, `+4.468 ms`) did not persist.

**Inner amounts and overhead.** In C, weighting `W` (`69.854 ms` median) and projection/normalization `Q` (`69.409 ms`) nearly tie (`W-Q` `-1.126` to `+3.357 ms`, median `+0.840 ms`, four positive, two negative). Half of `P` sits outside `Q` (`63.8–67.9 ms` for RoPE, `autocast` entry, rotation and cast), making `(S-W)-(P-Q)` negative in all six C runs (`-4.320` to `-2.665 ms`, median `-3.183 ms`). Arming is tiny (`0.295 ms` median B, `0.424 ms` C), and exact untagged totals `912` (`16×57`, B) and `1,296` (`16×81`, C) confirm `DISABLE` resets per step (`15` extra untagged lines in `select` vs `9` in `qk`). `T` variation (`-17.233` to `+35.863 ms` `B-A`, `-17.383` to `+41.748 ms` `C-B`, a `30–40 ms` Blocks 5–6 drop and slow step 56 in Block 4 C) dwarfs arming and the `2–3 ms` median gap.

**Guards, failure handling and hardware return.** Gates G and H matched all 12 layer digests over `2,520` visits (`2,508` extensions) with switches at steps `71` and `209`, `cutoff.json` passed and all 20 boundary outputs match WP-0074 `output-5.json` (`4ffd9cbf...`). All bounds cleared (`16.75 s` startup, `239.12 s` suite, `6.97 GiB` peak reserved, `117` samples at `7,418 MiB` peak owned, zero foreign compute, `15.82 GiB` min free disk, `2.29 MiB` peak directory). `terminal.json` and `return.json` (`2026-12-22T11:11:15Z`) confirm clean exit, zero compute jobs, absent processes, inactive service and lock return.

## Limitations and next question

No blockers exist. Optional notes for `/004` are minor. `summary.json` omits block/pair labels for `R_B`, `R_C`, `E` and `D` though raw arrays remain. Host spans cannot separate GPU work or constant shared B/C bias, and `P` includes `autocast` entry while exit sits outside both. An early `page_worker.py` load failure would mask its cause in `finally`, unused here. Hardware return and `--torch-cpu` parity rely on chair receipts.

Skip further hook-ranking here. An advisory next question (no release) is an isolated whole-request timing and GPU parity test of skipping `_entmax15`'s second sort (including signed zeros) or testing the `P-Q` remainder directly.

## Supplied readings, local checks and gaps

Supplied readings covered `START_HERE.md`, `AGENTS.md`, `CURRENT.md`, `INDEX.md` WP-0076 rows, guide/template, `assignment.md`, `plan.md`, `README.md`, `release.json`, `/001`, `series.py`, `clocks.py` and `report.py`. Locally I ran `date -u`, `git status --short --branch` (clean), `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0076/check.py` (PASS) and `python3 -I -B docs/research/WP-0076/report.py` (inventory and `summary.json` matched), all exit `0`. I also read `/002`, `check.py`, `page_worker.py`, `page_lease.py`, `inputs.py`, `checks.json`, `summary.json`, `source-review.json`, `rasters.json`, WP-0074 `comparison.py`, WP-0075 `findings.md`/`007`, `hf-modeling_deepseekv2.py.txt` anchors and raw evidence (`opening`, `terminal`, `return`, `observations`, `cutoff`, `loaded`, `verified`, `platform`, `start-0/20`, `time-12/13/14/20`, `valid-1/2/20`, `trace-1/2/3/4/13/20`). No writes, delegation, Torch, hardware, model calls or denials occurred.
