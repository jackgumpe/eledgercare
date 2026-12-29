# WP-0113 / 002 · Page-bound order and transcription scoring

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0113/002_2026-12-29_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3/INDEX.md#L2759) and [assignment](../../../coordination/WP-0113/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and session exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library, CUDA hidden
- **Publication** Author committed locally. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-29T05:58:02Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0113-occurrences` in `/home/eledgercare/dev/eledgercare-worktrees/w113-systems`
- **Base** `70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3`
- **Deliverable** `6d2a8cc24bf0809be05ea81b948314cae6811e72`
- **Previous report** None by this author in WP-0113
- **Related** [WP-0086 /004](https://github.com/jackgumpe/eledgercare/blob/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3/docs/agent-reports/eld-coordinator/WP-0086/004_2026-12-24_verification_eld-coordinator.md) and [WP-0111 /006](https://github.com/jackgumpe/eledgercare/blob/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3/docs/agent-reports/eld-coordinator/WP-0111/006_2026-12-28_verification_eld-coordinator.md)
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The scorer preserved all 444 occurrences in my generated control. A moved repetition registered a missing order and an extra order despite perfect global counts. This is author verification on generated records. I previously authored the Eleven observer and worked separately from the WP-0113 fixture and clock authors.

## Objective and acceptance criteria

Return pure JSON-safe transcription, anchor, ID order and occurrence metrics, with page detail and quarter and density summaries. Score imperfect text and reject malformed inputs. Keep agreement between engines separate.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0113/quality113.py` | `accuracy(doc, truth)` and scoring helpers |
| Added | `docs/research/WP-0113/quality113_test.py` | Generated records and eight test groups |
| Added separately | Report path above | Author checks |

No external changes.

## Decisions and rationale

Follow the [earlier word rule](../../../research/WP-0086/grading.py). Sum page Levenshtein distances and divide by all reference words for word error rate. Literal scoring folds whitespace only. An owned page contains its unique label twice and no other page label.

For each page and ID, match the smaller of its expected and observed counts. The two nonnegative remainders give missed and extra copies. Summing over disjoint page and ID pairs counts each once. The inventory lists page numbers with multiplicity. Repetition groups use the broadest location span of each repeated truth ID. Page order tests catch local permutations. The global counters intentionally ignore location and can cancel across groups.

## Verification

Executed against the frozen deliverable in the assigned worktree.

```bash
export CUDA_VISIBLE_DEVICES=''
python3 -I -B docs/research/WP-0113/quality113_test.py -v
git diff --check 70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3 HEAD
git diff --name-status 70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3 HEAD
git status --short --branch
python3 -I -B - <<'PY'
import random, sys
sys.path.insert(0, "docs/research/WP-0113")
from quality113_test import records, accuracy
rng = random.Random(113)
for trial in range(20):
    d, t = records()
    expect = [(row["page"], line[0].split()[1]) for row in t for line in row["lines"][1:-1]]
    seen = []
    for n, code in expect:
        if rng.randrange(6):
            seen.append((n if rng.randrange(4) else rng.randint(1,192), code))
        if rng.randrange(6) == 0:
            seen.append((n, code))
    for p in d["pages"]:
        p["output"]["text"] = " ".join(c for n,c in seen if n == p["source_page"])
    left = expect.copy()
    for event in seen:
        if event in left:
            left.remove(event)
    q = accuracy(d,t)
    assert (q["missing_ids"], q["matched_ids"], q["extra_ids"]) == (len(left),444-len(left),len(seen)-444+len(left))
    for group in [q["quarters"], q["density"].values()]:
        for key in ("words","edits","missing_ids","extra_ids","matched_ids","repeated_missing_ids","repeated_extra_ids"):
            assert sum(r[key] for r in group) == q[key]
print("20 mixed-fault trials passed")
PY
```

All eight groups passed, including 13 malformed inputs. Generated truth had 2,100 words and 429 codes, with four within-page, four across-page and seven across-window repeated codes. Removing one copy in each group gave exactly three misses, nine word edits and zero extras. Punctuation and case alone lost literal credit while preserving normalized words. Twenty additional mixed-fault trials agreed with one-at-a-time removal and group totals. Diff checks clean, only both source files added.

## Review map

Inspect the [frozen changes](https://github.com/jackgumpe/eledgercare/compare/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3...6d2a8cc24bf0809be05ea81b948314cae6811e72), particularly `_page`, `_inventory`, `_summary` and the cross-quarter move.

## Risks, disagreements, and unfinished work

Each standalone numeric word is treated as a code because only order IDs have digits in truth. An invented number can coincide with a missed code on the same page. Word and ID tests cannot certify field binding, box accuracy or which identical copy survived. The scorer trusts output text. Raw parsing, digest linkage and span provenance belong to the harness.

## Handoff

Review against the integrated fixture and source before any live release. I did not use another author's generated register or run a model, benchmark or GPU.
