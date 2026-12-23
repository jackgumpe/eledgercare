# WP-0084 / 003 · Independent reconstruction of CPU guard replay

- Report path · `docs/agent-reports/eld-math-reviewer/WP-0084/003_2026-12-23_review_eld-math-reviewer.md`
- Reservation · `INDEX.md` WP-0084 / 003 · category `review` · author `eld-math-reviewer` (independent non-author)
- UTC · `2026-12-23T20:13:45Z` (`date -u`)
- Route · requested `gemini-4-neon-xhigh` effort `xhigh` via Antigravity CLI, exposed setting Gemini Neon (extra high effort), backend and effort unverified locally, conversation `ce5a591e-75b7-4cf6-91fa-6e86b0b74004` (session recorded by chair)
- Checkout · `jackgumpe/eledgercare` · `review/wp-0084-replay` in `/dev/shm/eld-wp0084-01a2949b/w084-gemini` (clean)
- Revisions · base `9681f92a7e8c1a678cb6103f3e897e0f7ceb80dc`, inspected candidate and evidence `dad66336656ce2b9a2f557f982eaf8ae8a06b979`, `timing.jsonl` SHA-256 `9712e79ff08f4a62e0bcb34db843383ed3cf29316475e875fcb5b638d933e06b`
- Reviewed · WP-0084 / 001, `docs/research/WP-0084/{README.md,guard.py,series.py,report.py,check.py,timing.jsonl}`, `docs/coordination/WP-0084/summary.json`
- Disposition · `accepted` (reject CPU helper for priority five, zero release blockers, no required corrections) · next owner `eld-coordinator` (verbatim publication on `review/wp-0084-replay`, receipt pending)

## Supplied readings and performed checks

Dispatch supplied routing, assignment, plan, WP-0084 / 001, `README.md`, the four scripts, and `summary.json`. Independently, I read all 145 lines of `timing.jsonl`, `_uocr_no_repeat_ngram` and the decode loop in `research/astra/sources/hf-modeling_unlimitedocr.py.txt`, `workers/local_ocr/local_ocr/protocol.py`, `docs/research/WP-0074/evidence/{output-3.json,output-5.json}`, and `docs/research/WP-0081/scale-checkpoint.md`, and executed five exact commands at `dad66336656ce2b9a2f557f982eaf8ae8a06b979`.

- `date -u` returned `Wed Dec 23 20:13:45 UTC 2026`. `git status --short --branch` showed clean `review/wp-0084-replay`, and `git rev-parse HEAD` returned `dad66336656ce2b9a2f557f982eaf8ae8a06b979`.
- `python3 -I -B docs/research/WP-0084/check.py` exited 0 (`13824 short prefix checks, 3 full streams x 4 modes, expiry, parity failures, cleanup and replay passed`).
- `python3 -I -B docs/research/WP-0084/report.py` exited 0, verifying all four pinned input digests, 144 slots, output seals, monotonic non-adjustable clock bounds, `timing.jsonl` SHA-256, and exact match to `summary.json`.

No model, GPU, network, timing rerun, or writes occurred. Opus reviews source separately on its own branch, so this disposition rests on the committed records and offline checks alone.

## Induction, profile, and counterexamples

`protocol.py` pins K=35, empty whitelist, and W=128 (one page) or W=1,024 (multi-page), matching `output-3.json` (222 IDs, 223 calls, 0 bans) and `output-5.json` (210 IDs, 211 calls, 0 bans). For W≥K≥2 and empty whitelist, native scanning checks starts I(t)=[max(0,t−W), t−K]. Advancing t−1 to t expires only t−W−1 for t>W (when `len(fifo)==W−K+1`) and appends only t−K for t≥K, preserving exact positive successor counts in `Rolling` by induction.

Algebraic checks confirm the constructed fixtures. The 60-chunk stress stream (2,100 tokens) has nonempty bans only at t=35m+34 (m=1..59, count 59), `{8,9}` at t=104, peak floor(990/35)=28, sum 406+868=1,274, and zero banned inputs. The 129-token boundary fixture switches `{8}` at t=128 to `{7}` at t=129. Native visits match WP-0084 / 001 (13,301, 15,576, and 1,555,785).

## Raw timing cross-check

Recomputing all 12 Williams-balanced rows per stream (4 orders, 3 rotated blocks) directly from `timing.jsonl` reproduces `summary.json` to the nanosecond. Medians are in µs and wins count strictly positive rows of 12.

| Stream (pushes) | S / I / H / Q median (µs) | IH median (wins) | IQ median (wins) | QI block sums (ms) | Wall IH |
| --- | --- | --- | --- | --- | --- |
| Order (188) | 5,804.9 / 259.8 / 3,398.5 / 726.5 | -3,135.9 (0/12) | -465.3 (0/12) | 1.876, 1.704, 1.889 | 0/12 |
| Inspection (176) | 6,829.1 / 225.5 / 3,157.5 / 703.5 | -2,932.7 (0/12) | -476.6 (0/12) | 1.451, 2.003, 1.838 | 0/12 |
| Stress (2,066) | 490,946.9 / 2,504.4 / 34,202.7 / 5,077.0 | -31,663.0 (0/12) | -2,464.4 (0/12) | 10.193, 9.629, 11.003 | 0/12 |

`I` beats `H` and wait-excluded `Q` on all 36 paired runs, with all nine `HI` and `QI` block sums positive and 0/12 `H` wins in wall time. Without thread lifecycle, `Q` `prep+collect` exceeds paired `I` on all 36 rows (minimum stress margin +783.3 µs). Without receive cost, `Q` `setup+prep+reset` exceeds paired `I` on all 24 archive rows (minimum +73.9 µs order, +64.9 µs inspection).

## Limits, scale boundary, and disposition

There are no release blockers and no required corrections. Four optional limitations remain within scope. Replay tests one CPython 3.12.10 thread under the GIL (`switch_s=0.005`), empty whitelist, and CPU decisions without GPU masking or live contention. Mode `Q` rechecks `Event.wait` inside `receive`, yet the zero-receive check preserves the archive verdict. Fixture `[7]*129` expires and re-inserts `(7^34,7)`, so a set erase-then-insert bug needs a non-re-inserting duplicate like `[7]*36+[8]*59+[7]*34`, though `check.py` already catches that class at `(k=3,w=5)` via `1,2,1,2,1,2`. Offline `SI` savings (5.55, 6.63, and 488.44 ms) and synthetic stress establish no live page speedups.

Keep both the rejected CPU helper and unvalidated rolling-guard changes out of the WP-0081 scale checkpoint so the retained Linux combination stays cleanly comparable to stock. Disposition is **accepted**.
