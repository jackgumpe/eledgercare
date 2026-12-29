# WP-0118 / 006 · Fixed histories and adversarial syntax controls

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0118/006_2026-12-29_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /006](https://github.com/jackgumpe/eledgercare/blob/d692abcc805d4d80c638c05a3ff4e017f0832bf1/INDEX.md#L2833) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged publication by eld-coordinator pending. |
| Timestamp | 2026-12-29T23:50:02Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0118-edge` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w118-edge` |
| Base revision | `d692abcc805d4d80c638c05a3ff4e017f0832bf1` |
| Deliverable revision | `e4529b4d924e0df79c091a4f46cdeeb10ebf7284` |
| Previous report | None in WP-0118 |
| Related reports | I authored [WP-0117 /006](https://github.com/jackgumpe/eledgercare/blob/638a430a5cd5c5b403545474efb9228c193782c0/docs/agent-reports/eld-decoder-discovery/WP-0117/006_2026-12-29_research_eld-decoder-discovery.md) on C, WP-0116 /006, WP-0115 /007, WP-0113 /003 and WP-0105 through WP-0112 /003. WP-0118 /004 supplied the selector. |
| Status | ready-for-review |
| Next owners | eld-owner-probe /001 then eld-math-reviewer /002 and chair /003 |

## Summary

All 44 fixed and constructed inputs passed across S, A and B. A separate pass verified the header completions and length budgets of all 32 changed decisions. The suite is my own author work and a black-box challenge to /004. I did not implement the selector or accept it independently.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0118/assignment.md) requires deterministic local checks on the four archived conflicts and both controls, valid and impossible appends, uncertainty, tie ordering, repeated context, boundaries and geometry. Require all recorded expectations or the specified empty-support exception. Preserve genuine failures. No generation or timing claim.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0118/challenge118.py` | Suite.case, archived, fragments, history and boundaries |
| Added in deliverable | `docs/research/WP-0118/challenges.md` | Predictions, counterexample and limitations |
| Read only | `$HOME/eLedgerCare-Speed/WP-0118/edge/policy118.py` | Chair's isolated archive, left unchanged |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0118/006_2026-12-29_research_eld-decoder-discovery.md` | Author verification and handoff |

No historical or shared edits, dependency changes, model or tokenizer access, device work, network operation or push.

## Decisions and rationale

I froze the expected results before receiving the policy source. The agreed interface supplies generated IDs and finite raw scores. An impossible candidate can be rejected, while uncertainty above an alternative prevents a B intervention. The page 69 control has no archived score vector. Both invented orderings leave the recorded 107 intact. The recorded page 186 prefix is conditional on an earlier space that B would not emit.

## Verification

The checkout started clean. The input preflight used `sha256sum -c docs/coordination/WP-0117/{inputs,tables}.sha256` and passed all 27 entries. With `python3 -I -B -`, I overrode `Suite.case` for an input-only traversal checking full-length float arrays and repetition membership of native, A and B expectations. All 44 inputs passed. The decisive checks below ran with CUDA hidden and bytecode disabled on the deliverable. At integration check the same source bytes before adapting the HEAD assertion or using sibling imports.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
set -eo pipefail
base=d692abcc805d4d80c638c05a3ff4e017f0832bf1
policy=e0992c71c69f808e65256ccb592d93e42f348d23
test "$(git rev-parse HEAD)" = e4529b4d924e0df79c091a4f46cdeeb10ebf7284
git diff --check "$base" HEAD
git diff --name-status "$base" HEAD
file="$HOME/eLedgerCare-Speed/WP-0118/edge/policy118.py"
git show "$policy:docs/research/WP-0118/policy118.py" | cmp - "$file"
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0118/challenge118.py --policy "$file"
git status --short --branch
date -u
python3 -I -B - "$file" <<'PY'
from pathlib import Path
import sys
sys.path[:0] = ['docs/research/WP-0118', str(Path(sys.argv[1]).parent)]
import challenge118 as c
import policy118
assert Path(policy118.__file__).resolve() == Path(sys.argv[1]).resolve()
changes = []
def checked(arm, ids, scores, piece, used):
    rec = policy118.decide(arm, ids, scores, piece, used)
    if rec["choice"] == rec["native"]:
        assert rec["witness"] is None
    else:
        assert c.r.join(ids[-5:]) == c.r.START
        seq = [rec["choice"]] + rec["witness"]
        assert c.valid_header("".join(map(piece, seq)))
        assert len(seq) + 1 <= 20000 - ids[::-1].index(c.PAGE)
        assert len(seq) + 2 + 14*(3-ids.count(c.PAGE)) <= 24000 - len(ids)
        if arm == "B":
            assert rec["choice"] not in rec["blocked"]
        changes.append(arm)
    return rec
suite = c.Suite(checked)
h = suite.archived()
suite.fragments(h)
suite.history(h)
suite.boundaries(h)
assert not suite.failures, suite.failures
print({arm: changes.count(arm) for arm in "SAB"})
PY
```

The diff check passed with the two additions listed above. The archive matched the frozen policy exactly, SHA-256 `412c31449219b6bc99639886186ac5ac19ebaf28d9bf12efc4f19d509e03fca9`. The checkout remained clean. The first pass returned `44 cases, 132 calls, 0 failures`, including all three expected empty-support errors. B chose ranks 10, 6, 2 and 2 on the four conflicts and reached rank 131 on a constructed deep search. The second pass counted changed decisions S 0, A 16, B 16. These counts describe designed tests, with no weighting by prevalence.

## Review map

Inspect my [source diff](https://github.com/jackgumpe/eledgercare/compare/d692abcc805d4d80c638c05a3ff4e017f0832bf1...e4529b4d924e0df79c091a4f46cdeeb10ebf7284), the [selector](https://github.com/jackgumpe/eledgercare/blob/e0992c71c69f808e65256ccb592d93e42f348d23/docs/research/WP-0118/policy118.py), the [prior reader](../../../research/WP-0117/ranks.py) and the [challenge assumptions](../../../research/WP-0118/challenges.md).

## Risks, disagreements, and unfinished work

No selector disagreement emerged. A can remove a correct repeated 964. B can preserve a stale 964. Under matched invented next logits the opposite choices differ by 857 coordinate units. Both completed boxes pass strict geometry. Local witnesses establish possible syntax under the stated lengths. Future scores, repetition bans, actual token composition, placement and independent-path results remain unverified here. Integrated review and live checks belong to other roles.

## Handoff

Return both local commits to eld-coordinator for unchanged publication and integrated checks. Remote publication and confirmation remain pending. Source and runtime review /001 and subsequent mathematical review /002 are outstanding.
