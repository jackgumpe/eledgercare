# WP-0105 / 003 · Which route errors can these fixtures expose?

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0105/003_2026-12-28_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/6f88915c7f76997014fe562efaa991ce95303530/INDEX.md#L2650) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort were not separately exposed here. |
| Execution environment | Linux shell, Python 3.12.10 standard library, Git 2.43.0. CUDA visibility empty throughout. |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T07:19:30Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0105-challenge` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w105-discovery` |
| Base revision | `6f88915c7f76997014fe562efaa991ce95303530` |
| Deliverable revision | `25127214076152d74bc26d5875c44aa56e8adf6b` |
| Previous report | None in WP-0105 |
| Related work | [WP-0104 device design](https://github.com/jackgumpe/eledgercare/blob/6f88915c7f76997014fe562efaa991ce95303530/docs/research/WP-0104/device.md). No current scheduling implementation reviewed. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 on the chair's integrated candidate |

## Summary

The 16 valid cases cover all 64 experts in **each paired row position** and all seven overlap sizes twice. Six malformed inputs test rejection. Integer payloads detected a missing inverse scatter, stale schedules and first-row overwrite. These are author checks of the synthetic inputs and their sensitivity.

## Objective and acceptance criteria

Under the [assignment](../../../coordination/WP-0105/assignment.md), provide independent, ordered Python data for singleton and paired scheduling. Exercise changes in membership and slot order, repeated expert IDs across rows, and a single invalid index or duplicate within one row. Keep the generator, checkpoint and device untouched.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0105/fixtures.py` | Public `cases()` and `invalid()` |
| Added in deliverable | `docs/research/WP-0105/fixtures_test.py` | Integer reference, simulated scatter and six tests |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0105/003_2026-12-28_research_eld-decoder-discovery.md` | Evidence and handoff |
| Reserved local scratch | `~/eLedgerCare-Speed/WP-0105/discovery` | Ensured private temporary and cache directory exists, observed mode 0700. No persistent test output required. |

## Decisions and rationale

Both functions return fresh insertion-ordered dictionaries of short names to one or two independent lists of six integers. Keep row order and gate slot order.

- `cases()` begins with `one` and `next`, then `apart`, `aligned`, `reverse`, `swap` and the ten partial overlaps `share1a` through `share5b`. There are 30 rows and 180 slots. For overlap $k$ between 1 and 5, the second six-ID window starts $6-k$ places later modulo 64. Their union spans $12-k$ consecutive IDs before permutation, so exactly $k$ coincide. The other four pairs give two disjoint and two fully shared cases.
- `invalid()` gives six cases, nine rows and 54 slots. Each shape has one negative ID, one upper-bound violation and one within-row duplicate in separate cases. All paired faults occur in the second row. Clamping −1 to 0 or 64 to 63 alone would yield a valid-looking row. Preserve the original rejection flag.
- For row $r$ and expert $e$, the synthetic payload $64r+e$ uniquely recovers both by division with remainder. Each expert occurs at most once within a valid row. Thus every two-slot exchange changes the ordered result under this payload, even when both slots share an expert. For example `aligned` starts both rows with expert 3, requiring 3 and 67. One scratch cell for expert 3 loses the retained 3. Disjoint pairs are the negative control for this overwrite.
- `aligned` to `reverse` leaves both expert sets unchanged and changes the second row's slot order. Stale replay from initial capture or the preceding call of the same shape fails the ordered comparison. Unordered comparisons miss the deliberately broken scatter.

## Verification

The checkout was clean on entry. I ran these commands after the implementation commit.

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' TMPDIR="$HOME/eLedgerCare-Speed/WP-0105/discovery"
export XDG_CACHE_HOME="$TMPDIR" PYTHONDONTWRITEBYTECODE=1
base=6f88915c7f76997014fe562efaa991ce95303530
candidate=25127214076152d74bc26d5875c44aa56e8adf6b
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
python3.12 -I -B docs/research/WP-0105/fixtures_test.py -v
python3.12 -I -B - <<'PY'
from collections import Counter
from itertools import chain, combinations
import os, runpy
assert os.environ["CUDA_VISIBLE_DEVICES"] == ""
f = runpy.run_path("docs/research/WP-0105/fixtures.py")
good, bad = f["cases"](), f["invalid"]()
pairs = [rows for rows in good.values() if len(rows)==2]
common = Counter(sum(e in y for e in x) for x,y in pairs)
coverage = [len(set(chain.from_iterable(side))) for side in zip(*pairs)]
valid = lambda row: len(set(row)) == 6 and all(e in range(64) for e in row)
assert all(valid(row) for rows in good.values() for row in rows)
assert all(sum(not valid(row) for row in rows) == 1 for rows in bad.values())
assert coverage == [64,64] and common == {k:2 for k in range(7)}
assert sum(len(rows) for rows in good.values()) == 30
print("valid",len(good),"invalid",len(bad),"coverage",coverage,"overlap",sorted(common.items()))
# Distinct input rows make even a swap of two slots sharing an ID observable.
count = 0
for rows in good.values():
    payload = [(r,e) for r,row in enumerate(rows) for e in row]
    for i,j in combinations(range(len(payload)),2):
        swapped = payload.copy()
        swapped[i],swapped[j] = swapped[j],swapped[i]
        assert sorted(payload) == sorted(swapped) and swapped != payload
        count += 1
assert count == 2*15+14*66
print("detectable slot swaps",count)
PY
git status --porcelain
```

Exit zero. Only the two implementation files appeared in the diff. All six tests passed, covering structure, ownership, negative controls, omitted scatter, stale replay and discard. The additional check found coverage [64, 64], overlap frequencies [2, 2, 2, 2, 2, 2, 2] and all $2\binom{6}{2}+14\binom{12}{2}=954$ individual slot swaps detectable. The working tree remained clean.

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/6f88915c7f76997014fe562efaa991ce95303530...25127214076152d74bc26d5875c44aa56e8adf6b), especially `_row`, `scatter` and `test_first_row_after_discard`. On integration compare both blobs and omit the author-only HEAD check. Check that the consumer distinguishes slot output for each row, resets captured IDs on replay, rejects invalid original routes before use and compares every returned intermediate.

## Risks, disagreements, and unfinished work

The integer model gives distinct outputs by construction. Real projections can coincide. These checks do not establish BF16 equality, device safety, absence of host reads, graph capture or speed. No PyTorch, Triton, model, installation, GPU or live scheduling checks were performed. Separate independent review and release remain necessary.

## Handoff

The chair may publish both commits unchanged and bind /004 to the integrated source. Remote publication and confirmation remain pending.
