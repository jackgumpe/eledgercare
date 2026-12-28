# What was checked for the position comparison?

A single bounded Linux study followed the [assignment](assignment.md) and [protocol](plan.md). The [scientific findings](../../research/WP-0103/findings.md), [timing summary](summary.json), [alternative budgets](budget.json) and [printable brief](../../research/WP-0103/brief.pdf) state the claims. All times are specific to the two synthetic windows. The empirical result keeps serial as the reference and reopens the ambitious options under Jack's condition.

## Ownership and exact revisions

| Step | Revision | Scope |
| --- | --- | --- |
| Parent | `b1daa7b1aa581714df24b7d8cbf09cbd14344314` | Conditional direct removal after the synchronization comparison |
| Reservation | `31166390c8d11e692fce9ab15e15d5a4c8bc472c` | Four owners, same Linux project, separate resources |
| Chair implementation | `27cbf34b5c3f502fb8cdbab0632fcc43e79276fa` | Separate pair, probes, timing, recovery and CPU controls |
| Author memo | `07f2c06b1687ccb122ebc6a4b70ddc37fc58c54f` | Position ownership, aliases and transient mutation |
| Reviewed candidate | `3d04e171beef454c8a579ab460a367835c4a65d3` | Integrated source, original targets and decision rules |
| CPU record and source disposition | `23a33051a8f1ce41eaab63cf6c7bfe809d1f91c0` | Receipt, short serial threshold and eligible source |
| Sole device release | `a6f16d13c71751ceeacbf2745d8d9f606a947799` | Exact worker, controller, schedule, expiry and observed resources |
| Reviewed results | `cdbb5005403d3a1a4ec0eb48fc64913932865754` | 109 evidence files, offline replay, challenges, budgets and claims |
| Printable supplement | `924d9a6b28996af0e6086cc7e6fbd6f3db02fe19` | Two pages, editable Typst, local build script |

The [source author](../../agent-reports/eld-rd-carbon/WP-0103/001_2026-12-28_research_eld-rd-carbon.md) used the existing native Codex seat. The historical role ID remains. Requested OpenAI gpt-6.3-astra max, session `01a2b856-7997-7780-a6d6-5dd786a8932a`. No separate runtime attestation. The chair published the author's exact memo and report unchanged. The chair wrote the experimental implementation, analysis, documentation and integration.

[Opus review](../../agent-reports/eld-owner-probe/WP-0103/002_2026-12-28_review_eld-owner-probe.md) and [receipt](source-review.json) document separate Claude Code review of the integrated source. The provider metered claude-opus-5-6. Effort xhigh was requested, applied effort unexposed. Opus accepted the source and flagged the old short serial range, limited dense control history and possible worker exit on mutation. The [pre-run note](pre-run.md), [digest list](cpu.sha256) and [CPU transcript](cpu.txt) fixed the interpretation and bound the challenge before release. No position or worker failure occurred.

[Neon review](../../agent-reports/eld-math-reviewer/WP-0103/003_2026-12-28_review_eld-math-reviewer.md) independently accepted the limited disposition and calculations. The [receipt](math-review.json) records the requested gemini-4-neon-xhigh route at xhigh effort, session `57d55321-dd29-48c4-8a72-07e195061212` via Antigravity CLI. No separate backend, applied effort or cost field was available. The reviewer ran all six offline Python commands, checked actual clocks and digests, and flagged nonlinear drift and rising reserved memory. The review's 9,154 MiB is the peak Torch reservation. The supervisor separately sampled total owned GPU memory including other allocations. The 11.125 ms per hit is a required **net** saving. A joint decision would have to repay the cost of unused projections as well. Keep both A and P as controls in any successor because C alone showed no resolved gain over P. No objections remain.

The three contributor branches and their clean isolated worktrees were `research/wp-0103-position` in `w103-team`, `review/wp-0103-runtime` in `w103-claude` and `review/wp-0103-outcomes` in `w103-gemini`. The chair checked exact parents and returned bytes and published the reports as authored. Receipts and the ledger identify the authors, sessions and publications. Reports remain immutable.

## Execution and return

The [release](release.json) preserves the actual Bash bindings, checks before and after, unit command, PID observation and independent lock return check under `operations`. This is a historical lease. Its authority ended on return. No commands in the offline instructions start the unit.

1. Ran the recorded CPU checks at the reviewed source, then again after integrating the source review. Compared installation, model files and input rasters to the previous pinned captures. Reverified the script digests before release. The checks caught 25 restored site mutations, 24 timed diagnostic leaks and all nine original corruptions. All 24 scripted traversals agreed across both observation modes, including both stops.
2. Confirmed the sole lock was available, the GPU matched, 14,985 MiB were free with zero compute jobs, and 11,464,683,520 disk bytes were free. Bound the release alone on its parent and verified it before starting one supervised user service. Observed the actual supervisor and worker. The [startup](../../research/WP-0103/evidence/warm-verified.json) matched the historical warm output and device controls.
3. [Terminal record](../../research/WP-0103/evidence/terminal.json) shows all 32 requests completed in order after warm-up. The measured suite including startup and return took 2,418.676 s by monotonic clocks. Monitoring recorded 1,169 samples, peak owned GPU memory 9,510 MiB and minimum disk space 11,415,343,104 bytes. The unit was inactive, observed processes absent, GPU compute list empty and the file lock independently reacquired and released. See [return receipt](../../research/WP-0103/evidence/return.json). Repeated installation, checkpoint, raster and source checks after return.
4. Compared all 108 original JSON records and the separate return receipt byte for byte with their copies. The [recount](../../research/WP-0103/recount.py) independently reconstructs the proposal walk, decisions and physical order while reusing the frozen scoring and comparison routines. The [challenge](challenge.py) rejected 50 altered values, a reversal, 12 timed leaks and four malformed series per window and checked threshold edges. The first local run of the new offline budget script lacked its import path under isolated Python. Added the script directory explicitly before freezing outcomes. No change to any live source, record or criterion.
5. Rebuilt the tagged printable brief twice with matching bytes and visually inspected both pages and their three links. The first draft failed Typst parsing at a less-than comparison. Added spaces and rebuilt before publication. The download copy matches SHA-256 `bed6a64b32f33fdb7f49b9fa96298217bc271ad7d8fe745a82e213aef9315668`.

## Offline verification

Run from the product root with isolated Python 3.12. No device, model or provider access is needed. The brief rebuild alone uses the existing local Typst package.

```bash
set -euo pipefail
co=docs/coordination/WP-0103
rd=docs/research/WP-0103
sha256sum --check "$co/cpu.sha256"
python3 -I -B docs/research/WP-0101/recount.py | diff - docs/coordination/WP-0101/summary.json
python3 -I -B docs/research/WP-0102/check.py | diff - docs/coordination/WP-0102/checks.txt
python3 -I -B "$rd/check.py"
python3 -I -B "$rd/recount.py" | diff - "$co/summary.json"
python3 -I -B "$rd/budget.py" | diff - "$co/budget.json"
python3 -I -B "$co/challenge.py"
python3 -I -B "$co/brief.py"
sha256sum --check --quiet "$co/SHA256SUMS"
```

[Complete inventory](inventory.txt) includes both ledgers. The [hash manifest](SHA256SUMS) covers packet files including reports except itself. The live environment, private capture, logs, CLI outputs, source branches, worktrees and printable export remain available locally. No additional device assignment, large-document run, provider changes, installation, production edits or other project work took place.
