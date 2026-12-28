# WP-0111 / 005 · Mathematical and outcome review of the eleven-layer study

- Report path `docs/agent-reports/eld-math-reviewer/WP-0111/005_2026-12-28_review_eld-math-reviewer.md`
- Reservation `INDEX.md` WP-0111 row `005` · Category `review` · Author `eld-math-reviewer`
- Requested Gemini 4 Neon at xhigh via Antigravity CLI. Runtime reported Gemini Neon with xhigh selection, applied effort not metered.
- Session `a0c61bed-7200-4f29-8dfc-70b2b1cdecfc` (chair records on return) · Timestamp `2026-12-28T20:37:59Z`
- `jackgumpe/eledgercare` · `review/wp-0111-outcomes` · worktree `w111-gemini`
- Base and inspected revision `49ee6ac32205ae1269a1d784d264d49c96736121` (source `7d6a770aa8ea76e2b85cf52a6cd6bc603eac2515`, release `2f554fc5f6b89f219a23e09015b3079edb850e66`, evidence `b3095ac7174fe98c733603bb0e2c700f7df8609a`, reconstruction `8f77006dfc6c2fbf4fb321791722ff1ffa3731c0`)
- Related WP-0111 / 001–004 · Status `accepted` · Next owner `eld-coordinator` · Published by `eld-coordinator`, receipt pending

## Disposition

**Accepted at `49ee6ac32205ae1269a1d784d264d49c96736121`.** No mathematical error, accounting gap or release blocker was found, and no correction is needed. This accepts the offline outcomes only and releases no GPU run or product change.

## Readings and checks

Dispatch embedded the routing files, `plan.md`, `findings.md`, `protocol111.py`, `clocks111.py`, `document111.py`, `qualify111.py`, `recount111.py` and `crosscheck.py`. In `w111-gemini` I read `banks111.py`, `observe111.py`, `precheck111.py`, `negative.py`, `page_lease.py`, `page_worker.py`, `challenge105.py`, `experiment110.py`, `protocol110.py`, `fixtures.py`, `protocol105.py`, `004`, `release.json`, `source-review.json` and compact custody JSONs. All seven permitted commands exited 0 with no denials.

| Command | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | `2026-12-28T20:37:59Z`, clean at `49ee6ac32205ae1269a1d784d264d49c96736121` |
| `python3 -I -B docs/research/WP-0111/precheck111.py` | Passed 118 slots, PTX, probes, stores, witnesses, bank guards, stock outputs |
| `python3 -I -B docs/research/WP-0111/recount111.py` | Passed custody, routes, diagnostics, 11-layer audit, 6 passes, clocks |
| `python3 -I -B docs/coordination/WP-0111/negative.py` | Rejected 14 in-memory corruptions, archives untouched |
| `python3 -I -B docs/coordination/WP-0111/crosscheck.py` | Reconstructed 38,489 checks, 2,208,588,800 words, 96 windows, 6 joins, 57 decisions |

## Findings

- **Identity and controls.** Per layer, 2,070 natural rounds (3,469 rows), 16 forced rounds (30 rows) and 1,413 split pairs (2,826 repeated rows) gave 38,489 seven-stage comparisons across 11 layers (`2,208,588,800` BF16 words at `31,744` per row) with zero differences, 416 matched layer-1 witnesses and 66 rejected invalid routes with exact six-stage recovery. All 96 windows and 6 joins matched WP-0086 stock bytes (`3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396`, 6,105 tokens per pass, 134,310 expert calls, 293,040 router calls).
- **Clocks and arithmetic.** All 118 slots and 96 windows nested monotonically inside the `2,258.92 s` series, with packing and capture (`124.8`, `131.9 ms`) inside document time before `w01` and `1.314 s` outside windows for Eleven. Every `findings.md` figure matches unrounded nanosecond math, and all 57 comparisons passed as `faster`. Eleven averaged `231.715 s` (`4.827 s/page`, `12.43 ppm`), saving `56.120 s` (`19.50%`, `1.242×`) over Router (`287.835 s`) and `93.354 s` (`28.72%`, `1.403×`) over Stock (`325.068 s`), across dense `w02` (`18.74%`) and the other 15 windows (`20.33%`). Pass drift was non-monotonic (Stock sped up `7.981 s`, Router slowed `12.639 s`), yet worst-case cross-block pairing still favors Eleven by `49.003 s`.
- **Memory.** Packing 33 tensors (`2,112` matrices) added exactly `4,620 MiB`, peaking at `11,460 MiB` reserved in qualification and `11,824 MiB` reserved (`11,624.6 MiB` live) in documents, leaving `464 MiB` under `12,288 MiB`, with `0 B` live delta after cleanup.

## Non-blocking limits

1. **Pass-specific scope.** Agreement on visited routes and this 48-page register does not prove identity on unseen pages. Two preloaded passes remain descriptive without confidence intervals or generalization to new layouts, cold start or concurrency.
2. **Memory margin.** Only `464 MiB` allocator headroom remained at three-page requests, and the `12,186 MiB` process peak reflects 2 s polling.
3. **Offline bounds.** Archived WP-0105 hashes and 416 witnesses cover layer 1 only, while layers 2–11 rely on live native checks and stock reproduction. No GPU run, compiler rebuild or WP-0086 scoring rerun was performed.

## Handoff

No corrections needed. Next owner `eld-coordinator` may record acceptance at `49ee6ac32205ae1269a1d784d264d49c96736121` and publish on `review/wp-0111-outcomes`.
