# WP-0117 / 008 · Amendment recheck

- **Path** `docs/agent-reports/eld-math-reviewer/WP-0117/008_2026-12-29_review_eld-math-reviewer.md` · [INDEX /008](../../../../INDEX.md#wp-0117--syntax-and-repetition) · `review`
- **Author** `eld-math-reviewer` (independent, non-author) · `2026-12-29T23:32:07Z` · prior [WP-0117 / 002](002_2026-12-29_review_eld-math-reviewer.md)
- **Route** Requested Gemini 4 Neon at extra-high effort via Antigravity CLI, configured session Gemini Neon with extra-high effort requested, backend model and effort unexposed, session `bf62790e-d907-4b2d-b3d1-55ce7269fbb7`
- **Branch and base** `jackgumpe/eledgercare` · `review/wp-0117-recount` · clean `f943566541eccb406dd3a9709f8760e5b2ab5385` (amendment base `66928543e53cec1517096369f4adc66f07be09ae`, inline report only, chair publication pending receipt)
- **Disposition** `accepted` for the WP-0117 offline debate amendment only (no live run or decoder change) · next owner `eld-coordinator` (`/003`)

## Readings and checks

Supplied readings covered routing, [amendment.md](../../../coordination/WP-0117/amendment.md), [findings.md](../../../research/WP-0117/findings.md), [brief.typ](../../../research/WP-0117/brief.typ), [flags.py](../../../research/WP-0117/flags.py), [boundary.py](../../../coordination/WP-0117/boundary.py), [paths.py](../../../coordination/WP-0117/paths.py), and archived outputs. I directly read [tables.sha256](../../../coordination/WP-0117/tables.sha256), [inputs.sha256](../../../coordination/WP-0117/inputs.sha256), `formats.py`, `headings.py`, and `/001`. I ran all nine exact standalone commands (`date -u`, `git status --short --branch`, `git rev-parse HEAD`, `sha256sum --check --quiet` on `inputs.sha256` and `tables.sha256`, and `python3 -I -B` on [exhibits.py](../../../research/WP-0117/exhibits.py), [count.py](../../../coordination/WP-0117/count.py), `paths.py`, and `boundary.py`). All exited zero, verifying 24 inputs, 3 tables, and exact matches to `exhibits.txt`, `count.txt`, `paths.txt`, and `boundary.txt`. No command was denied, and no tokenizer, model, hardware, or write ran.

## Resolution of /002 qualifications

Both `/002` inaccuracies are resolved. [findings.md](../../../research/WP-0117/findings.md) and [brief.typ](../../../research/WP-0117/brief.typ) relabel `۶` and `１０` as top complete numeric fragments rather than selectable winners, and [findings.md](../../../research/WP-0117/findings.md) reconciles immutable `progress.md` with the later contextual and witness checks. [boundary.py](../../../coordination/WP-0117/boundary.py) confirms 1,484 flagged ordinary IDs disjoint from 449 unassigned and 816 special slots, with first flags at ranks 190, 95, 128, and 265 trailing B (10, 6, 2, 2) and preceding all numeric candidates (512, 281, 451, and 76 prior flags before amended C). Stopping on empty or replacement-character text yields conservative C abstention at all four sites without claiming a required runtime rule.

## Separate histories and scope

[paths.py](../../../coordination/WP-0117/paths.py) verifies identical histories through 863, divergence at 864 (`59799` against `223`), and repeat hits only at 864, 865, and 1995 under $j-i\le 990$. Since B emits `262` if certified or retains `59799` at 864, it cannot reach the 1995 prefix. The shifted-ban bound $(j+1)-(i+1)=j-i\le 990$ holds unconditionally, and separating the page 184 policy run from the local 1995 comparison matches separate histories.

## Disposition and limits

The amendment is `accepted` with zero release blockers and no further corrections needed. Non-blocking offline limits remain. `tables.sha256` pins the three chair-extracted tokenizer JSONs without offline regeneration, `flags.py` verifies full-prefix decoding on the four first flags and comma-pair stability on other ordinary IDs, and actual continuations remain unmeasured.
