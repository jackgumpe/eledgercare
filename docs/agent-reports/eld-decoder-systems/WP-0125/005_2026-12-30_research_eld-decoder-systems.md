# WP-0125 / 005 · Matched placements for predictive horizontal selection

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0125/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a/INDEX.md#L2931) and [assignment](../../../coordination/WP-0125/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. GPT-6 family exposed. Served variant and effective effort unexposed.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden for Python checks
- **Publication** Local commits. Unchanged publication and remote verification pending with `eld-coordinator`.
- **Timestamp** 2026-12-30T04:59:43Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0125-layout` in `/home/eledgercare/dev/eledgercare-worktrees/w125-layout`
- **Base** `5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a`
- **Deliverable** `466111ea7d153496a8dbe1cb45bbfc218d4b1e38`
- **Previous report** First by this author in WP-0125
- **Related** [WP-0124 /005](https://github.com/jackgumpe/eledgercare/blob/e8a43b209162da823d06f59eec2b417670fe4fbb/docs/agent-reports/eld-decoder-systems/WP-0124/005_2026-12-30_research_eld-decoder-systems.md) and [WP-0124 /007](https://github.com/jackgumpe/eledgercare/blob/02ecc2efb0f5c4e7418344b3975ce25c7b4e6fce/docs/agent-reports/eld-decoder-systems/WP-0124/007_2026-12-30_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-coordinator` for integration, `eld-owner-probe` /001 for source review and `eld-math-reviewer` /002 for outcomes

## Summary

Four prospective challenges move Maple 703 down 406 points in one pair and up 380 points in the other. The offset control isolates a 138-point lateral shift from far. Nine distinct page streams appear across the five windows. This is author verification. I also authored WP-0124's placement and continuation studies.

## Objective and acceptance criteria

Retain the original text, first orders, fonts, footer and registration. Verify all fifteen printed page records, stream freshness against both earlier sets, and full registration in both directions for the stale copies.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0125/layout125.py` | `CASES`, `material()` and unchanged WP-0118 `reference` and `assess` |
| Added | `docs/research/WP-0125/layout125_test.py` | `Placements` geometry, strict reader and silent error controls |
| Added | `docs/research/WP-0125/layout.md` | Matched contrasts, registration proof and counterexamples |
| Added separately | Report path above | Author verification |

No materialized PDF, truth file or external change.

## Decisions and rationale

The near and inset_far top bands overlap. Copying the full box still fails because the columns differ. Far Maple illustrates the limit of observing one decimal. After the same LF and top 501, bottom 532 registers and bottom 540 fails despite exact text and valid syntax. The constructed control does not imply observed scores.

## Verification

| Check at the deliverable | Result | Evidence |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/layout125_test.py` | Eight tests passed. All 90 commands matched. Nominal extent [36, 38.4, 631.334, 699.4] points. No stream duplicates with WP-0122 or WP-0124. | `test_plan_and_text`, `test_printed_extents_and_pairing` |
| Same suite | 60 positive pages passed. Of 345 same-label comparisons, 31 matching placements passed and all 314 stale copies failed. All 6,000 grid trials agreed. Overlapping tops, wrong bottom, malformed restarts and merged orders gave the expected outcomes. | Remaining six `Placements` checks |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B -` with `layout125.material()`, `json.dumps(rows, indent=2, sort_keys=True)` plus final newline, `hashlib.sha256` and local link checks | PDF 10,944 bytes, JSON 11,889 bytes, all six memo destinations present | Digests below |
| `git diff --check 5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a HEAD`, `git diff --name-status 5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a HEAD`, `git status --short --branch` | Clean, three additions before report | [Pinned diff](https://github.com/jackgumpe/eledgercare/compare/5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a...466111ea7d153496a8dbe1cb45bbfc218d4b1e38) |

- PDF SHA-256 `5a8a85d82267f7f44951f868b1e386bdabb927c449039af09005e129ac4cf173`
- JSON SHA-256 `b80aa45234b1430da7f8185a18242ae4513bcb843e5180f44c53f57f5ea4a138`

## Review map

Compare [generation](../../../research/WP-0125/layout125.py), [the executable controls](../../../research/WP-0125/layout125_test.py) and [placement argument](../../../research/WP-0125/layout.md) with [WP-0124](../../../research/WP-0124/layout124.py) and [WP-0118 registration](../../../research/WP-0118/layout118.py).

## Risks, disagreements, and unfinished work

Only the in-memory PDF commands and constructed readings were checked. No raster generation, installed tokenizer, native model, GPU or prediction evaluation in this role. Shared pages and changing baselines across pairs limit interpretation. No observed benefit claimed.

## Handoff

Chair publishes unchanged, verifies remote objects and binds generated bytes and raster checks. Independent source review and a separate runtime release remain pending.
