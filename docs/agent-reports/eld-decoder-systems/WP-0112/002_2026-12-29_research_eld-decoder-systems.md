# WP-0112 / 002 · Scheduling shared work during validation

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0112/002_2026-12-29_research_eld-decoder-systems.md`
- **Reservation** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/d1ce7cf62696238dbef58d4bce972023ac32baba/INDEX.md#L2744) and [assignment](../../../coordination/WP-0112/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and session exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library, CUDA hidden
- **Publisher** Author committed locally. Unchanged publication and remote verification by `eld-coordinator` pending.
- **Timestamp** 2026-12-29T05:09:08Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0112-overlap` in `/home/eledgercare/dev/eledgercare-worktrees/w112-systems`
- **Base** `d1ce7cf62696238dbef58d4bce972023ac32baba`
- **Deliverable** `dcafe3a168aeb61ed9c60a224fa19b2d7a233b55`
- **Previous report** None by this author in WP-0112
- **Related** [WP-0111 /006](https://github.com/jackgumpe/eledgercare/blob/d1ce7cf62696238dbef58d4bce972023ac32baba/docs/agent-reports/eld-coordinator/WP-0111/006_2026-12-28_verification_eld-coordinator.md) and [WP-0103 /004](https://github.com/jackgumpe/eledgercare/blob/d1ce7cf62696238dbef58d4bce972023ac32baba/docs/agent-reports/eld-coordinator/WP-0103/004_2026-12-28_verification_eld-coordinator.md)
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /005 and `eld-math-reviewer` /006

## Summary

One early group ties full submission in the example and finishes draining a rejected route nine ticks earlier. A higher setup cost alone reverses the comparison with Eleven. This is author verification of a first independent proposal. I did not consult peer proposals. I authored the WP-0105 grid, later diagnostic controls and WP-0111 observer.

## Objective and acceptance criteria

Compare a familiar asynchronous transfer with bounded early submission. Give a decision rule and a reproducible reversal, preserving the longer synthetic register as the first future check.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0112/overlap.md` | Dependency argument, cut rule, failure and test |
| Added separately | Report path above | Author evidence |

No external changes.

## Decisions and rationale

Only pure shared work can start before the signed-ID verdict. Advancing submission can shorten a valid join and lengthen invalid cleanup. The cut trades these times under fixed service assumptions. Counts from a different decoder cannot establish either duration.

## Verification

Executed at the deliverable with `CUDA_VISIBLE_DEVICES=''` from the assigned worktree.

```bash
sed -n '/^```python$/,/^```$/p' docs/research/WP-0112/overlap.md | sed '1d;$d' | python3 -I -B
python3 -I -B - <<'PY'
from itertools import product
from pathlib import Path
exec(Path("docs/research/WP-0112/overlap.md").read_text().split("```")[1][6:])
for D, E, V in product(range(17), range(6), range(10)):
    t, b = zip(*(cut(k,D,E,V) for k in range(4)))
    assert list(t) == sorted(t, reverse=True) and list(b) == sorted(b)
def reject(ids):
    mask = 0
    for j, x in enumerate(ids, 1):
        if not 0 <= x < 64 or (1 << x) & mask:
            return j
        mask |= 1 << x
    return 0
assert reject([5,3,5,7,8,9]) == 3 and cut(1)[1] == 10
assert reject([5,3,6,7,8,9]) == 0
for ids in product((-1,0,1,2,3,4,63,64), repeat=6):
    assert bool(reject(ids)) == (min(ids)<0 or max(ids)>63 or len(set(ids))!=6)
print("1020 toy settings, 262144 routes, duplicate rejection and valid follow-up passed")
print("microseconds", 231.715*1e4/67155)
PY
git diff --check d1ce7cf62696238dbef58d4bce972023ac32baba HEAD
git diff --name-status d1ce7cf62696238dbef58d4bce972023ac32baba HEAD
git status --short --branch
```

Both executions returned `(22, 7) [(22, 7), (19, 10), (19, 14), (19, 19)] (23, 14)`. All 1,020 toy settings passed monotonicity. The bit mask matched range and set checks across 262,144 tuples. Duplicate at position three rejected, next valid tuple passed. The 1% target converts to 34.5045 microseconds per call. Diff clean, memo only, worktree clean.

## Review map

Inspect the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/d1ce7cf62696238dbef58d4bce972023ac32baba...dcafe3a168aeb61ed9c60a224fa19b2d7a233b55), especially `cut`, against the linked replay and shared branch.

## Risks, disagreements, and unfinished work

Transfer contention, graph lifetimes, synchronous failure delivery and hook purity remain open. CPU predicate tests cannot establish actual device recovery. No runtime edits, model, GPU or benchmark under discussion-only authority.

## Handoff

Reviewers should reconstruct the proof and challenge the wrapper assumptions at the chair's integration freeze. Return alternatives to Jack before selection. No execution release follows.
