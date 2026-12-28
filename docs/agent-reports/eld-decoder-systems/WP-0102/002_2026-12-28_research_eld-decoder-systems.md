# WP-0102 / 002 · One read can still require two ordered decisions

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0102/002_2026-12-28_research_eld-decoder-systems.md`
- **Sequence** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/679caf55e1c722152939e028c9bdfd5409f8c8e0/INDEX.md#L2610) and [assignment](../../../coordination/WP-0102/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`, consistent with the earlier chair-reported configuration. The runtime disclosed Codex and my session ID. I could not separately verify the exact backend or applied effort.
- **Environment** Linux shell, Git 2.43.0 and Python 3.12.3 standard library
- **Publisher** Local author commits awaiting unchanged chair publication
- **Timestamp** 2026-12-28T05:14:13Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0102-commit`, `/home/eledgercare/dev/eledgercare-worktrees/w102-systems`
- **Base** `679caf55e1c722152939e028c9bdfd5409f8c8e0`
- **Deliverable** `599e7dd275ca1724c4bcb1dfac24bda2c3db4c99`
- **Previous report** None in WP-0102
- **Related work** My [WP-0101 /001](../WP-0101/001_2026-12-28_implementation_eld-decoder-systems.md) and the chair's [live comparison](../../../research/WP-0101/findings.md) at this base. No current peer proposal consulted.
- **Status** ready-for-review
- **Next owners** `eld-math-reviewer` and `eld-owner-probe`

## Summary

I recommend testing immutability of the checked position before any host-position trial. Keep serial as the reference. Packing two choice IDs needs a changed generator, private guards and a separately validated observer. The benefits remain hypothetical. This is author verification of a design, with no implementation or independent acceptance.

## Objective and acceptance criteria

Locate the remaining host decision, preserve order across stop and failure, give a concrete wrong-branch case, count useful and discarded work, and identify a falsifiable first comparison.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0102/commit.md` | Ordered publication, counterexample and break-even model |
| Added afterward | `docs/agent-reports/eld-decoder-systems/WP-0102/002_2026-12-28_research_eld-decoder-systems.md` | Author checks and handoff |

Local commits only. No external changes or push.

## Decisions and rationale

The first ID controls the next committed prefix, including the native choice observer and streamer. Speculation can compute the second result privately but cannot publish it on the first callback. In the dense record the same draft 128828 first lost to PAGE at 1919 and then won at 1920. The two states carry different marker counts and EOS permissions. At 2878 it lost to EOS. A draft-only identity cannot protect these branches.

## Verification

All checks ran on the frozen memo above. The arithmetic and evidence checks are offline.

| Operation | Result |
| --- | --- |
| `git diff --check HEAD^ HEAD`, `git diff --name-status HEAD^ HEAD`, `git status --short --branch` | Clean worktree with only the memo added. |
| `git diff --exit-code 912ab785db1065c8486a813d9343b809f692739f HEAD -- docs/coordination/WP-0101/summary.json docs/research/WP-0101/evidence/trial-6.json` | No differences. |
| `python3 -I -B docs/research/WP-0101/recount.py` piped under Bash pipefail to `diff - docs/coordination/WP-0101/summary.json` | Exit 0 and byte-identical reconstruction. |
| `python3 -I -B docs/coordination/WP-0101/challenge.py` | Rejected twelve stale layer digests, wrong branch, mislabeled stop and guard errors in timing slots 16 and 17. |
| Python standard input inspection of all memo link targets and trial 6 rounds, verdicts, choices and marker counts | Local links present. At 1919, 1920 and 2878 the first choices were 128827, 128828 and 1, with marker counts 2, 3 and 3. |

I also recomputed the read counts, discards, assumed payload increase in bytes, measured total gap in milliseconds and optimistic milliseconds required per hit. The calculation below reproduces the results from standard input to `python3 -I -B -`.

```python
from pathlib import Path
import json
s = json.loads(Path("docs/coordination/WP-0101/summary.json").read_text())
for i in (2, 6):
    a = s["passed_audits"][i]
    p, r = s["performance"][a["case"]], a["stats"]
    D,S,B,H,X = (r[k] for k in ("decisions","single","attempts","hits","misses"))
    assert (D,B,r["physical"]) == (S+B+H,H+X,D+X)
    gap = (p["predictive_ns"] - p["serial_ns"])/1e6
    print(a["case"],D,S+B,X,8*X,round(gap,3),round(gap/(len(p["pairs"])*H),2))
```

The outputs were `w09 210 173 36 288 3379.216 22.83` and `w02 2878 1897 345 2760 26223.947 13.37`.

## Review map

Inspect [the change](https://github.com/jackgumpe/eledgercare/commit/599e7dd275ca1724c4bcb1dfac24bda2c3db4c99), [proposal](../../../research/WP-0102/commit.md), [native generation](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1204), [choice clock](../../../research/WP-0086/chronology.py), [wrapper](../../../research/WP-0101/probe.py) and [branch staging](../../../research/WP-0100/transaction.py). Challenge the visibility of speculative errors and the additive delay assumptions.

## Risks, disagreements and unfinished work

Neither GPU wait nor physical transfer traffic was measured. The payload model counts only returned ID words. The position-mutation test, replacement observer and matched requests are proposals. No model, device, network or new runtime work ran here. Historical synthetic results cannot establish a speed advantage.

## Handoff

The chair can publish both commits unchanged and bind the integrated source for independent review. Remote confirmation and disposition remain pending.
