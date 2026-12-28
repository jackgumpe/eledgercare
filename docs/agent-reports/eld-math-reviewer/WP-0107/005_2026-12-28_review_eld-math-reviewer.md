# WP-0107 / 005: Independent mathematical and evidence review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0107/005_2026-12-28_review_eld-math-reviewer.md`
- Category: review (reserved in `INDEX.md` WP-0107 / 005)
- Author / agent ID: eld-math-reviewer (independent, authored no WP-0107 source or evidence)
- Route / effort: Gemini 4 Neon via Antigravity CLI, xhigh requested only, effective effort not exposed
- Session: `63b1e00a-4ef9-4b0f-9b31-f74224b6a976` (auto-assigned, recorded by chair)
- Timestamp: 2026-12-28T10:21:47Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0107-outcomes`
- Base and inspected revision: `214f4b613b405db976d5465715a705ad9a50464f` (clean)
- Related report: `WP-0107 / 004` (`4730d3fa9312444ff6875ccd1952cee53861c484`)
- Status: blocked
- Publication / next owner: published verbatim by `eld-coordinator`, receipt pending, next owner `eld-coordinator`

## Disposition

**Blocked for full packet acceptance, with isolated acceptance of raw tree and rotating-panel reconstruction.** Both `recount107.py` and `negative.py` exited with code 1 (`ModuleNotFoundError` for `oracle` in `WP-0103/judgment.py`) because `docs/research/WP-0101/oracle.py` is absent from `w107-gemini`. Custody, address, memory, round-audit, timing, and mutation checks remain unverified from raw records.

## Findings

- **Tree identity (raw-verified).** Executing `structure107.py` directly on raw `trial-7.json` and `trial-8.json` matched `structure.json`. Native matched `Far32` and grid matched `Grouped128` on all 1,279 clades at width 1,280 and 895 at width 896, sharing only the root. Every training wave, 4,096 holdouts per cell, and all 1,148,928 raw BF16 panel words matched. Path depths (44, 20, 32, 17) and the `1280-forward-fixture` recursion-depth abstention are valid.
- **Per-round evidence (checked against `summary.json` only).** Reported figures match `summary.json` across 412,968,960 address words, 2,070 natural rounds (3,469 rows), 16 forced cases (1,413 total pairs), and crossed rounds 1,516 + 1,009 - 753 = 1,772 yielding 1,772 - 10 + 5 = 1,767. In `summary.json`, isolated product drift flips 31,222 down words versus 2,987 from isolated down rounding, confirming round counts cannot apportion coordinate magnitude.
- **Speed and memory units (checked against `summary.json` only).** Byte, MiB (2^20 bytes), ns, ms, and µs/round conversions match `findings.md`, including the 440,401,920-byte (420.000 MiB) bank removal and incremental peaks of 478.445, 478.444, and 58.444 MiB. Changing-input paired decisions agree, though packed versus direct on short singletons clears by only 0.15 µs/round (15.16 vs 15.01 µs span).

## Verification

| Executed command | Actual result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | `2026-12-28T10:21:47Z`, clean at `214f4b613b405db976d5465715a705ad9a50464f` |
| `python3 -I -B docs/research/WP-0107/structure107.py` | Exit 0, matched `structure.json`, verified `trial-7.json` and `trial-8.json` |
| `python3 -I -B docs/research/WP-0107/triple107_test.py` | Exit 0, 6 synthetic trees recovered, budgets enforced |
| `python3 -I -B docs/research/WP-0105/fixtures_test.py` | Exit 0, 6 tests OK |
| `python3 -I -B docs/research/WP-0107/recount107.py` | Exit 1, missing `oracle` (`WP-0101/oracle.py` absent) |
| `python3 -I -B docs/coordination/WP-0107/negative.py` | Exit 1, same missing `oracle` import |

Supplied dispatch files were checked alongside local read-only scripts (`judgment.py`, `negative.py`, `protocol105.py`, `design.py`, `check.py`, `004`) and `summary.json`. No tool calls were denied, no raw evidence JSON was opened directly, no files were modified, and no GPU or model calls ran.

## Blocker, limitations, and follow-up

- **Release blocker and minimal fix.** Restore `docs/research/WP-0101/oracle.py` and any prior-WP paths read by `recount107.py` (`WP-0092`, `WP-0098`, `WP-0103`, `WP-0105`) in `w107-gemini` without altering WP-0107 files, then rerun `recount107.py` and `negative.py`.
- **Non-blocking limitations.** Offline review cannot recompute the 384 natural and 32 forced predictions without live weights. Triplet fits extrapolate from one tile-aligned singleton route, cannot detect multi-term dense accumulation, and `Grouped128` is a post-run fit. Address checks span 12 of 64 experts, memory excludes non-Torch driver pools, direct timing kept the bank resident, and setup durations are single fixed-order runs.
- **Follow-up.** Endorse testing one explicit 32-stripe `Far32` Triton projection at width 1,280, gated on probe and seven-stage BF16 exactness before any timing or width-896 work.
