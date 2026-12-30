# WP-0124 / 002 · Independent outcome and decision reconstruction

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0124/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation: `INDEX.md` WP-0124 row 002 · Category: review · Author: `eld-math-reviewer`
- Model / effort: Gemini Neon at extra-high effort (requested `gemini-4-neon-xhigh`, effort `xhigh` requested only, exact served variant and effective effort unexposed)
- Session: Antigravity CLI, conversation `987ad196-e1e0-4a88-a121-8d37c7772a60` (chair records CLI session on return)
- Published by: `eld-coordinator`, receipt pending · Timestamp: `2026-12-30T03:52:32Z`
- Branch / base: `jackgumpe/eledgercare` · `review/wp-0124-math` (`w124-gemini`) · `856b4fcceae67542bd41a23869f94a2ff205f7e2`
- Related: `WP-0124 / 001`, `/004`, `/005`, `/006`, `/007` · Release: `40a982484b62982354dca8112f752984e41e4359`
- Status / next owner: accepted (scoped to frozen outcomes and comparator choice, no run released) · `eld-coordinator`

## Disposition

**ACCEPT** the frozen native outcomes and the bounded decision in `docs/research/WP-0124/findings.md` to retain immediate horizontal selection `I` alongside `A` as the next research comparator. No mathematical, scoring, pairing, or custody blocker exists, and no closeout edit is needed. I authored no reviewed code or evidence and release no further model run or runtime change.

## Native reconstruction and custody

All 18 slots passed custody, warm-up, resource, and return checks (`463.4` s elapsed, `40/96` events, `7,418` MiB peak GPU, `22.73` MB peak directory, `11.80` GB min free disk, `6,794` B log, zero compute jobs, lock returned). All 40 raw, repeat, page, choice, and issued masks reproduced independently.

All six windows paired cleanly. On `near`, `far`, `inset_near`, `inset_far`, and `prior`, `G` stage 0 and `I` matched identically on prompts, rasters, prefixes, raw vectors, guards, and first records at `j = 196` on Maple (blocked space `223`, LF `201` at ranks `1, 7, 1, 23, 10`). Every `G` stage-0 LF met unforced, repeat-free `128828` at `j = 197`, and both `G` replay and `I` chose two spaces `262` (ranks `5, 106, 11, 127, 37`), yielding identical final IDs and text (`2,268` IDs each across six windows). On the four challenges, `G` and `I` scored `24/24` orders (`12/12` pages, `72/72` lines, `4/4` windows, `1,512` IDs), gaining Maple on both near cases over `A` (`20/24`, `10/12`, `60/72`, `2/4`, `1,524` IDs) with zero losses. `G` discarded `4` prompts and `788` forwards on challenges plus `1` and `197` on `prior` (`5` prompts and `985` forwards total), while `I` and `A` discarded zero. On `offset`, all arms matched (`6/6`, zero events). On `prior`, all scored `6/6` and matched WP-0122 `F`, `H`, and `A` verbatim. All six top projection errors (`-2.256`, `-1.283`, `-2.220`, `-1.643`, `-2.508`, `-0.562` pt) verify exactly.

## Challenge of alternatives and decision

Only `A`, `G`, and `I` have observed native accuracy. `gates.md` (`/006`) and `forks.md` (`/007`) provide conditional reconstructions and constructed counterexamples. Keeping native LF (`N`) conditionally repeats `A`'s two near losses (`20/24`) under deterministic continuation. Logit-gap gating (`M`, `ln(100)`) keeps restarting `far` LF (`5.6875` lead, about 295 to 1), where Maple fails on `<BLOCK>` while Pine and stop remain unobserved (`20` or `22` of `24` conditional on normal return). `gates124.py` establishes first-decision indistinguishability under unrestricted futures, though its constructed check tests leading decimals only.

Horizontal-first matches `I` (`198` calls through `j+1`, zero retries) on all five forks. Isolated `f`-first cuts replay calls (`199` vs `396` on one alarm, `199` vs `594` on two with first child retained) only under unproved cache, page-map, and global state isolation with unmeasured memory overhead under the `12` GiB cap. The `far` bottom adversary (`410` top, `440` vs `499` bottom projecting to `539.099` vs `611.387` pt against `539.4`) defeats both one-step alarms (`011, 111, 101, 010, 000`) using abstract edge pairs rather than full tokens. Parity with zero discarded passes and no live alternative gain justify retaining `I` alongside `A`.

## Verification and gaps

| Executed by me | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean branch at exact base, before and after |
| `sha256sum --check --quiet docs/coordination/WP-0124/offline-inputs.sha256` | Passed |
| `immediate124_test.py`, `layout124_test.py`, `check124.py` | 8 pass, 6 pass, 4 forks and reader control pass |
| `recount124.py`, `cross124.py`, `claims124.py`, `gates124.py`, `forks124.py` | 18 slots, 40 masks, all pairs and checks pass |

Supplied readings covered routing, assignments, plan, core WP-0124 sources, audit scripts, `results.txt`, and `findings.md`. I directly read `gates.md`, `gates124.py`, `forks.md`, `forks124.py`, both test files, `worker124.py`, `cpu124.py`, WP-0123/0121/0118/0086 dependencies, `offline-inputs.sha256`, `claims.txt`, `cross.txt`, custody JSONs (`release.json`, `source-review.json`, `opening.json`, `terminal.json`, `decision.json`, `platform-S.json`, `return.json`), and `/001`, `/004`–`/007`. Zero commands were denied. Offline CPU bounds excluded `cpu124.py`, installed tokenizer, rasters, model, GPU, and raw large JSONs, so unprinted prose details (rank-68 lone continuation byte on `inset_far` and the `103` vs `2` split on `far`) and installed decode rely on `cross124.py` and chair `cpu124.py`.

## Non-blocking limits and handoff

Zero live eligible LFs passed (`0/5`), leaving the live benefit of waiting untested and preventing any claim of universal preservation by `I`. Fifteen fresh pages share nine streams, all five forks occurred at `j = 196` with `262`, and forward counts do not measure latency. For route transparency, `/001` metered `claude-opus-5-6` (`xhigh` requested only, `effort_metered` false), while Codex roles (`/003`–`/007`) and `/002` expose only requested route and family with exact served variant and effective effort unexposed.

`eld-coordinator` publishes this report verbatim on `review/wp-0124-math`, records the CLI session and remote receipt, and updates `INDEX.md`.
