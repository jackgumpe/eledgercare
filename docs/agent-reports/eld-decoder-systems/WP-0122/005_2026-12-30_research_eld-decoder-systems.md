# WP-0122 / 005 · Four prospective layouts for a useful newline

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0122/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/707a63f50d06155ae72666b41c6c6cd7e5a31f05/INDEX.md#L2885) and [assignment](../../../coordination/WP-0122/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and thread exposed. Specific backend and applied effort unavailable for independent confirmation.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden
- **Publication** Local author commits. Unchanged publication and remote verification by `eld-coordinator` pending.
- **Timestamp** 2026-12-30T02:03:52Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0122-layout` in `/home/eledgercare/dev/eledgercare-worktrees/w122-layout`
- **Base** `707a63f50d06155ae72666b41c6c6cd7e5a31f05`
- **Deliverable** `1b6b93c02f8c9c66644f3b439f3af261460a9f3c`
- **Previous report** None by this author in WP-0122
- **Related** [WP-0121 /003](https://github.com/jackgumpe/eledgercare/blob/d55bb7d31355bbaf30fc84ddf908631a04da29fd/docs/agent-reports/eld-coordinator/WP-0121/003_2026-12-30_verification_eld-coordinator.md) and [my WP-0121 /005](https://github.com/jackgumpe/eledgercare/blob/d55bb7d31355bbaf30fc84ddf908631a04da29fd/docs/agent-reports/eld-decoder-systems/WP-0121/005_2026-12-30_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /001 for source and `eld-math-reviewer` /002 for outcomes

## Summary

Four new windows cross a 60-point indent with a 300-point shift of the Maple following order. Every window retains both copies of 701. This is author verification. I also authored the earlier paired layouts and registration, advocated B and constructed the monitor and retry controls.

## Objective and acceptance criteria

Provide one deterministic twelve-page PDF and twelve truth records in memory, keeping the original order identities and registration test. Demonstrate clean reference placement and reject stale positions. Count all four windows regardless of conflict or outcome.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0122/layout122.py` | `CASES`, `material()` and inherited scorer |
| Added | `docs/research/WP-0122/layout122_test.py` | PDF, source and registration controls |
| Added | `docs/research/WP-0122/layout.md` | Contrast, units, repeat condition and limits |
| Added separately | Report path above | Author verification |

No persistent fixture files or external changes.

## Decisions and rationale

The common following left within a window preserves a chance of equal token suffixes. The printed top bands 208–220 and 453–465 on the integer grid are disjoint. An exact copy cannot fit both. Use `assess(...)['ok']`. The old `following_band` diagnostic remains centered on WP-0118.

## Verification

Commands ran at the deliverable above with `export CUDA_VISIBLE_DEVICES=''`.

| Command | Observed result | Evidence |
| --- | --- | --- |
| `python3 -I -B docs/research/WP-0122/layout122_test.py -v` | All four tests passed. Twelve streams, eight distinct. Correct groups and splits passed. Stale placements and order mergers failed registration. All 3,996 Maple top trials matched the stated bands. | `NewlineCases` |
| `git diff --check 707a63f50d06155ae72666b41c6c6cd7e5a31f05 HEAD` and `git diff --name-status 707a63f50d06155ae72666b41c6c6cd7e5a31f05 HEAD` | Clean, three additions | [Diff](https://github.com/jackgumpe/eledgercare/compare/707a63f50d06155ae72666b41c6c6cd7e5a31f05...1b6b93c02f8c9c66644f3b439f3af261460a9f3c) |
| `git status --short --branch` | Clean owned branch | Before report |

## Review map

Inspect [positions and writer](../../../research/WP-0122/layout122.py), [tests](../../../research/WP-0122/layout122_test.py) and [comparison](../../../research/WP-0122/layout.md) against both older truth files and unchanged `layout118.assess`.

## Risks, disagreements, and unfinished work

A missing repeat, merge or failed page stays visible. A passing retained newline alone establishes no advantage over horizontal spacing. Shared images limit inference. No raster, tokenizer, model, live reader or GPU checks in this role.

## Handoff

Chair publishes unchanged, verifies remote commits and generates material. Independent review and separate release precede any live measurement.
