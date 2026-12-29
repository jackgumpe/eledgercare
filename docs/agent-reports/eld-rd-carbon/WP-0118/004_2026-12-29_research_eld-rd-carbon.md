# WP-0118 / 004 · Two causal choices at a text-box comma

- Report path `docs/agent-reports/eld-rd-carbon/WP-0118/004_2026-12-29_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/d692abcc805d4d80c638c05a3ff4e017f0832bf1/INDEX.md#L2831) · [Assignment](../../../coordination/WP-0118/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-29T23:49:32Z`
- `jackgumpe/eledgercare` · branch `research/wp-0118-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w118-policy`
- Base `d692abcc805d4d80c638c05a3ff4e017f0832bf1` over parent `035a6414360ad6251db502ca3a546b2403883584`
- Deliverable `e0992c71c69f808e65256ccb592d93e42f348d23`
- Previous [WP-0117 /004](../WP-0117/004_2026-12-29_research_eld-rd-carbon.md) at `b0571e6d205b1c322b1662b37a194b1c60d761e1` · related [WP-0117 /003](../../eld-coordinator/WP-0117/003_2026-12-29_verification_eld-coordinator.md) at `3d798d73472f75fcbd45cf32498cc17c50ce2881`
- Status ready-for-review · Next owners `eld-owner-probe` /001 and `eld-math-reviewer` /002 · Publisher `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

All eight CPU tests and fifteen archived decisions passed with complete reference pieces. On four affected fixed prefixes A restores the blocked single space and B selects newline or two spaces. Both keep the valid control. This is author verification. I advocated A, authored earlier syntax, scoring, register and boundary work and contributed to the earlier expert research.

## Objective and acceptance criteria

Implement the shared trigger, native masks, first-comma scope, complete fragment checks, budget and bounded exceptions. Keep B’s ordered survivor search free of fitted rank cutoffs. Return machine-readable decisions for chair integration and independent /006 challenges.

## Change inventory

| Action | Path | Symbols and purpose |
|---|---|---|
| Added | `docs/research/WP-0118/policy118.py` | `decide`, `_context`, `_completion`, `_spell`, `_bans` select and certify one ID |
| Added | `docs/research/WP-0118/policy118_test.py` | `Policy`, `Grammar` test masks, whole fragments, abstentions and budgets |
| Added | `docs/research/WP-0118/policy.md` | Interface, derivation, length witness and limits |

This report follows as separate metadata. No other changes, persistent scratch, model, tokenizer execution, GPU, services, installs, external research, shared edits or push.

## Decisions and rationale

I inspected WP-0117 findings, verification, B’s proposal, saved rankings and fragments, original guard code, WP-0015 syntax, WP-0086 strict reading and WP-0115 scoring. The operative parser checks only the active block on the current page. Earlier title metadata cannot veto a valid local decision. Repeat history and used keys span page markers. The certificate spells a valid header tail from known pieces and reserves space for payload and stop. The chair verifies actual stable contextual decoding. An uncertain higher-ranked survivor leads to abstention. B never changes the used set.

## Verification

Executed in the assigned worktree at the frozen candidate.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check d692abcc805d4d80c638c05a3ff4e017f0832bf1 HEAD
git diff --name-status d692abcc805d4d80c638c05a3ff4e017f0832bf1 HEAD
python3 -I -B --version
python3 -I -B docs/research/WP-0118/policy118_test.py
git status --short --branch
date -u +%FT%TZ
python3 -I -B - <<'PY'
import sys, json
from pathlib import Path
r = Path("docs/research")
sys.path[:0] = [str(r/"WP-0118"),str(r/"WP-0117")]
import ranks, policy118 as policy
samples = ranks.read(ranks.C/"WP-0117/fragments.json")["fragments"]
for page,ids,order,_ in ranks.samples():
    wp,w,_,j = next(site for site in ranks.CASES if site[2]==page)
    cap = ranks.read(r/f"WP-0{wp}/evidence/scores-w{w:02}.json")
    if wp==116:
        cap=cap["observations"][-1]
    raw=ranks.vector(cap["vectors"]["before"])
    parts={int(k):v for k,v in ranks.PARTS.items()}
    parts.update(dict(ranks.read(ranks.C/"WP-0117/numeric.json")["digit_starts"]))
    for k,state,text in samples.get(str(page),[]):
        parts[k] = text if state=="stable" else None
    for arm in "SAB":
        out=policy.decide(arm,ids,raw,parts.get,set())
        expected=(order[0] if arm=="S" or page==4 else
                  223 if arm=="A" else 201 if page in (67,186) else 262)
        assert out["native"]==order[0] and out["choice"]==expected, out
        if arm=="B" and page!=4:
            assert out["rank"]=={67:10,124:6,184:2,186:2}[page]
        if out["choice"]!=out["native"]:
            assert "".join(parts[k] for k in out["witness"])=="1,999,999]<FORK>"
        print(page,arm,out["choice"],out["rank"],out["reason"])
assert "torch" not in sys.modules
PY
```

| Check | Actual result | Evidence |
|---|---|---|
| Revision, diff, unit suite | Three additions. Clean status and whitespace. Eight of eight passed. Includes empty forced support, matched suffix at distance 990, budget edges, whole fused fields and Unicode decimals. | [Tests](../../../research/WP-0118/policy118_test.py) |
| First archive check | Same second command without the `parts.update` line failed the page 67 A expectation. Return was `uncertified_tail` with native 14. WP-0115 pieces lacked 8834, and also lacked 27. The intended unknown-piece protection applied. | [Original pieces](../../../coordination/WP-0115/pieces.json) |
| Complete archive check | Added the pinned numeric table to the in-memory test map. All 15 decisions matched. Page 4 kept 17508. At pages 67, 124, 184 and 186 native emitted 14, 59799, 59799 and 14. A chose 223. B chose 201, 262, 262 and 201 at ranks 10, 6, 2 and 2. Every intervention had the expected seven-ID witness. | [Numeric pieces](../../../coordination/WP-0117/numeric.json), [ranked fragments](../../../coordination/WP-0117/fragments.json) |

I sent the frozen commit to /006. The challenge author reported 44 passing cases separately. Their evidence and conclusions remain theirs.

## Review map

Review the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/d692abcc805d4d80c638c05a3ff4e017f0832bf1...e0992c71c69f808e65256ccb592d93e42f348d23), [decision proof](../../../research/WP-0118/policy.md) and [native masks](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L623). The policy file SHA-256 is `412c31449219b6bc99639886186ac5ac19ebaf28d9bf12efc4f19d509e03fca9`.

## Risks, disagreements, and unfinished work

The bounded spelling vocabulary may abstain even when a different spelling fits. Local syntax does not establish the next mask’s benefit, later completion or correct placement. B changes the page 184 history, so these checks cannot predict its later page 186 decisions. No live run, independent layout assessment or release belongs to this assignment. No unresolved selector disagreement.

## Handoff

The chair integrates the exact source and independent challenge. Review under /001 before any separately authorized execution, then /002 for evidence. Both commits are local only pending unchanged publication and remote confirmation.
