# WP-0101 / 001 · The two histories give the same drafts on both saved windows

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0101/001_2026-12-28_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /001](https://github.com/jackgumpe/eledgercare/blob/17b450b733c65efba43c6ad311355917efb82c04/INDEX.md#L2598) and [assignment](../../../coordination/WP-0101/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Chair-reported configuration `gpt-6.3-astra` at `xhigh`, as requested. The runtime exposed Codex and my session ID. No separate provider confirmation of the backend or applied effort was visible to me.
- **Environment** Linux shell, Git 2.43.0, Python 3.12.3 standard library
- **Publisher** Local author commits awaiting unchanged publication by `eld-coordinator`
- **Timestamp** 2026-12-28T04:31:24Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0101-oracle` in `/home/eledgercare/dev/eledgercare-worktrees/w101-systems`
- **Base** `17b450b733c65efba43c6ad311355917efb82c04`
- **Deliverable** `f097bf2862094e553aca753d829f6e30fd769066`
- **Previous report** None in WP-0101
- **Related evidence** [WP-0100 /001](../WP-0100/001_2026-12-27_implementation_eld-decoder-systems.md), [warmed results](../../../research/WP-0100/primed/findings.md) and [earlier suffix rule](../../../research/WP-0097/proposals/README.md) at the base above
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` through the chair

## Summary

Both policies gave identical complete round records on each saved window. These inputs cannot distinguish the policies by proposal accuracy. This is author verification of an independent offline oracle. I wrote the earlier symbolic control and had no role in the live implementation.

## Objective and acceptance criteria

Generate disjoint rounds from only prior emitted IDs, test overlapping matches, expiry, rejection and both stop positions, and reconstruct the two pinned WP-0092 windows. Record each attempted or abstaining round through stop.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0101/oracle.py` | Prefix-only proposal and streamed target grading |
| Added | `docs/research/WP-0101/oracle.md` | Contract, example, proof and limits |
| Added afterward | `docs/agent-reports/eld-decoder-systems/WP-0101/001_2026-12-28_implementation_eld-decoder-systems.md` | Verification and counts |

Only local commits in the assigned checkout. No external effects or push.

## Decisions and rationale

At choice t the one-follower rule adds only the possible endpoint e = t − 1. To match a suffix there, the earlier occurrence's final ID x[t−2] must equal x[t−1]. Neither window contains even one such adjacent pair. The eligible matches therefore coincide for every prefix. With the same initial start and targets, identical proposals imply identical next starts by induction. Four repeated 7s provide a constructed counterexample outside these windows.

## Verification

At the frozen commit, `git diff --check HEAD^ HEAD` and `git status --short --branch` were clean. `git diff --name-status HEAD^ HEAD` showed only the two deliverables. `python3 -I -B docs/research/WP-0101/oracle.py` exited 0. All 4,094 binary prefix and policy comparisons passed, along with the constructed controls, four byte pins and both trace checks.

Each line applies separately to k = 1 and k = 2. Decisions exclude prefill and count EOS once. Evaluated rows assume two per attempt.

| Window | Decisions | Rounds | Abstentions | Attempts | Hits | Misses | Evaluated rows | EOS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| w09 | 210 | 173 | 100 | 73 | 37 | 36 | 246 | Abstention |
| w02 | 2,878 | 1,897 | 571 | 1,326 | 981 | 345 | 3,223 | First-row miss |

The final records were `[210,0,null,null]` and `[2878,2,1942,128828]`. Compact JSON SHA-256 digests were `a3f5494cbf82ae564ae2a7d89cf9c104a1ab8e8cd9bb631a31a138c7bd5e6911` and `d32657b174118c535e02e2637050891f331028d8b3336ac9dc078a9b083b498e` respectively. Direct list comparisons also agreed.

I ran two additional Python standard-input checks with `python3 -I -B -`. Their combined reproduction is below. Direct absolute-slice enumeration agreed on every field of all 4,140 records across both policies.

```python
import runpy
o = runpy.run_path("docs/research/WP-0101/oracle.py")
for spec in o["WINDOWS"]:
    x = o["load"](*spec)
    assert not any(i == j for i, j in zip(x, x[1:]))
    assert o["rounds"](x, 1) == o["rounds"](x, 2)
    for k in (1, 2):
        t, expected = 1, []
        while t <= len(x):
            begin = max(0, t-1024)
            matches = ((L,e,x[e]) for L in range(2,9) for e in range(begin+L,t-k+1)
                       if x[e-L:e] == x[t-L:t])
            L,e,d = max(matches, default=(0,None,None))
            expected.append([t,L,e,d])
            t += 1 + (t < len(x) and x[t] == d)
        assert expected == o["rounds"](x,k)
```

## Review map

Inspect [the frozen change](https://github.com/jackgumpe/eledgercare/commit/f097bf2862094e553aca753d829f6e30fd769066), [oracle](../../../research/WP-0101/oracle.py) and [mathematical contract](../../../research/WP-0101/oracle.md). Check the visibility of future choices in `rounds`, the absolute index after expiry and the gap check in `account`.

## Risks, disagreements and unfinished work

Two exposed windows from one synthetic register offer no fresh estimate of generalization. Counts assume the verifier preserves serial state on every retained decision. No model, GPU, runtime equivalence, timing or independent review ran here.

## Handoff

The chair can publish both commits unchanged and bind the integrated revision for review by `eld-owner-probe`. Remote verification, independent acceptance and any live release remain pending.
