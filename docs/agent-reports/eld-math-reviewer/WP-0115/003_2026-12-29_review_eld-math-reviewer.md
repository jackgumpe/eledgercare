# WP-0115 / 003 Independent score and math reconstruction

- Path `docs/agent-reports/eld-math-reviewer/WP-0115/003_2026-12-29_review_eld-math-reviewer.md`, `INDEX.md` WP-0115/003, category `review`, author `eld-math-reviewer` (independent of WP-0115 code, records, memos)
- Requested `gemini-4-neon-xhigh` (`xhigh`) via Antigravity CLI, Gemini Neon (XHigh), session `dd65a5e6-e358-4f93-8519-e71ddafdcd95` (chair records receipt), applied effort unexposed
- UTC `2026-12-29T18:44:16Z`, `jackgumpe/eledgercare`, branch `review/wp-0115-outcomes`, base `a23e137d42f59a78448e4d2a8f3dce91f044383a`, verbatim by `eld-coordinator`, receipt pending
- Status `accepted`, next owner `eld-coordinator`

## Disposition and gate

**Accepted for the negative outcome evidence and bounded diagnostic scope at `a23e137d42f59a78448e4d2a8f3dce91f044383a`.** No live release, policy, design comparison, model or hardware run is authorized.

**Primary gate failed.** `endpoint.py` matched `recovery.json` and `endpoint.txt` (`recovered` false, byte-exact `w02`, 2,881 IDs). Exempting space 223 restored pages 67, 124 and 184 (pages 9/12 to 11/12, ordered lines 414/552 to 506/552, orders 198/264 to 242/264, zero extras, duplicates 10/16 to 15/16 across eight pairs). Page 186 regressed on `text[56,, 107, 624, 140]`, withholding 22 orders including repeated Order 701. No loops triggered and 11 accepted pages kept 24 strictly increasing non-overlapping boxes.

## Measurements, masks and causality

`recount115.py` and `crosscheck.py` verified custody, `/008`, warm-up, 11,545 IDs, four stops and 21 binary32 vectors across seven instrumented decisions. Pre-guard vectors at `w02` 236, `w23` 447, `w42` 656 and `w62` 864 matched WP-0114 bytes. Treated windows exempted 223 once (EOS 1 masked), picking space by 36.3125, 34.9375 and 24.875 logits. Restored bans at 448, 657 and 865 removed prior tops 434, 638 and 842, yet 475, 679 and 883 already led page-only by 19.0, 21.25 and 28.1875 logits.

`pairs.py` replayed the native guard over 11,566 Stock and 11,549 candidate calls (four Stock, nine candidate pre-exemption collisions), confirming two uninstrumented cross-page matches. Page 69 (`w23` 1996 vs 1912, Order 466, 26 payload IDs, left `57/57`) barred top 964 while 107 won. Page 186 (`w62` 1995 vs 1909, Order 701, 27 payload IDs, left `56/56`) barred 223 while comma 14 emitted. Flipping 1907 from 56 to 58 cleared that mask offline.

`hf-modeling_unlimitedocr.py.txt` confirms three markers and `page_len` 70 below 20,000 at `w62` 1995, leaving the page rule inactive. Divergence at 864 prevents using Stock 2003 scores at 1995. Under finite logits and first-index argmax (14 below 223), unmasking 223 switches the winner iff $s_{223}>s_{14}$ while both regimes emit comma 14 with identical post-mask vectors. Replaying `w62` with the 864 exemption through 1994 and logging raw 1995 logits is the smallest discriminator, testing local switching only, not recovery.

## Geometry, discrepancy and checks

`geometry.py` matched `geometry.json`. Eight paired pages (192 boxes) exclude pages 67, 124, 184 and 186. Control pages 4–6 kept 72/72 unchanged. Five later pages shifted 116/120 boxes (24, 23, 24, 24, 21), median 1.225 pt (one vertical step `1224/999`, also the 192-box median), max 3.171 pt (page 69, four horizontal steps `792/999`). Page 125 `title<LEVEL2>` became `title<LEVEL1>`, stripped by `headings.py`. Baseline starts stayed inside accepted boxes (414/414 archive vs 506/506 candidate, unequal denominators), proving no glyph coverage.

**Non-blocking discrepancy.** `docs/research/WP-0115/findings.md` links to missing `docs/coordination/WP-0115/verification.md`. Minimal correction adds it or links `/004` before closeout.

**Checks and limits.** Dispatch supplied routing, plans, scripts, summaries and memos. I read native guards/decoder, `tap115.py`, tests, `headings.py`, `fixture113.py`, `formats.py`, custody JSONs and `/001`, `/002`, `/005`–`/008`, and ran all 12 permitted commands (`date -u`, clean status, `HEAD`, `offline-inputs.sha256`, `pairs.py`, `endpoint.py`, `geometry.py`, `recount115.py`, `crosscheck.py`, `negative.py` 42/42, `check115.py` 6/6, `recovery115_test.py` 9/9) with zero denials, writes, model or device calls. Unexecuted memo snippets and large JSONs leave rejected-page payloads (288/288), 268/480 edges, 2.018 pt inset, 956 vs 99 and `k=35` author-verified in `/005`–`/007`. `causality.md` omits `max(0,j-1024)` (exact at 1995/2003), `offline-inputs.sha256` pins pre-WP-0115 inputs, and twelve synthetic pages do not generalize.
