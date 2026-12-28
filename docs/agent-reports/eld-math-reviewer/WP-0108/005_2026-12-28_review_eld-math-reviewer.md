# WP-0108 / 005 · Mathematical and outcome review

- Report `docs/agent-reports/eld-math-reviewer/WP-0108/005_2026-12-28_review_eld-math-reviewer.md` · INDEX.md WP-0108/005
- Category review · Author `eld-math-reviewer` · Publisher `eld-coordinator`, receipt pending
- Route Antigravity CLI, requested Gemini 4 Neon xhigh, active model Gemini Neon, applied effort not exposed
- Session `390cafb3-9822-40a6-8fa9-3edf306b5963` (chair records on return) · 2026-12-28T16:38:42Z
- `jackgumpe/eledgercare` · `review/wp-0108-outcomes` · `w108-gemini`
- Base `938b6ee18a3f0c80665eec5a167c8640c50bbd3f` · Tested source `6123c2f05256d2c3843350cd1a54f34e77b2772e`
- Reviewed WP-0108/004, `findings.md`, `summary.json`, raw readers · Status **accepted** · Next `eld-coordinator`

## Disposition

I accept the WP-0108 outcomes and records. No release blocker or rerun is needed, with one minor non-blocking fix below. I authored no reviewed code, data, or summary.

## Checks performed

| Operation | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at `938b6ee18a3f0c80665eec5a167c8640c50bbd3f` |
| `python3 -I -B docs/research/WP-0108/precheck108.py` | Passed |
| `python3 -I -B docs/research/WP-0108/recount108.py` | Passed, matched `summary.json` |
| `python3 -I -B docs/coordination/WP-0108/crosscheck.py` | Passed, 7,666.0 MiB peak |
| `python3 -I -B docs/coordination/WP-0108/negative.py` | Passed 16/16 mutations |
| Direct reads | `precheck108.py`, `probes108.py`, `stores108.py`, `negative.py`, `summary.json`, `release.json`, `source-review.json`, `/004`, WP-0107/0105 harnesses |

Dispatch supplied routing docs, `assignment.md`, `plan.md`, `findings.md`, `crosscheck.py`, `recount108.py`, `protocol108.py`, `gate108.py`, `experiment108.py`, and `emission108.py`. I opened no raw trials or `compiled.json`, ran no GPU or external tools, made no writes, and had no denials.

## Findings

**Correctness and denominator.** Both live widths matched offline normalized PTX and 16,128 hand-example words. Probes matched 1,161,216 native and custom BF16 words across 22 panel probes and 4,096 fresh triples, with old-order predictions differing on 4 panel probes and 2,678 triples. Store checks passed 33,410 launches, 296,948,736 words, and 2,138,240 guards across 64 experts. On the gate-only denominator, the old grid missed 1,655/18,649,344 natural gate words (1,116/2,070 rounds) and 24/161,280 forced words (11/16 rounds), distinct from the 1,951-round full-grid count. The candidate had 0 mismatches across 111,072,256 stage words, 10,497 replays, and 18 invalid rejections with recoveries.

**Prior witnesses.** Both readers confirmed all 139 WP-0107 gate witnesses (64 `w09`, 64 `w02`, 11 `forced`) were attached and corrected, including `forced-one` `[0, 2, 71]` expert 4 (`0xbd31` versus `0xbd30`), closing `/004`'s check.

**Timing and memory.** Twelve balanced blocks cleared the paired rule (12/12 wins, median saving above larger range) on all 8 changing-input comparisons, cutting median time 11.3–12.6% versus packed and 17.8–21.5% versus direct (narrowest clearance 4.094 µs on `w09-1` versus packed). Joint pairs beat split pairs for all arms, while repeated 32-round controls left all 4 gate-versus-packed tests unresolved. Peak Torch allocation dropped 3 KiB versus packed (478.441 versus 478.444 MiB) since up and down retain staging and the 420 MiB bank, keeping direct 420 MiB lower (58.444 MiB).

## Corrections, limits, and next test

**Minimal non-blocking fix.** `findings.md` states live cubin hashes matched the offline build, whereas `emission108.conforms` and `recount108.py` verify only live-to-live cubin and live-to-offline normalized PTX equality per `plan.md`. Narrow that sentence or check `offline["cubin"]` in `recount108.py`.

**Optional limitations.** Scope covers only layer 1, one checkpoint, one RTX 5070 Ti, and two inherited synthetic windows in shadow replay. PTX proves neither native instructions nor SASS order. Clocks keep the bank resident, bundle launch, cache, bandwidth, and arithmetic gains, and give operational verdicts without confidence intervals. Signed-zero and subnormal inputs remain untested, and 52 experts received spot-only sweeps.

**Next test.** Reusing the kernel on width-1,280 `up` (`packed`, `gate`, `up`, `gate+up`, `direct`) is well supported for transferability and additive speed. Peak memory stays flat while `down` keeps the bank and staging buffer, and a 5-arm clock needs blocks divisible by 5 (10 or 20, not 12) for balance.
