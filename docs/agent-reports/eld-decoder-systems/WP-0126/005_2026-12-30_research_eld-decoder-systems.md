# WP-0126 / 005 · Four vertical placements and an offset control

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0126/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/01c127ff1201e435889f7dc8862df8a973b864a6/INDEX.md#L2950) and [assignment](../../../coordination/WP-0126/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c` verified via `printenv CODEX_THREAD_ID`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. GPT-6 family exposed. Actual serving variant and effective effort unexposed.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden for fixture work
- **Publication** Local commits only. Unchanged publication and remote verification pending with `eld-coordinator`.
- **Timestamp** 2026-12-30T16:17:37Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0126-layout` at `/home/eledgercare/dev/eledgercare-worktrees/w126-layout`
- **Base** `01c127ff1201e435889f7dc8862df8a973b864a6`
- **Deliverable** `5b3e6d57959d049b3b6a3534c5827a3d4427d085`
- **Previous report** First by this author in WP-0126
- **Related** [WP-0125 /005](https://github.com/jackgumpe/eledgercare/blob/db2b32ba6b793fd004a128f2c67adaf1f8b2cb47/docs/agent-reports/eld-decoder-systems/WP-0125/005_2026-12-30_research_eld-decoder-systems.md) and [WP-0125 /003](https://github.com/jackgumpe/eledgercare/blob/01c127ff1201e435889f7dc8862df8a973b864a6/docs/agent-reports/eld-coordinator/WP-0125/003_2026-12-30_verification_eld-coordinator.md)
- **Status** ready-for-review
- **Next owners** `eld-coordinator` for integration, `eld-owner-probe` /001 for source review and `eld-math-reviewer` /002 for outcome reconstruction

## Summary

Five new windows preserve Cedar and Pine byte for byte from the two WP-0125 inset windows. Only the two commands placing Maple order 703 differ. This is author verification. I also authored WP-0125's placements and serial work analysis.

## Objective and acceptance criteria

Vary the first baseline of Maple 703 at left 174, then isolate a 102-point horizontal shift at baseline 424. Preserve all wording and scoring. Verify five distinct windows, seven page streams, printed extents and rejection of stale geometry in both directions.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0126/layout126.py` | `CASES`, `material()` and WP-0118 `reference` and `assess` bindings |
| Added | `docs/research/WP-0126/layout126_test.py` | `Placements` archive comparisons and strict reader controls |
| Added | `docs/research/WP-0126/layout.md` | Matched contrasts, proof, examples and decision boundaries |
| Added separately | Report path above | Author verification |

No persistent fixture files, external services or remote changes.

## Decisions and rationale

The four target tops differ by 20 points, exceeding the combined 16-point tolerance. The offset control preserves the top but changes the column. The stale-box checks substitute only the following order to keep earlier archives' different footers from confounding the measurement.

## Verification

| Check at the deliverable | Result | Evidence |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/layout126_test.py -v` | Ten tests passed. All 90 commands match, with nominal bounds [48, 38.4, 631.334, 699.4]. No new window repeats any of 18 archived triplets from WP-0118, 0119, 0122, 0124 or 0125. | Plan, paired differences, stream and extent checks |
| Same suite | 60 positive pages passed. Of 615 directed same-label comparisons, 95 matching placements passed and 520 stale copies failed. All 7,000 grid trials matched. Offset, incorrect bottom, malformed restart and merged order controls gave expected outcomes. | Remaining six `Placements` tests |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B -` with `layout126.material()`, `json.dumps(rows, indent=2, sort_keys=True)` plus final newline, `hashlib.sha256` and local link checks | PDF 10,950 bytes, JSON 11,873 bytes. Eight local memo destinations present. | Digests below |
| `git diff --check 01c127ff1201e435889f7dc8862df8a973b864a6 HEAD`, `git diff --name-status 01c127ff1201e435889f7dc8862df8a973b864a6 HEAD`, `git status --short --branch` | Clean, three additions before report | [Pinned diff](https://github.com/jackgumpe/eledgercare/compare/01c127ff1201e435889f7dc8862df8a973b864a6...5b3e6d57959d049b3b6a3534c5827a3d4427d085) |

- PDF SHA-256 `4a1daa094ba73c195de3f31c538c151afc2e3a82958112643fbf8e2814f318b2`
- JSON SHA-256 `426bed9374e844ca0a99528b8fe4bc5a25bf3257d09510551ccd7d32713233ef`

## Review map

Compare [generation](../../../research/WP-0126/layout126.py), [checks](../../../research/WP-0126/layout126_test.py) and [derivation](../../../research/WP-0126/layout.md) against [the earlier recipe](../../../research/WP-0125/layout125.py) and [registration](../../../research/WP-0118/layout118.py).

## Risks, disagreements, and unfinished work

The checks use in-memory PDF commands, nominal font metrics and constructed readings. No rendering, tokenizer, model, device or live outcome checks in this role. Shared flanking pages limit independence. No empirical rescue or eligibility claim.

## Handoff

Chair publishes unchanged and verifies remote identity. Chair binds rendered inputs and the separate historical control. Independent source review and runtime release remain pending.
