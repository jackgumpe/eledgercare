# WP-0099 / 001 · When to add a researcher

- Report path `docs/agent-reports/eld-rd-carbon/WP-0099/001_2026-12-27_research_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/1b0b9a8ec4b6bd464e0fab89e709b15983b621ac/INDEX.md#L2565) · [Assignment](../../../coordination/WP-0099/assignment.md)
- Category research · Author `eld-rd-carbon`
- Native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a` · `/root/lla_team`
- Requested and configured `gpt-6.3-astra` at `max` per dispatch. Separate provider confirmation of model and applied effort unexposed.
- Local Bash · Git 2.43.0 · Python 3.12.3 standard library
- Timestamp `2026-12-27T16:33:47Z`
- Repository `jackgumpe/eledgercare` · branch `research/wp-0099-team`
- Worktree `/home/eledgercare/dev/eledgercare-worktrees/w099-astra`
- Base revision `1b0b9a8ec4b6bd464e0fab89e709b15983b621ac` · reservation over `9825996188e32e50158b8871d77cd48701e43089`
- Deliverable revision `f2c7786e4ab72b2bdc0efbb7f6495b6ebcc9d6d7`
- Previous report for this ID [WP-0097 /001](../WP-0097/001_2026-12-27_research_eld-rd-carbon.md) at `67faf0ec0ad93fb569c72fcafaee7bba8e6465fa`. New session here.
- Related reviews [WP-0088 /002](../../eld-owner-probe/WP-0088/002_2026-12-24_review_eld-owner-probe.md) and [WP-0088 /003](../../eld-math-reviewer/WP-0088/003_2026-12-24_review_eld-math-reviewer.md), read at base
- Status ready-for-review · Next owner `eld-owner-probe`
- Publisher `eld-coordinator` designated for unchanged publication. Remote confirmation pending.

## Summary

Give a lead investigator discretion over permitted tests. Retain direct dissent, reserved independent reviews and one local authority over dispatch. The archived inputs to WP-0088 were sufficient to challenge a gate before execution. This is author verification of a proposed LLA policy.

## Objective and acceptance criteria

Rank team requests, distinguish decisions that can proceed together from dependent work, bound expansion and disagreement, delegate one choice and withhold release authority. Test one real failure, describe how to disprove the staffing recommendation and leave host policy unchanged.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0099/team.md` | Staffing choices, turn bound and WP-0088 reconstruction |
| Added afterward | `docs/agent-reports/eld-rd-carbon/WP-0099/001_2026-12-27_research_eld-rd-carbon.md` | Author checks and handoff |

Two local commits only. No push, shared ledger edit, provider change, device access, deployment or delegated execution.

## Decisions and rationale

A first attempt to break the assumption belongs with the existing reviewer. A targeted extra researcher needs an uncovered premise and a possible change to the decision. A blanket second opinion offers no specified test. Both planned independent reviews retain reserved capacity. The six-turn example prices each contributor start at one unit, including failure. No dollar or latency improvement is established.

## Verification

I inspected the original `timeline.py` upload condition, `topology.py` interval, native page guard and review history. Direct reads of WP-0088 paths failed because the sparse checkout omitted them. I used `git show REV:path` without expanding the checkout. The commands below ran locally at the frozen deliverable.

```bash
git diff --check 1b0b9a8ec4b6bd464e0fab89e709b15983b621ac HEAD && git diff --name-status 1b0b9a8ec4b6bd464e0fab89e709b15983b621ac HEAD && git status --short --branch
```

Passed. Only the memo was added and the worktree was clean. The next check reads the pre-run outputs at the original source revision and compares them to recorded device copy events. The row format follows `timeline.unpack` and `timeline.reconcile`. Kind 2 denotes a copy, direction 1 an upload and direction 2 a download. The two download sizes are bytes.

```bash
python3 -I -B - <<'PY'
import gzip, hashlib, json, struct, subprocess
from collections import Counter
def read(rev, path):
    return subprocess.check_output(["git", "show", rev + ":" + path])
