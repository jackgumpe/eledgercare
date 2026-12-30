# WP-0121 / 005 · Rebuild costs and a useful newline

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0121/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/0cf6eeb40e295eb6994872a1eab48762570b6df1/INDEX.md#L2873) and [assignment](../../../coordination/WP-0121/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and session exposed. Specific backend and applied effort unavailable for independent confirmation.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden
- **Publication** Local author commits. Unchanged publication and remote verification by `eld-coordinator` pending.
- **Timestamp** 2026-12-30T01:28:46Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0121-layout` in `/home/eledgercare/dev/eledgercare-worktrees/w121-layout`
- **Base** `0cf6eeb40e295eb6994872a1eab48762570b6df1`
- **Deliverable** `a5cf5cc70de99e02f9441412a8633f7f24bea625`
- **Previous report** None by this author in WP-0121
- **Related** [Fable WP-0120 /007](https://github.com/jackgumpe/eledgercare/blob/1f076650b07f840dc04aa58f9900c6b306db06e1/docs/agent-reports/eld-fixture-fable/WP-0120/007_2026-12-30_research_eld-fixture-fable.md) and [my WP-0120 /005](https://github.com/jackgumpe/eledgercare/blob/1f076650b07f840dc04aa58f9900c6b306db06e1/docs/agent-reports/eld-decoder-systems/WP-0120/005_2026-12-30_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /001 for source, `eld-math-reviewer` /002 for outcomes

## Summary

The constructed retry preserves a successful newline that horizontal spacing loses. Another fixture reverses the branch outcomes and both policies recover. Two alarms reproduce B's failure in three attempts. This is author verification. I previously advocated B, authored both layout controls and studied the delayed monitor in WP-0120. Fable proposed retry.

## Objective and acceptance criteria

Model an actual B whitespace edit followed by at most one alternate. Exercise deferred delivery, full replay, guard barriers, drift, stop and uncertainty. Price a third attempt and separate the policies on constructed evidence.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0121/state121.py` | Constructed state machine, failures and divergence |
| Added | `docs/research/WP-0121/state.md` | Proof, examples, costs and falsifiers |
| Added separately | Report path above | Author checks |

No external changes.

## Decisions and rationale

Only an unforced, surviving block at the follow decision can trigger rollback. Unavailable or uncertain second choice leaves B running. Replay mismatches and interruptions abort without publishing. A second immediate restart uses a clean B attempt. At conflict 196 this costs 594 decisions through the follow call compared with 199 for ideal retry retaining the first continuation. The counting argument assumes complete attempts.

## Verification

All checks ran at the deliverable with `export CUDA_VISIBLE_DEVICES=''`.

| Command | Observed result | Evidence |
| --- | --- | --- |
| `python3 -I -B docs/research/WP-0121/state121.py` | Exit 0. Both divergence examples, fallback identity, barriers, late restart, stop, replay drift and cancellation passed. | `main` and `check` |
| Additional grid below | Exit 0. One, two and three attempts in 133, 10 and 4 cases respectively. | Constructed 147 cases |
| `git diff --check 0cf6eeb40e295eb6994872a1eab48762570b6df1 HEAD` and `git diff --name-status 0cf6eeb40e295eb6994872a1eab48762570b6df1 HEAD` | Clean, two additions | [Diff](https://github.com/jackgumpe/eledgercare/compare/0cf6eeb40e295eb6994872a1eab48762570b6df1...a5cf5cc70de99e02f9441412a8633f7f24bea625) |
| `git status --short --branch` | Clean owned branch | Before report |

```sh
CUDA_VISIBLE_DEVICES='' python3 -I -B - <<'PY'
import itertools, runpy
r = runpy.run_path('docs/research/WP-0121/state121.py')
N, P, B, G, E = (r[k] for k in ('Next','Prefix','BLOCK','PAGE','EOS'))
events = [(N(),1), (N(('319',)),0), (N(('  ',)),0), (N((B,G),forced=G),0),
          (N((B,'319'),(B,)),0), (N((E,)),0), (N(('319',B),('319',)),1)]
count = [0,0,0]
for suffix, (a,x), (b,y) in itertools.product([(),(b'\xd9','  '),('  ',)],events,events):
    retry = x and suffix == ('  ',)
    n = 1 + int(retry) * (1+y)
    r['check']([a,b,a][:n], ('\n','  ','\n')[:n], prefix=P(ranked=('\n',)+suffix))
    count[n-1] += 1
assert count == [133,10,4]
print(count)
PY
```

## Review map

Check [run and Next.winner](../../../research/WP-0121/state121.py) against the [transaction and work table](../../../research/WP-0121/state.md). Review successful newline, protected controls, first silent then late restart, third attempt and zero delivery on drift.

## Risks, disagreements, and unfinished work

The toy assumes certified options and symbolic decoder state. It cannot establish exact live cache reconstruction, real scores, accepted pages or latency. No tokenizer, inference, GPU, integration or product checks in this role. Frequencies in the grid reflect fixture construction.

## Handoff

Chair publishes and verifies unchanged commits. Independent review must check the integrated harness against rollback, stop, output and guard invariants before any separate release.
