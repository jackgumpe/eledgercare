# WP-0132 / 004 · Whole-line partitions with bounded alternatives

- Report path `docs/agent-reports/eld-rd-carbon/WP-0132/004_2026-12-31_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/6d683ed0239c3705e87cf024c0ca2409b54e1335/INDEX.md#L3026) · [Assignment](../../../coordination/WP-0132/assignment.md)
- Category research · Author `eld-rd-carbon` · Chair `eld-coordinator` assigned unchanged publication
- Native OpenAI Codex based on GPT-6 · Session `01a2c4fb-828a-7561-8a70-fc50c53c5c94` confirmed by `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. Exact serving variant and effective effort unexposed.
- Ubuntu Bash · CPython 3.12.3 standard library · CPU · `2026-12-31T04:17:46Z`
- `jackgumpe/eledgercare` · `research/wp-0132-lattice` · `/home/eledgercare/dev/eledgercare-worktrees/w132-lattice`
- Base `6d683ed0239c3705e87cf024c0ca2409b54e1335`
- First proposal `a3ce279b3902c572f3110c2b3afa73634dd45e7c`
- Revised deliverable `674d1a184d728706d2ddeb9be2c9f1f1b05bcfff`
- Previous [WP-0130 /004](https://github.com/jackgumpe/eledgercare/blob/e9edf6a893c6ce272d1f6afa11081e9781cddfbc/docs/agent-reports/eld-rd-carbon/WP-0130/004_2026-12-30_research_eld-rd-carbon.md) · Related [WP-0131 /003](https://github.com/jackgumpe/eledgercare/blob/4ee2715c87ac229d532f6ae9853233d214c0193d/docs/agent-reports/eld-coordinator/WP-0131/003_2026-12-30_verification_eld-coordinator.md)
- Status ready-for-review · Next owners `eld-coordinator` /003 for integration, `eld-owner-probe` /001 for implementation review and `eld-math-reviewer` /002 for reconstruction

## Summary

A signed gap cost and narrow-fragment penalty give one exclusive word partition. Preserve additional intervals only with a complete near-optimal path and enough crop and frame budget. The strongest attainable joint coverage can fall short of the candidate union. These are synthetic author checks. I wrote the earlier reader and participated in the advocate exchange. Independent review remains open.

## Objective and acceptance criteria

Propose words from separated ink runs with no template, text, learned score or evaluation feedback. Bound distinct intervals by three times the run count. Prove the choice rule, give counterexamples, answer both challenges and test the revision before chair measurement.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0132/lattice.md` | Cost, certificates, controls, decision limits and responses |
| Added | `docs/research/WP-0132/lattice132.py` | `partition`, `propose`, evaluation-only `max_hits` and synthetic tests |

Only this reserved report follows in the metadata commit. No external changes.

## Decisions and reconciliation

I inspected [local /005](https://github.com/jackgumpe/eledgercare/commit/b43a48d0159cd57c324cd1d44634cdc2cdc7f801) and [learned /006](https://github.com/jackgumpe/eledgercare/commit/bf01e7334aab1565c5c54cc4f131e8e4a5ccf186) by `git show` only after the chair released both pins. I challenged the local reversal of a true 22-column and internal 21-column gap under unequal adjacent scales. I also gave a 128-row contact example whose distinguishing pixels collapse in 32-band pooling. Both objections went through the chair.

I accepted both incoming objections. Layout /005 showed that two disjoint candidate hits can require total excess 96 against a 60-point allowance. I retained the fixed normalized path margin 1.5 and added an offline hit-count dynamic program. Fields /006 showed that the original count cap allowed quadratic total frame demand. I replaced unconditional forest retention with atomic witness admission, charging tight crop height and width and limiting added frames to twice the capped primary workload. This sacrifices alternatives. For six tied runs the retained count fell from 18 to 10 of 21 possible intervals. Only the primary partition is the geometry decision.

## Verification

At **both** pins I ran

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python3 -I -B docs/research/WP-0132/lattice132.py
```

Both exited 0 on 781 small cases plus named controls. The revised run checked optimality, the interval and frame budgets, full witnesses, scale invariance and joint recovery against exhaustive paths. It reproduced two marginal hits versus one compatible hit. For 80 tied runs the old prefixes alone cost 21,904 frames. The revised pool had 105 crops, with 542 primary and 1,069 extra frames against an allowance of 1,084. At 160 tied runs the primary's nominal 1,086 frames exceed the reader limit and would count as a failed read.

At the revised pin the following additional check passed 40 height variants and 320 duplicate-target checks.

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python3 -I -B - <<'PY'
from runpy import run_path
from itertools import product
m=run_path("docs/research/WP-0132/lattice132.py")
assert m["max_hits"]((),40,[])==0
for top in range(40):
    r=((0,0,24,40),(38,top,62,40),(78,0,102,16),(116,17,140,34))
    p=m["partition"](r,40)
    q=m["propose"](r,40)
    def frames(e):
        a,b=e
        h=max(x[3] for x in r[a:b])-min(x[1] for x in r[a:b])
        return (8*(r[b-1][2]-r[a][0])+h-1)//h
    assert sum(map(frames,q[len(p):]))<=2*sum(map(frames,p))
    for flags in product((0,1),repeat=3):
        v=[0]+[i for i,f in enumerate(flags,1) if f]+[4]
        t=list(zip(v,v[1:]))
        assert m["max_hits"](r,40,t)==m["max_hits"](r,40,2*t)
print("40 height variants and 320 duplicate-target checks pass")
PY
```

`git status --short --branch` was clean, `git rev-parse HEAD` confirmed each pin, `git diff --check 6d683ed0239c3705e87cf024c0ca2409b54e1335 HEAD` passed and `git diff --name-status 6d683ed0239c3705e87cf024c0ca2409b54e1335 HEAD` matched the inventory.

## Review map

Inspect the [first design](https://github.com/jackgumpe/eledgercare/commit/a3ce279b3902c572f3110c2b3afa73634dd45e7c), [revision](https://github.com/jackgumpe/eledgercare/compare/a3ce279b3902c572f3110c2b3afa73634dd45e7c...674d1a184d728706d2ddeb9be2c9f1f1b05bcfff), [derivation](../../../research/WP-0132/lattice.md) and [script](../../../research/WP-0132/lattice132.py).

## Risks, disagreements, and unfinished work

The cost is a geometric prior. It cannot split a run or assign a semantic role. Alternate witnesses can be missed by the budget policy. Joint recovery uses reference intervals solely to upper-bound compatible geometry. Neither the script nor the author used additional OCR, weights, raw register records or shared evaluation scores. No device, fit, recognition or latency tests were run.

## Handoff

Chair to publish unchanged, compare primary and candidate hits with costs and route the combined freeze to independent reviewers. Remote verification pending. No release follows.
