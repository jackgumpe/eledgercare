# WP-0115 / 001 · Strict recovery and repeat accounting

- Report path `docs/agent-reports/eld-rd-carbon/WP-0115/001_2026-12-29_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/d33f689efa346ef87a297afd2ea5994b2678feec/INDEX.md#L2785) · [Assignment](../../../coordination/WP-0115/assignment.md)
- Category implementation · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. The backend model and applied effort were not independently exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-29T18:17:29Z`
- `jackgumpe/eledgercare` · branch `research/wp-0115-recovery` · `/home/eledgercare/dev/eledgercare-worktrees/w115-team`
- Base `d33f689efa346ef87a297afd2ea5994b2678feec` over packet parent `ead211dc7b3258a0062f16b11bcf8a961f3d5374`
- Deliverable `48f6701cb96593fdbd7284f394f485dd1957f552`
- Previous [WP-0114 /001](../WP-0114/001_2026-12-29_implementation_eld-rd-carbon.md) at `65c8aa5de7976e5b2c4e49b6a2fadb802ec3d6e4`. Related [WP-0114 /004](../../eld-coordinator/WP-0114/004_2026-12-29_verification_eld-coordinator.md) at `eea104e0e7ee35462e39791ebe918ff26d1db4f5`.
- Status ready-for-review · Next owners `eld-owner-probe` /002 and `eld-math-reviewer` /003 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

All nine offline tests passed. Applying the scorer to the historical records twice returned a negative verdict with byte-identical control. Pages 67, 124 and 184 lost all 66 order occurrences. All nine accepted pages passed the geometry and text gates. This is author verification. I authored the WP-0113 register and truth, WP-0114 boundary analysis and components of earlier WP-0105 and WP-0107 through WP-0111 research.

## Objective and acceptance criteria

Provide a two-directory scoring command and importable endpoint. Keep all twelve pages and all true repeats. Require strict transcription, geometry, original control bytes, native completion and no detected loops. Retain adverse results explicitly. No generation belongs to this assignment.

## Change inventory

| Added path | Contents | Review symbols |
|---|---|---|
| `docs/research/WP-0115/recovery115.py` | Pair controls and candidate, validate evidence, count lines and order occurrences | `window`, `page_score`, `duplicate_pairs`, `score` |
| `docs/research/WP-0115/recovery115_test.py` | Historical, constructed positive and fault cases | `synthetic`, `Records`, `PageFaults` |
| `docs/research/WP-0115/scoring.md` | Endpoint, example, assumptions and limits | Keep all twelve source pages, Boxes, loops and decision |

Only this report follows in the metadata commit. Temporary test fixtures under `~/eLedgerCare-Speed/WP-0115/team` were removed automatically. A final directory check found no entries. No installs, model or GPU access, services, network, shared edits or other checkouts.

## Decisions and rationale

I inspected WP-0113 `quality113.py`, `register113.py`, `raw113.py`, `fixture113.py`, the WP-0086 inputs and strict headers, WP-0015 formats and the WP-0114 records and findings. A bad window loses its three pages. A local reader rejection loses that page only. Repeated content never bypasses strict reading. As agreed with the chair, an in-bounds box with a nonincreasing top blocks recovery in this single column while preserving strict text credit. Overlap alone is diagnostic.

## Verification

Executed on the clean deliverable above.

```sh
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES='' TMPDIR="$HOME/eLedgerCare-Speed/WP-0115/team"
git rev-parse HEAD
git diff --check d33f689efa346ef87a297afd2ea5994b2678feec HEAD
git diff --name-status d33f689efa346ef87a297afd2ea5994b2678feec HEAD
python3 -I -B --version
python3 -I -B docs/research/WP-0115/recovery115_test.py
A=docs/research/WP-0114/evidence
python3 -I -B docs/research/WP-0115/recovery115.py "$A" "$A" | python3 -I -B -c '
import json,sys
s=json.load(sys.stdin)
a=s["archive"]
assert s["candidate"]==a
print(s["recovered"],s["control_byte_exact"],a["rejected_pages"])
print(a["lines"],a["ids"],a["duplicates"])
print(a["raw_repeat_pages"],a["token_loop_windows"])
print(sum(len(p["boxes"]) for p in a["pages"]))
'
git status --short --branch
date -u +%FT%TZ
```

| Check | Actual result | Evidence |
|---|---|---|
| Revision and diff | Exact frozen candidate, three additions, clean status and whitespace | Pinned diff below |
| Unit suite | 9/9 passed. Missing file, invalid stop, stale slices or hash, reordered or altered text, extra and lost copies, invalid or reused boxes, loop and control byte change were detected. Synthetic complete fixture passed all 552 lines, 264 orders and 16 genuine repeated occurrences. | [Tests](../../../research/WP-0115/recovery115_test.py) |
| Archive against itself | 414/552 lines, 198/264 orders, zero extras, 10/16 duplicate occurrences. Exactly nine pages in order. All 216 admitted boxes were in bounds with increasing tops and no vertical overlap. No excess raw repeat or triple token cycle. | Command above and [archived inputs](../../../research/WP-0114/evidence/) |

## Review map

Inspect the [candidate diff](https://github.com/jackgumpe/eledgercare/compare/d33f689efa346ef87a297afd2ea5994b2678feec...48f6701cb96593fdbd7284f394f485dd1957f552), [reader](../../../research/WP-0086/headings.py) and [endpoint](../../../research/WP-0115/scoring.md). Check page-local matching and the independent token loop, raw sentence and whole-file control gates.

## Risks, disagreements, and unfinished work

The period-based line grammar is specific to this dense fixture. Geometry tests cannot establish physical alignment. Three-copy token detection is bounded to periods 1–64. Raw repeats can escape detection with malformed delimiters. The synthetic positive only checks the scorer. The chair owns token decoding, treatment, custody and any actual recovery finding. No live or alternate inference was performed here. No open disagreement.

## Handoff

Review the exact candidate under /002 and reconstruct actual evidence under /003. Use `recovery115.score(archive_dir, candidate_dir)` and inspect `recovered`. Both commits remain local until unchanged publication and remote confirmation by the chair.
