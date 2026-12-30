# WP-0123 / 002 · Independent decision and outcome reconstruction

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0123/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0123 row 002
- Category: review
- Author / agent ID: `eld-math-reviewer`
- Actual model / effort: Gemini Neon at extra-high effort, requested `gemini-4-neon-xhigh` effort `xhigh` (requested only)
- Environment: Antigravity CLI, conversation `f35b4d63-3ffd-4465-b0bd-9396064a297a` (chair binds session)
- Published by: `eld-coordinator`, receipt pending
- Timestamp: 2026-12-30T03:04:00Z
- Branch / base: `jackgumpe/eledgercare` · `review/wp-0123-math` · `w123-gemini` · `e4587bd12ac5cdee6617027983084abf62a92e94`
- Related: `WP-0123 / 001` (`6217e00d30e3706a70cc0fbf3cdd4a7bee3256b2`), `WP-0123 / 004`, `WP-0123 / 005`
- Status / next owner: accepted · `eld-coordinator`

## Disposition

**ACCEPT** for the narrow scientific conclusions in `docs/research/WP-0123/findings.md`. No mathematical, scoring, or outcome blocker exists, so no closeout edit is required. I authored no reviewed code or evidence.

## Findings

- **Rules, rollback, and custody.** `select123.py` keeps WP-0122 intact on first calls and edited conflicts, opening retry search only on displaced space `223` with rank-one `viable_native` LF `201` after certifying rank one. `watch123.py` keeps `F` and `R` on edited whitespace, adds disjoint native LF to `T` and `G`, and never arms `A`. `probe123.py` cancels before emitting `128828`, verifies replay state, and caps cancellations at two. All 14 slots, 44/80 events, custody pins, stock warm-up, and resource limits passed.
- **Native follow vector and pairing.** Passive capture at `197` ran without mask edits (`issued == page`). Both near layouts showed an unforced, repeat-free rank-one `128828` restart across all arms, while `F` and `A` matched WP-0122 verbatim. Prefixes, raw scores, masks, and guards paired identically at `196`–`197` across `F`/`T`, `T`/`G`, and `F`/`R`. Live choices matched all 12 predicted ranks across near, inset_near, far, and inset_far (`201` at `1, 1, 10, 8`, `271` at `10, 9, 24, 23`, `262` at `17, 19, 44, 50`).
- **Trigger versus choice under separate denominators.** Failed pages earn zero credit, while passing windows require strict parsing, proper stop, no token loop, and `(8, 8, 17, 8)` pt registration. On near (2 windows, 6 pages, 12 orders, 36 lines per arm), `A`, `F`, and `T` scored `8/12` orders (`4/6` pages, `0/2` windows), while `G` scored `12/12` (`6/6`, `2/2`, top `212` projects to `259.748` pt vs `262.4`). Adding the watch (`T` vs `F`) caught both restarts, retried `271`, emitted `14073` silently, and recovered `0/2` pages. Changing retry choice (`G` vs `T`) recovered `2/2` with zero outer-page regressions. On far (same denominator), `F` scored `8/12` (`0/2`), while `R` and `A` scored `12/12` (`2/2`, top `458` projects to `561.153` pt vs `562.4`), with `R` matching archived `H` verbatim. Each of eight cancellations cost one extra prefill and `197` discarded decode forwards (`394` per two-window arm).

## Verification

| Check executed by me | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean branch at exact base |
| `sha256sum --check --quiet docs/coordination/WP-0123/offline-inputs.sha256` | Passed |
| `select123_test.py`, `watch123_test.py`, `check123.py` | 6 pass, 5 pass, 12 ranks match |
| `recount123.py`, `cross123.py`, `claims123.py` | 14 slots, 44 decisions, all pairs match |

Supplied readings covered routing, assignment, plan, `select123.py`, `watch123.py`, `probe123.py`, memos, audit scripts, `results.txt`, and `findings.md`. I directly read the unit tests, `check123.py`, `worker123.py`, `lease123.py`, `cpu123.py`, `claims.txt`, `cross.txt`, `gaps.txt`, manifest, inherited policy/byte/layout/grading sources, custody JSONs (`release.json`, `source-review.json`, `opening.json`, `terminal.json`, `decision.json`, `return.json`), and `/001`, `/004`, `/005`. Raw large JSONs and `parts.json` stayed unopened and were verified via scripts, so spellings beyond `223` and `201` rely on `findings.md`, `cross123.py`, strict registration, and chair `cpu123.py`. No GPU, model, tokenizer, write, delegation, or denial occurred.

## Optional limitations and next test

- **Non-blocking limits.** Zero second alarms and zero uncertified live alarms leave stage-two fallback and silent continuation on CPU controls only. On `inset_far`, three zero-gap ties (`201`/`294`, `271`/`277`, `262`/`961` in `gaps.txt`) chose lower IDs on this hardware, and masking tied non-chosen IDs would remove tie-order reliance later. Four chosen windows share eight page streams, split `G` and `R` across families (forbidding a pooled `24/24`), and omit latency and valid-newline retention.
- **Smallest next test.** Freeze `G` on fresh near and far placements plus negative controls (a valid newline before a coordinate and a protected page transition), comparing against immediate horizontal selection on identical triggers and `A` at paired scores, counting recoveries, regressions, and extra forwards across all windows.

## Handoff

`eld-coordinator` publishes this report verbatim on `review/wp-0123-math`, records receipt, and updates `INDEX.md`. No product or succession action here.
