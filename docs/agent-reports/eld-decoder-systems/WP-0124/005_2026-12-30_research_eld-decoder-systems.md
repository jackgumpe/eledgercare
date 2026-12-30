# WP-0124 / 005 · Five placements for the matched newline comparison

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0124/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/19d06e1346b28462936988fc0d0ef42499bf46a2/INDEX.md#L2912) and [assignment](../../../coordination/WP-0124/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, fresh native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c` on `/root/layout`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. GPT-6 family exposed. Exact served model and effective effort unexposed.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden for Python checks
- **Publication** Local commits only. Unchanged publication and remote verification pending with `eld-coordinator`.
- **Timestamp** 2026-12-30T03:29:55Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0124-layout` at `/home/eledgercare/dev/eledgercare-worktrees/w124-layout`
- **Base** `19d06e1346b28462936988fc0d0ef42499bf46a2`
- **Deliverable** `844966182f98064bd5f8a57745933ee19b1cc779`
- **Previous report** First for this author in WP-0124
- **Related** [WP-0122 /005](https://github.com/jackgumpe/eledgercare/blob/19d06e1346b28462936988fc0d0ef42499bf46a2/docs/agent-reports/eld-decoder-systems/WP-0122/005_2026-12-30_research_eld-decoder-systems.md) and [WP-0123 /003](https://github.com/jackgumpe/eledgercare/blob/19d06e1346b28462936988fc0d0ef42499bf46a2/docs/agent-reports/eld-coordinator/WP-0123/003_2026-12-30_verification_eld-coordinator.md)
- **Status** ready-for-review
- **Next owners** `eld-coordinator` for integration, `eld-owner-probe` /001 for source and `eld-math-reviewer` /002 for outcomes

## Summary

Five three-page prompts have nine distinct page streams. All five Maple streams differ. Strict reading preserved exact text on the constructed stale copies, while the existing registration test rejected all 104 misplaced copies. This is author verification. The same role's prior session authored the WP-0122 recipe and earlier registration.

## Objective and acceptance criteria

Keep all WP-0122 text, fonts, first orders and footers. Move only the following orders to the prescribed placements. Verify printed extents, pairing, freshness against WP-0122, correct registration and rejection of stale coordinates in memory.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0124/layout124.py` | `CASES`, `material()` and direct WP-0118 `reference` and `assess` bindings |
| Added | `docs/research/WP-0124/layout124_test.py` | `Placements` stream, geometry and strict reading controls |
| Added | `docs/research/WP-0124/layout.md` | Matched contrasts, proof, example, counterexample and falsifiers |
| Added separately | Report path above | Author verification |

No materialized files outside these additions, external services or remote changes.

## Decisions and rationale

Far and offset have identical top targets. Moving Maple 703 right by 60 points leaves a stale top plausible while making the prior left fail the eight-point tolerance. The combined registration verdict distinguishes these placements. Both inset placements also change the common baseline relative to the ordinary pair. Comparing across the two pairs cannot attribute a change to the left alone.

## Verification

All checks below used the deliverable above.

| Command or operation | Result | Evidence |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/layout124_test.py` | Six tests passed. All 90 PDF commands matched. Nine distinct streams share none with the eight distinct WP-0122 streams. Nominal extents lie within [48, 38.4, 589.334, 699.4] points. | `test_plan_and_text`, `test_printed_extents_and_pairing` |
| Same suite, constructed strict reads | 60 positive pages passed both checks. Of 135 directed same-label pairs, 31 matched and 104 stale copies failed registration despite passing text. Each of 15 malformed restarts failed reading and each of 15 merged pairs failed registration. All 6,000 edge trials matched the six bands. | Other four `Placements` tests |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B -` with in-memory `layout124.material()`, `json.dumps(rows, indent=2, sort_keys=True)` plus final newline, and `hashlib.sha256` | PDF 10,936 bytes and JSON 11,889 bytes. Same-label equality count 31 among the fresh rows. | Digests below |
| `git diff --check 19d06e1346b28462936988fc0d0ef42499bf46a2 HEAD`, `git diff --name-status 19d06e1346b28462936988fc0d0ef42499bf46a2 HEAD`, `git status --short --branch` | No whitespace errors, three additions, clean branch before report | [Pinned diff](https://github.com/jackgumpe/eledgercare/compare/19d06e1346b28462936988fc0d0ef42499bf46a2...844966182f98064bd5f8a57745933ee19b1cc779) |

- PDF SHA-256 `8cf70d500a5a2ec031f6485c5d257d0eb3974288ebb2e20a2f04e4652c237033`
- JSON SHA-256 `e3f1aad2e0be7814b5807934d00e2692c2d00e98b0217ec349ae83965893611f`

## Review map

Compare [generation](../../../research/WP-0124/layout124.py) and [controls](../../../research/WP-0124/layout124_test.py) with the [old recipe](../../../research/WP-0122/layout122.py), [registration](../../../research/WP-0118/layout118.py) and [placement argument](../../../research/WP-0124/layout.md). The checks project constructed data through WP-0115 and the strict reader.

## Risks, disagreements, and unfinished work

Repeated streams limit independence. Matching or different printed coordinates alone cannot establish a token conflict or its absence. No renderer, installed tokenizer, GPU, inference, live guard or timing checks in this role. Nominal rectangles do not measure ink. The historical moved window stays separate.

## Handoff

The coordinator publishes unchanged commits, verifies remote identity and binds the generated bytes and raster checks. Independent source review and the separate runtime release remain pending. No inference authorized by this report.