before = "5809cf08735555e3cb48a1280c45c840c155e790"
after = "b12d1fac29095bafff46ccd4a1b776743b4c50aa"
assert b'Counter(upload=24,count=88,choice=8)' in read(before, "docs/research/WP-0088/timeline.py")
def evidence(rev, packet, name):
    return read(rev, f"docs/research/WP-{packet:04}/evidence/{name}")
def predict(m):
    return 16 + sum(j < m for j in range(194, 202))
assert predict(197) == 19
for old, slot, rev, new, trace in [(83,20,before,83,20), (86,9,after,88,79)]:
    d = json.loads(evidence(before, old, f"output-{slot}.json"))
    ids = d["token_ids"]
    assert len(ids) == 210 < d["kwargs"]["max_page_tokens"]
    markers = [j for j,t in enumerate(ids) if t == 128827]
    assert len(markers) == d["expected"] == 3
    t = json.loads(evidence(rev, new, f"trace-{trace}.json"))
    assert [c[1] for c in t["choices"]][:len(ids)] == ids
    lo, hi = (t["choices"][i][0] for i in (194,202))
    data = evidence(rev, new, "activity.u64.gz")
    assert hashlib.sha256(data).hexdigest() == t["activity"]["sha256"]
    copies = Counter((direction,size) for k,a,b,lane,size,c,direction in
        struct.iter_unpack("<7Q", gzip.decompress(data)) if k == 2 and lo <= a <= b <= hi)
    actual = sum(n for (direction,size),n in copies.items() if direction == 1)
    print(markers, predict(markers[2]), actual, copies[2,512], copies[2,8])
    assert actual == predict(markers[2]) == (24 if new == 83 else 16)
    assert copies[2,512] == 88 and copies[2,8] == 8
status = json.loads(read(after,"docs/coordination/WP-0088/primary-status.json"))
assert (status["valid"],status["primary"],status["failure"]) == (80,"withheld","copy census")
PY
```

Passed. The columns are marker indices, predicted uploads, observed uploads, 512-byte downloads and 8-byte downloads.

```text
[0, 71, 209] 24 24 88 8
[0, 70, 141] 16 16 88 8
```

I also enumerated legal starts and new reservations. At most six increases of the sum and six conversions can occur. The extra passes check closure. Starting twice against the same available turn at (3,2) violates the bound.

```bash
python3 -I -B - <<'PY'
states = {(0,2)}
for _ in range(15):
    for s,r in list(states):
        if s+r+1 <= 6:
            states.update([(s+1,r),(s,r+1)])
        if r:
            states.add((s+1,r-1))
assert all(s+r <= 6 for s,r in states)
assert (4,2) in states and (5,2) not in states and (6,0) in states
assert (3+1)+2 <= 6 and (3+2)+2 > 6
print(len(states), max(s+r for s,r in states))
PY
```

Passed with `25 6`, meaning 25 reachable pairs and a maximum sum of six. This checks the proposed arithmetic. No live scheduler, new model experiment, monetary cap, billing observation or blind staffing trial ran.

## Review map

Inspect the [base-to-candidate diff](https://github.com/jackgumpe/eledgercare/compare/1b0b9a8ec4b6bd464e0fab89e709b15983b621ac...f2c7786e4ab72b2bdc0efbb7f6495b6ebcc9d6d7) and [memo](../../../research/WP-0099/team.md). The replay uses `docs/research/WP-0088/timeline.py` and `research/astra/sources/hf-modeling_unlimitedocr.py.txt` at the before revision. The after revision contains the recorded failure in `docs/coordination/WP-0088/primary-status.json`. The [later explanation](../../../research/WP-0088/replay.md) supplied the hypothesis. These data were already exposed.

## Risks, disagreements, and unfinished work

The replay confirms a missed opportunity. It cannot measure how often an additional researcher would catch it. An existing reviewer with a sharper brief may be sufficient. A cap can leave an amendment without a recheck, in which case the decision must stay open. The proposed next trial remains unassigned.

## Handoff

`eld-owner-probe` should inspect this memo at the chair's integrated freeze, compare it to the deliverable above, try the last-turn race and challenge whether the additional role earns a place. Send both local SHAs to `eld-coordinator` for unchanged publication and remote verification. No acceptance is claimed.
