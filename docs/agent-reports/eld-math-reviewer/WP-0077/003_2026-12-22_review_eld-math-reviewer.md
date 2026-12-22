# WP-0077 / 003 · Independent evidence reconstruction

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0077/003_2026-12-22_review_eld-math-reviewer.md` · category review · INDEX WP-0077 / 003
- **Author** eld-math-reviewer · requested `gemini-4-neon-xhigh` effort `xhigh` via Antigravity CLI (exposed Gemini Neon, session `bad1999c-f1cb-48e0-8f93-930116cc0e1d`, chair records session on return, effort requested only)
- **UTC** 2026-12-22T15:31:28Z · jackgumpe/eledgercare · `review/wp-0077-replay` · w077-gemini
- **Revisions** base `8f3b28898967a3b78984a75d35055413a27eb634` · inspected `9eab87c565db3cd2f32dc4b71705b762cc6bf1ec` · source `8b2e3ccdfa93362bcc4cad9a63f6aa822b059b4b` · release `8b9106ef072f011cfc082c425aa99b2f6d64e330`
- **Reviewed** WP-0077 / 001, WP-0077 / 002 · **status** accepted · **next owner** eld-coordinator

## Summary

Independent review with no prior design or coding role. **Disposition is accepted with zero release blockers and no corrections needed.** Both isolated replay and complete three-page requests pass every prespecified saving gate. The local pass confirms WP-0077 / 001 while the request pass falsifies its unresolved-request prediction. Neither phase is unresolved, unrun, or consistent with equal runtime.

## Supplied versus performed

Dispatch embedded routing files, plan, assignment, README, report 001, `release.json`, and core scripts. At clean `9eab87c565db3cd2f32dc4b71705b762cc6bf1ec`, with no writes, GPU runs, or `--torch-cpu`, I executed `date -u` (`2026-12-22T15:31:28Z`), `git status --short --branch` (clean `review/wp-0077-replay`), `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0077/check.py` (exit 0, `PASS. Selection, private sort paths, inputs, masks, replay, both timing rules and deadlines.`), and `python3 -I -B docs/research/WP-0077/report.py` (exit 0, verified all 176 hashes in `checks.json` and reproduced `summary.json`). I directly read WP-0077 scripts, WP-0074 `reuse.py`, HF router sources, report 002, coordination JSON, and raw evidence (`opening`, `terminal`, `return`, `loaded`, `verified`, `platform`, `fixtures`, `cutoff`, `replay`, `observations`, `trace-1..4`, `time-1..18`, `sequence-0..5,24,25`).

## Verification and arithmetic

**Comparator, parity, and exclusions.** Both arms keep WP-0071 full-refresh reuse, stock prefill, matching autograd wrappers, and fresh request state, changing only `_entmax_threshold_and_support` line 773 to `Xsrt = X` in private decode scope. GPU fixtures passed 200 routes, 15 rows, and 15 cutoff cases (`zero_sort_changes` 1 of 2 under CUDA sort with byte-identical thresholds and priors). Excluded diagnostics G and H matched byte-for-byte over 2,520 visits (210 tokens by 12 layers, 5 stages, markers 0, 71, 209, archived output `4ffd9cbf...`, zero permutations 0 and 0). Line 354 captured full top-16 indices before 16-to-12 truncation. Input `7a58ab62...` and prior `41958bb7...` hashes link G, H, `replay.json`, and all 26 replay sequences. Warm-up slot 0, G, H, and replay sequences 0–1 stayed excluded, with no stage probes in timed slots 3–18.

- **Local replay (12 pairs, 2,520 rows).** Exact arithmetic on raw `sequence-2..5` gives Block 1 savings 803,997,425 minus 681,173,543 (122,823,882 ns AB) and 835,722,906 minus 730,547,934 (105,174,972 ns BA), yielding `q1` 113,999,427.0 ns and `r1` 8,824,455.0 ns. All 12 pairs win (6/6 each order), min `q` 94.74 ms, `m` 114.82 ms (14.38% median pair saving), `V` 9.41 ms, `O` 5.14 ms, and hurdle 18.82 ms (6.10x). **Local disposition is pass (faster).**
- **Complete requests (8 pairs).** Raw `time-3..6` give Block 1 savings 10,045,400,949 minus 9,741,027,941 (304,373,008 ns AB) and 9,879,886,342 minus 9,771,928,146 (107,958,196 ns BA), yielding `q1` 206,165,602.0 ns and `r1` 98,207,406.0 ns. All 8 pairs win (4/4 each order), min `q` 94.60 ms, `m` 117.58 ms (1.19% of median A 9,892.20 ms), `V` 11.84 ms, `O` 33.28 ms, and hurdle 66.56 ms (1.77x). Every B slot (9,741–9,804 ms) beat every A slot (9,841–10,045 ms), mostly in decode `post_first_ns`. **Request disposition is pass (faster).**

**Order sensitivity, stopping, and return.** Request `r` alternated sign (`+98.21`, `-50.41`, `+16.16`, `-9.74` ms) from slower post-replay Slot 3 and decaying first-pair gains rather than linear drift. Dropping Block 1 still passes (`m` 116.89 ms versus hurdle 32.31 ms). Conditional stopping holds in code and `check.py`, while the local pass properly opened slots 3–18. Over 230.36 s all limits held (7,418 MiB VRAM, 6.97 GiB reserved under 12 GiB, 17.40 GiB free disk, 1.95 MiB run dir, 20,310-byte log, unchanged weights and platform), and `return.json` confirms clean service, worker, GPU, and lock return.

## Optional limitations (not blockers)

- One synthetic three-page input, one RTX 5070 Ti CUDA 13.0 host, and WP-0071 reuse, without confidence bounds or production promotion.
- Replay saving (~45.6 µs per call) includes Python loop and autograd dispatch, not pure kernel time.
- Unsorted inputs break the identity. Host `systemd` flags, private `cmp` logs, and `--torch-cpu` were not re-run. Cross-document regression or an unordered caller would alter deployment value.

## Handoff

No corrections needed. Next owner eld-coordinator for verbatim publication on `review/wp-0077-replay`, remote receipt check, and final disposition to Jack. Publication receipt is pending.
