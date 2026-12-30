# WP-0127 / 002: Independent outcome review of the immediate-spacing register study

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0127/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation: `INDEX.md`, WP-0127 row 002
- Category: review
- Author / agent ID: eld-math-reviewer
- Requested route: gemini-4-neon-xhigh, effort xhigh, Antigravity CLI
- Actual route: Gemini Neon, effort not attested, session `5ff941b7-4289-4e4c-ba12-b5024e6d71b5` (recorded by chair)
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-30T19:31:06Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0127-math`
- Inspected base: `e2d904461f5ab6892170935c842cdbcb97647d69`
- Related reports: `WP-0127 / 001` (`41bead0f941be01797b50022b3c1c64f7cd03733`), `/004` and `/005` sources inspected directly
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted for this frozen synthetic study only.** No release blocker found and no correction required to `docs/research/WP-0127/findings.md` or frozen evidence. Offline checks reproduced `summary.json` and `origins.json` exactly. WP-0128 `README.md` sits on a separate design branch outside this review.

## Findings

- **Gates and scope of I.** Dense passed 12/12 pages, 264/264 orders, 552/552 lines, 16/16 duplicate occurrences and byte-exact `w02`, with normal stops and no repeats or loops. Full passed 192/192 ordered owned pages, 444/444 page-bound orders (30/30 repeats), zero word edits across 9,680 words and zero loops across 64 windows (61 unchanged from WP-0113). Across 260 windows, replay confirmed 35 events (cap 160), zero on 60 windows and unchanged ID 17508 on `w02` (236). Only `w23` (447, rank 27, 14 to 262) used I's `horizontal_survivor` override. `w42` (656, rank 6) and `w62` (864, rank 2) chose 262 under first-mode (`legal_survivor`).
- **Equality, clocks and memory.** All four full passes matched across 64 windows and joined digest `90ee15e461b34d66e89461a775233cc52dfd044e60ac6d784b92668dc4c29615` (24,547 tokens/pass, 73,641 non-reference positions), dense outputs and all 35 observed pre-guard score digests. Stock ran 1,286.211 and 1,288.847 s (mean 1,287.529 s, spread 2.636 s) vs Eleven 860.291 and 860.044 s (mean 860.167 s, spread 0.246 s). Mean paired saving 427.362 s (425.920, 428.803 s) exceeds 2.636 s for 33.19% reduction (ratio 1.497), meeting the predeclared descriptive faster rule (dense 587.338 vs 388.602 s, rank-61 143.569 vs 96.676 s). Peak Torch reserve hit 7,122 MiB Stock (5,166 MiB under 12 GiB) and 11,824 MiB Eleven (464 MiB under cap, 4,620 MiB banks), with 7,484 and 12,186 MiB process peaks.
- **Stops, retirement and origins.** All 282 slots completed without retries in 5,465.8 s monotonic (within 9,600 s suite and 10,200 s lease), including 22 admissions and 11 layer audits (2,208,588,800 words, zero mismatches). Receipts confirm inactive service, absent worker PID 60857 (exit 0), zero compute jobs, returned lock, intact weights and compliant disk and log bounds. Post-hoc `origins.py` places all 1,116 starts inside 828 boxes, with 101/756 paired boxes shifting on pages 68, 69, 125, 126, 185 and 186 (median 1.225 pt, max 2.378 pt) and 72 recovered boxes (pages 67, 124, 184) unpaired. `findings.md` reflects these bounds honestly.

## Verification

Beyond supplied dispatch readings, I directly inspected supporting WP-0127, WP-0113, WP-0115 and WP-0124 scripts and memos, `/001`, `release.json`, `source-review.json`, `summary.json`, `origins.json` and small `evidence/` receipts. At `e2d904461f5ab6892170935c842cdbcb97647d69` I ran all 11 authorized standalone commands with zero denials and no model, tokenizer or device calls. `date -u`, `git status --short --branch` and `git rev-parse HEAD` confirmed UTC and clean pin. `offline-inputs.sha256`, `spacing127_test.py` (7/7), `grade127_test.py` (8/8) and `check127.py` passed. `recount127.py | sha256sum` matched `summary.json` (`cbe1b6df945d7d7a00218ed5f82547bebc7e7a58b07da6c502ea66c02298a452`) and `origins.py | sha256sum` matched `origins.json` (`1b70df16190b6b4dedcb28f9f291324852ecc450f28730ab2188533eb91222cb`).

## Optional limitations and gaps

None blocks accepting this synthetic study.

1. Offline `recount127.py` skips tokenizer piece checks, trusting recorded tables. Installed tokenizer replay and post-run environment checks remain chair obligations for `/003`. Large raw score files stayed unopened, so `w23` first-mode ID 201 rests on `horizontal_survivor` and narrative.
2. Only `w23` needed I over first-mode, and no window tested two malformed headers.
3. Line-start containment cannot exclude glyph clipping on shifted or recovered boxes.
4. Two mirrored passes on one synthetic register establish a descriptive speedup only, without a population interval, isolated I overhead or general OCR proof.

## Handoff

`eld-coordinator` may publish this verbatim on `review/wp-0127-math` and finish `/003` with installed tokenizer replay and post-run checks. No corrections needed.
