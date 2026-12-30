# WP-0121 / 002: Independent mathematical and result review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0121/002_2026-12-30_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` WP-0121 row 002
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini 4 Neon, requested `gemini-4-neon-xhigh` and `xhigh`, metered settings not exposed
- Execution environment: Antigravity CLI, conversation `eb2b1e85-df72-47e1-ab6b-5579eacc11b2`, session recorded by chair
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T01:50:06Z
- Repository / branch: jackgumpe/eledgercare · review/wp-0121-math · w121-gemini
- Base and inspected revision: `6d34aa288f3454c234b375c09493c19d9909c1f6`
- Related reports: `WP-0121 / 001`, `WP-0120 / 007`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**ACCEPT** for the narrow findings in `docs/research/WP-0121/findings.md`. No mathematical, scoring, or release blocker was found. No implementation, inference, or deployment release is granted.

## Mathematical reconstruction

Fable's retry (`F`) saved both wide targets (`aligned`, `moved`). At position 196 (`blocked={223}`), stage 0 picked newline 201 (ranks 21, 2) and alarmed at 197 on unforced `<BLOCK>` (128828), discarding 1 prefill and 197 decode forwards each (2 prefills, 394 total). Stage 1 matched the 196-ID prefix and exact fork raw and masked vectors, picked 262 (ranks 44, 12, witness `1,999,999]<FORK>`), and emitted 10925 (`172`) and 18862 (`319`) cleanly.

Under `y(t)=round(1224*t/999,3)`, aligned `y(172)=210.739` pt vs `212.4` pt gives `-1.661` pt (table `-1.66`), moved `y(319)=390.847` pt vs `392.4` pt gives `-1.553` pt (table `-1.55`), both inside 8 pt with a `180.108`-pt shift for 180 pt printed.

Strict scoring zeroes failed pages. `F` and `H` matched in final IDs and raw bytes on all four windows (`82/84` orders, `11/12` pages, `186/192` lines, `4,029` kept decode forwards), beating archived `B` (`78/84`, `9/12`, `174/192`) on both wide targets while matching `B` on `prior` (rank-9 unknown 227, native 343, page 5 lost, `4/6`) and `w62` (262 at 864, `66/66`). Fresh `A` led (`84/84`, `12/12`, `192/192`, `4,021` forwards, zero extra work), matching its archive and differing from `F`/`H` on all four windows (aligned `171` vs `172`). `F` added `394/4029` (`9.78%`, reported `9.8%`) decode forwards and 2 prefills (6 vs 4) over `H`, measuring model work only.

## Cross-check and verification

`cross121.py` uses only the standard library without live policy or scorer imports. Across all 28 recorded events, it independently reproduced prefix hashes, raw float32 vectors, 35-gram repeat bans, page masks, ranks, choices, issued masks, and fork-vector equality, matching `cross.txt`. Because `cross121.py` and `recount121.py` read one frozen archive from one live run, agreement verifies arithmetic consistency rather than independent inference. `cross121.py` checks only recorded events via pinned `pieces.json`, while omission scans, custody, pairing, and grading come from `recount121.py` and `claims121.py`. Live tokenizer, cleanup, and GPU checks were chair-verified.

Beyond supplied dispatch files, I inspected `options121_test.py`, `state121.py`, `state.md`, `check121.py`, both manifests, `cross.txt`, `001`, `worker121.py`, `lease121.py`, `cpu121.py`, prior WP-0015/0114/0115/0118/0119/0120 sources, and small metadata JSONs, avoiding large raw JSONs. All 11 exact commands passed (`date -u`, clean `git status --short --branch`, `git rev-parse HEAD`, offline and replay `sha256sum`, `options121_test.py` 8 tests, `state121.py`, `check121.py`, `recount121.py`, `cross121.py`, `claims121.py`), matching `results.txt`, `cross.txt`, and archived `B` (`78, 174, 9`).

## Limits, next test, and handoff

Optional limits, not blockers. No live useful newline favoring `F` over `H` or double-alarm fallback occurred (only constructed in `state121.py`). Four synthetic windows sharing pages across `aligned`/`moved` with `66/84` orders from `w62` support no accuracy or speedup claim. Optionally clarify "the two policies" in `findings.md` as `A` vs `F`/`H` (later edge deltas were unchecked).

Smallest next test matches `findings.md`. On `prior`, compare unchanged `B`, the separate byte proof alone, and that proof with `H` and `F` against `A`, plus a real useful-newline test separating `F` from `H`.

Zero denials occurred, no files changed, and no model, tokenizer, raster, or device checks ran. `eld-coordinator` publishes verbatim on `review/wp-0121-math`, receipt pending.
