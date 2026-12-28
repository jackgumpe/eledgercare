# WP-0102 / 001 · Which position checks can move?

- Report path `docs/agent-reports/eld-rd-carbon/WP-0102/001_2026-12-28_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/679caf55e1c722152939e028c9bdfd5409f8c8e0/INDEX.md#L2609) · [Assignment](../../../coordination/WP-0102/assignment.md)
- Research · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a` · requested `gpt-6.3-astra` at `max`, actual provider model and applied effort separately unexposed
- Local Bash · Git 2.43.0 · Python 3.12.3 standard library · `2026-12-28T05:18:18Z`
- `jackgumpe/eledgercare` · `research/wp-0102-order` · `/home/eledgercare/dev/eledgercare-worktrees/w102-team`
- Base `679caf55e1c722152939e028c9bdfd5409f8c8e0` over common parent `d1929b2dded6cd6acc4e303424b4123cfc6bf819`
- Deliverable `32da58af2e583e9fd7c620e9b5e9e79ac11376b9`
- Previous report [WP-0099 /001](../WP-0099/001_2026-12-27_research_eld-rd-carbon.md) · Related [WP-0101 /004](../../eld-coordinator/WP-0101/004_2026-12-28_verification_eld-coordinator.md) at base
- Status ready-for-review · Next owner `eld-owner-probe` · Unchanged publication by `eld-coordinator` pending

## Summary

My first choice is a checked host position subject to base tensor immutability. The observed counts motivate a paired comparison. This author check finds no evidence of an actual corrupt tensor or measured saving.

## Objective and acceptance criteria

Identify the source dependencies, compare immediate host checks to deferred device observations, challenge safety, reconstruct useful and discarded work and specify a falsifiable experiment. CPU discussion only.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0102/order.md` | Invariant, alternatives and decision |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0102/001_2026-12-28_research_eld-rd-carbon.md` | Checks and attribution |

Only local commits. No network operation, provider changes, GPU use, inference or shared edits.

## Decisions and rationale

Keep both wrapper reads, all per-layer length checks and native callbacks. The alternative batches evidence at a cost and permits work after a fault. Device safety during that delay remains unproved.

## Verification

Inspected the generator, wrapper, two-row transaction, DASH position consumers and expert loop at the base. Ran the following at the deliverable.

```bash
set -eo pipefail
git diff --check HEAD^ HEAD
git diff --name-status HEAD^ HEAD
python3 -I -B docs/research/WP-0101/recount.py | diff - docs/coordination/WP-0101/summary.json
python3 -I -B docs/coordination/WP-0101/challenge.py
```

All passed. Only the memo was added. The reconstructed WP-0101 summary matched byte for byte. The historical challenge rejected twelve stale layer digests, one wrong stage, one mislabeled stop and two simulated timing discrepancies. Slot 16 is an inconclusive control and 17 a candidate difference.

```bash
python3 -I -B - <<'PY'
import json
x = json.load(open("docs/coordination/WP-0101/summary.json"))
for a in x["passed_audits"]:
    if a["k"] != 1:
        continue
    s = a["stats"]
    d,b,h = map(s.get, ("decisions","attempts","hits"))
    assert (d-h,d+b-h) == (s["rounds"],s["physical"])
    pairs = x["performance"][a["case"]]["pairs"]
    gap = sum(r["predictive"]["ns"]-r["serial"]["ns"] for r in pairs)
    print(a["case"], d-h, d+b-h, 25*b, 11*(d+b-h), round(gap/(1e6*25*b*len(pairs)),3))
p = 895
lengths = [p] + [p+1+j for i in range(12) for j in (0,1)]
for fault in range(-1,25):
    samples = [p+int(i==fault) for i in range(25)]
    host = all(lengths[i] == p+1+(i-1)%2 for i in range(1,25)) and lengths[0]==p
    old = all(lengths[i] == samples[i]+1+(i-1)%2 for i in range(1,25)) and lengths[0]==samples[0]
    deferred = host and all(v==p for v in samples)
    assert host and old == deferred == (fault==-1)
print("clean + 25 single-site faults passed")
PY
```

The output lists rounds, physical rows, extra position reads, routed count reads and break-even milliseconds per removed read.

```text
w09 173 246 1825 2706 0.463
w02 1897 3223 33150 35453 0.396
clean + 25 single-site faults passed
```

The fault exercise changes one observed value while holding lengths fixed. The old and deferred predicates rejected each mutation. Host length checks alone accepted every one. This tests predicates only. No Torch implementation, device fault injection or timing trial ran.

## Review map

Inspect the [memo](../../../research/WP-0102/order.md) and [exact diff](https://github.com/jackgumpe/eledgercare/compare/679caf55e1c722152939e028c9bdfd5409f8c8e0...32da58af2e583e9fd7c620e9b5e9e79ac11376b9). Compare [dual](../../../research/WP-0100/transaction.py#L44-L86), [call](../../../research/WP-0101/probe.py#L105-L149) and [cost reconstruction](../../../coordination/WP-0101/verification.md) at base.

## Risks, disagreements, and unfinished work

The original check samples the base, never the incremented argument. A transient error between observations could escape all three designs. A removed wait may reappear at expert dispatch. The paired trial is proposed only.

## Handoff

Review the immutability premise and safe failure boundary at the integrated freeze. Local commits return to the chair for unchanged publication and remote verification. No independent acceptance or release claimed.
