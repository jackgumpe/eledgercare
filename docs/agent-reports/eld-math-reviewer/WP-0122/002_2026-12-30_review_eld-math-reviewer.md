# WP-0122 / 002: Independent outcome and mathematical review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0122/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation: INDEX.md WP-0122 row 002
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini Neon at extra-high effort, requested `gemini-4-neon-xhigh` effort `xhigh` (requested only)
- Environment: Antigravity CLI, conversation `fa0f8083-29e5-4a72-8bcf-85b614c9ef4c` (chair binds session)
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T02:19:24Z
- Branch / base: jackgumpe/eledgercare · review/wp-0122-math · w122-gemini · `b635259c22dd1171a5f303bae095df00c20e5fa1`
- Related: WP-0122 / 001
- Status / next owner: accepted · eld-coordinator

## Disposition

**ACCEPT for the narrow conclusions in `docs/research/WP-0122/findings.md`.** No outcome or science blocker exists, and no closeout edit is needed. Before reusing `recount122.py`, gate `tested_newline` on initial `fork` and page pass, or keep `claims122.py` primary.

## Findings

- **Historical `prior` window (3 pages, 6 orders, 18 lines).** All ten pairs match in prefix and guarded scores through `j=196`, and A and B reproduce WP-0118 archives (378, 386 IDs). At `<BLOCK>text[55,` the repeat guard bans space `223` and the page guard bans EOS. B stops at rank 9 ID `227` (irreparable byte `82` after comma `2C`), keeping `343` (4/6 orders, 2/3 pages). Byte-only U skips `227`, picks rank 10 LF `201`, emits `<BLOCK>` (`128828`) at 197, and stays 4/6. F cancels that restart (1 extra prefill, 197 extra decode forwards), rebuilds cleanly, picks rank 37 ID `262`, and scores 6/6, matching H verbatim. A restores `223` (6/6). Against `342.4` pt, `1224t/999` puts `279` at `341.838` (`-0.562`) and `278` at `340.613` (`-1.787`), both within 8 pt.
- **Prospective windows (12 pages, 24 orders, 72 lines per arm).** Scored separately, all four F–H pairs match through first divergence. F scores 16/24 orders (8/12 pages, 48/72 lines, 0/4 complete, 2 extra prefills, 394 decode forwards). H and A each score 20/24 (10/12, 60/72, 2/4).
- **First watched LF and reverse losses.** Per `claims122.py`, only `far` and `inset_far` armed F's first watch (2/4). Both chose `201` (ranks 10, 8), alarmed on `128828`, cancelled, then chose non-horizontal whitespace `271` (ranks 24, 23) and `14073` without alarm, failing page 2. H skipped `271` for `262` (ranks 44, 50) and passed both (`458` gives `561.153` pt vs `562.4`). Retained passing LF is 0/4, F advantage is 0, and H beat F 2–0 on paired pages.
- **Native vs substituted newlines.** On `near` and `inset_near`, rank 1 `201` was `viable_native` in F, H, and A. None edited or armed, no score was captured at 197, emitted IDs alone show `128828` next, and all three lost page 2.

## Verification

| Check executed by me | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean branch at expected SHA |
| `sha256sum` on `offline-inputs.sha256` and `replay-inputs.sha256` | Both pass |
| `byte122_test.py`, `layout122_test.py`, `check122.py` | 7 pass, 4 pass, 5 archived choices match |
| `recount122.py`, `cross122.py`, `claims122.py` | 17 slots, 33 decisions match frozen logs |

Supplied readings covered routing, assignment, plan, `byte122.py`, `probe122.py`, audit scripts, `results.txt`, and `findings.md`. I directly read `claims.txt`, `cross.txt`, `vocab.txt`, manifests, `grade122.py`, `check122.py`, layout sources, unit tests, prior policy/DFA/grading code, and `/001`.

## Limits and next test

- **Non-blocking limits.** The four layouts share 8 page streams, give 2 retention chances, and omit U/B controls, leaving useful newlines elsewhere open. Only the chair ran `vocab122.py`, and raw JSONs stayed unopened, so exact text spellings for `271`, `14073`, and coordinate digits come from `findings.md` alongside strict replay and registration passes. No denials, writes, or model, tokenizer, or device calls occurred.
- **Smallest next test.** Isolate trigger and choice against A. On `near`, watch an unforced `viable_native` newline after a displaced space in an open header. On `far`, compare second-survivor against first horizontal selection on the same first alarm, then test an invalid-next-fragment alarm separately.

## Handoff

eld-coordinator publishes this report verbatim on `review/wp-0122-math`, confirms receipt, and updates INDEX.md.
