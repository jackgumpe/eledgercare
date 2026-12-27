# WP-0098 / 003 Independent mathematical reconstruction

- Path · `docs/agent-reports/eld-math-reviewer/WP-0098/003_2026-12-27_review_eld-math-reviewer.md` (INDEX 003)
- Category, author · review, `eld-math-reviewer` (independent, no authored files)
- Route, session · Gemini Neon (Antigravity CLI), requested `gemini-4-neon-xhigh` at `xhigh`, effort not exposed, conversation `4325205b-206a-42c9-8f48-865c6ac78514`
- Publication, UTC · verbatim by `eld-coordinator`, receipt pending, `2026-12-27T07:27:10Z`
- Repo, branch, base · `jackgumpe/eledgercare`, `review/wp-0098-math`, `b499f4336b1a9d8275a5789d61c591db8987847f`
- Related · `WP-0098/001`, `WP-0098/002` (`157488ae6877a579f406b9d8287d44f8eff0090d`)
- Status, next owner · `accepted`, `eld-coordinator`

## Disposition

**Accepted with no corrections required.** Counts, denominators, receipts, contrasts, and keeping the current OCR reference follow from the sealed evidence. No blocker was found.

## Executed checks and inspection

Dispatch supplied routing, plan, source, `findings.md`, `recount.py`, and `return.json`. I read `host.py`, `check.py`, `release.json`, `source-review.json`, `opening.json`, `terminal.json`, `time-1..10.json`, `/001`, `/002`, and `summary.json` (header), then ran all six allowed commands with zero denials.

- `date -u` · `Sun Dec 27 07:27:10 UTC 2026`
- `git status --short --branch`, `git rev-parse HEAD` · clean branch at exact base
- `python3 -I -B docs/research/WP-0098/check.py` · PASS
- `python3 -I -B docs/research/WP-0098/report.py` · exit 0, 11 valid slots, 48-page join `3a766182...`
- `python3 -I -B docs/coordination/WP-0098/recount.py` · exit 0, 15,450 choices, 4 helper exits

Not run (`host_test.py`, `check.py --torch-cpu`, model/GPU), outside scope.

## Reconstruction, contrasts, and limits

A 35-ID match requires prefix length at least 35, splitting `n+1` choices into 1 prefill, 34 shorter histories, and `n-34` eligible (`176` on `w09`, `2,844` on `w02`, totaling `3,088` post-prefill, `3,020` eligible per arm, `15,450` choices overall). On `H`, finish before guard (`f<=g`) and first-poll readiness (`a==p`) held on `210/210` (`w09`) and `2,878/2,878` (`w02`) post-prefill plus `2/2` prefill, with eligible median leads `38.016` and `37.940 ms` and `0.000 ms` wait. `C` hit `0/3,088`.

Raw `phase_ns[4]-phase_ns[0]` in `time-7..9.json` (`w02`) gives `C=114,724,014,219`, `H=113,881,261,411`, and `I=113,522,745,159 ns`. Unrounded differences match `findings.md`, yielding `C-H=+842.753 ms`, `C-I=+1,201.269 ms`, and `I-H=-358.516 ms` (`-358,516,252 ns`). Monotonic span (`opening.json` to `terminal.json`) matches `654.355 s`.

This proves early host readiness for `H`, not a speedup or GPU overlap. On `w02`, `H` cut issuer time `369.028 ms` versus `I` (`197.709` vs `566.737 ms`) yet finished `358.516 ms` slower, while rolling index `R` used `53.329 ms` (`3.452 ms` on `w09`) without `35–36 ms` lifecycle cost. Optional limits are empty live ban sets, single-trial order variance (slot 1 `R` took `9.456 s`), `check_row` outside issuer brackets, and no kernel or core-placement traces.

## Handoff

Publish unchanged on `review/wp-0098-math` and close WP-0098 keeping the current OCR reference. Next, run the WP-0097 boundary-rejection verifier test, or if revisiting scheduling, run repeated matched trials against `R` with device tracing.
