# WP-0109 / 002 · Gate and up regression witnesses

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0109/002_2026-12-28_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/884cbfb762e964ea3fc8421e624cf98a1e590853/INDEX.md#L2704) and [assignment](../../../coordination/WP-0109/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and session ID exposed. Actual backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library
- **Publisher** Author committed locally. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T17:20:40Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0109-witnesses` in `/home/eledgercare/dev/eledgercare-worktrees/w109-systems`
- **Base** `884cbfb762e964ea3fc8421e624cf98a1e590853`
- **Deliverable** `404690f10583b1cbbf159c06932e1662921bf6df`
- **Previous report** None by this author in WP-0109
- **Related** [WP-0107 /006](https://github.com/jackgumpe/eledgercare/blob/54d3e1ea924a3cb18a81adb8bbe5a52bbc18a6a1/docs/agent-reports/eld-coordinator/WP-0107/006_2026-12-28_verification_eld-coordinator.md) and [WP-0108 /002](https://github.com/jackgumpe/eledgercare/blob/51ad0f493364171220c503f997e2ec14ba471e49/docs/agent-reports/eld-decoder-systems/WP-0108/002_2026-12-28_implementation_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The verifier checks 550 joint replay readings across 275 archived coordinates. All CPU tests passed. I authored the prior grid and diagnostic probes. This is author verification.

## Objective and acceptance criteria

Bind every custom gate and up reading to its original WP-0107 coordinate, expert and unsigned native and grid words. Reject malformed records. Return all actual candidate differences and set `passed` false if any differ.

## Change inventory

| Added path | Purpose |
| --- | --- |
| [docs/research/WP-0109/witnesses109.py](../../../research/WP-0109/witnesses109.py) | `targets()` and `verify(records)` |
| [docs/research/WP-0109/witnesses109_test.py](../../../research/WP-0109/witnesses109_test.py) | Coverage, corruption, type and mutation tests |
| `~/eLedgerCare-Speed/WP-0109/systems` | Private temporary and cache directories retained locally |

Only this report follows in the metadata commit.

## Decisions and rationale

Pin the full [WP-0107 archive](../../../research/WP-0107/evidence/trial-10.json) by SHA-256 and reload before verification. Each projection has 64 selected discrepancies in each natural window. Forced cases add 11 gate and 8 up coordinates. There are 219 distinct cases because 56 contain both projections. Keying by case alone loses those 56 observations.

Each coordinate requires exactly one reading from its single-projection arm and one from both. Removing each key from the expected set detects duplicates and omissions. The 139 gate, 136 up and 275 both readings exclude split replays and unaffected arms. Word equality uses integer bits, including signed zeros.

## Verification

Executed on the clean frozen deliverable with isolated scratch.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0109/systems/tmp"
python3 -I -B docs/research/WP-0109/witnesses109_test.py
python3 -I -B -S - <<'PY'
import sys
sys.path.insert(0, "docs/research/WP-0109")
import witnesses109 as w
records = []
for (case, stage), row in w.targets().items():
    native, old = row["actual"]
    for arm in (stage, "both"):
        records.append(dict(case=case, stage=stage, arm=arm, coordinate=row["coordinate"],
                            expert=row["expert"], native=native, previous_grid=old, candidate=old))
result = w.verify(records)
assert result.pop("differences") == records
assert result["matched"] == 0 and result["passed"] is False
print(result)
PY
git diff --check 884cbfb762e964ea3fc8421e624cf98a1e590853 HEAD
git status --short --branch
```

Five tests passed in 0.647 seconds. The mutation test retained the three changed words and matched 547 readings. The all-grid negative control failed all 550 and preserved every differing record. Damaged history, duplicate and missing rows, wrong bindings and type substitutions raised errors. Git checks were clean.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/884cbfb762e964ea3fc8421e624cf98a1e590853...404690f10583b1cbbf159c06932e1662921bf6df) and compare the historical group selection with [WP-0107 audit](../../../research/WP-0107/recount107.py).

## Risks, disagreements, and unfinished work

No live replay, GPU, model or timing. Selected historical differences cannot estimate overall accuracy or replace seven-stage checks. No disagreement arose.

## Handoff

`eld-owner-probe` /004 should verify the integrated capture against the actual stage and route tensors, including both records for overlapping cases. Only the chair can release the comparison.
