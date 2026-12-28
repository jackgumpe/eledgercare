# WP-0107 / 007: Independent outcome recheck resolving /005

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0107/007_2026-12-28_review_eld-math-reviewer.md`
- Category: review (`INDEX.md` WP-0107 / 007)
- Author / agent ID: eld-math-reviewer (independent, authored no WP-0107 code or evidence)
- Route: Gemini 4 Neon via Antigravity CLI, xhigh requested only, effective effort not exposed
- Session: `87b46044-1ecd-4bea-8328-47c5ef3dea63` (auto-assigned, chair-recorded on return)
- Timestamp: 2026-12-28T10:27:51Z
- Branch: `jackgumpe/eledgercare`, `review/wp-0107-outcomes`
- Revision: `d35d59ba1f2244f5ef9098830d226db0b8a516e0` clean (base `4942dbbc5b189ce42ed71dc2a1fa616c2dd10bf9`, study `214f4b613b405db976d5465715a705ad9a50464f`)
- Related: `WP-0107/005` (`b98f5ad7125a776ffa94e72ab0e3813d166211df`), `WP-0107/004` (`dddc4e8d1bdc9c492b06f6502cd02ca1adbfe2d1`)
- Status / next owner: accepted, verbatim chair publication pending, next owner `eld-coordinator`

## Disposition

**Accepted, resolving `WP-0107 / 005`.** Restoring `docs/research/WP-0101/oracle.py` cleared the only release blocker. No corrections are required.

## Reconstruction from raw records

- **Custody, diagnostics, and audit.** `recount107.py` reproduced `summary.json` across every field and verified `findings.md`. Custody bounds, retirement, warm-up pins, 412,968,960 address words (0 bad, 45 checks), 2,070 natural rounds (3,469 rows, 1,951 grid-bad), 16 forced cases (1,413 total pairs), crossed counts (`1,516 + 1,009 - 753 = 1,772`, end-to-end `1,767`), seven-stage equivalence, six invalid-route rejections, and complement-copy checks all passed, keeping all three arms eligible.
- **Timing and resource costs.** `recount107.py` and `crosscheck.py` verified 8-block reversed order, per-round denominators (`100`, `571`, `73`, `1,326` changing and `32` repeated), and all paired decisions. Changing-input medians rank packed, direct, gather across all four populations, narrowest on `w09-1` packed versus direct (`15.16` vs `15.01` µs/round span). Joint beats split for packed and direct while gather remains unresolved. Isolated Torch peaks match `478.445`, `478.444`, `58.444` MiB (`500`, `500`, `80` MiB reserved), `0` bank bytes for direct (`440,401,920` saved), return to `6,837,998,592` bytes, and `7,666.0` MiB max reserved.
- **Predictions and mutations.** All 384 natural (122 `w09`, 119 `w02` rounds) and 32 forced (16 rounds) saved word predictions matched measured words. All 12 `negative.py` mutations tripped expected errors.

## Verification and limits

- **Executed checks.** Standalone `date -u`, `git status --short --branch`, `git rev-parse HEAD`, and `python3 -I -B` on `docs/research/WP-0107/recount107.py`, `docs/coordination/WP-0107/negative.py`, and `docs/coordination/WP-0107/crosscheck.py` exited 0 at `d35d59ba1f2244f5ef9098830d226db0b8a516e0`. Beyond supplied readings, local read-only reads inspected `summary.json`, `oracle.py`, `judgment.py`, `protocol105.py`, `release.json`, and `source-review.json`. Zero denials, writes, raw JSON reads, or GPU/model calls occurred.
- **Non-blocking limitations.** Offline review cannot recompute the 416 dot-product predictions without live weights. Address sweeps cover 12 of 64 experts, non-Torch driver pools are excluded, direct timing kept the bank resident, and setup timings matched but are single fixed-order passes.
