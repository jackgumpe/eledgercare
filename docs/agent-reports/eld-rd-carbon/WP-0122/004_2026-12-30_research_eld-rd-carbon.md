# WP-0122 / 004 · Byte exclusion at a verified comma

- Report path `docs/agent-reports/eld-rd-carbon/WP-0122/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/707a63f50d06155ae72666b41c6c6cd7e5a31f05/INDEX.md#L2884) · [Assignment](../../../coordination/WP-0122/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-30T02:04:20Z`
- `jackgumpe/eledgercare` · branch `research/wp-0122-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w122-policy`
- Base `707a63f50d06155ae72666b41c6c6cd7e5a31f05` over closed packet `d55bb7d31355bbaf30fc84ddf908631a04da29fd`
- Deliverable `149cfe6fc6c05672570f8957e36b56b770afe9f8`
- Previous [WP-0121 /004](../WP-0121/004_2026-12-30_research_eld-rd-carbon.md) at `fbb1beb0c220f80b479b5734e0d9ed6b7985530f`
- Related [WP-0121 /002](../../eld-math-reviewer/WP-0121/002_2026-12-30_review_eld-math-reviewer.md) at `a9203fcffa9de240e667616ca37f5a31cd17d232` and [WP-0121 /003](../../eld-coordinator/WP-0121/003_2026-12-30_verification_eld-coordinator.md) at `ec40b62d5a2c25949643b84d0886786384af5482`
- Status ready-for-review · Next owners `eld-owner-probe` /001 then `eld-math-reviewer` /002 · Publisher `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

At the older shifted conflict, all three prior modes stopped at the ninth unbanned ID and retained native ID 343. The new test excluded only ID 227 by its bytes. First selected newline at rank 10. Second and horizontal selected two spaces at rank 37. No continuation or page score follows from this CPU evidence.

This is author verification. I wrote WP-0118’s selectors, WP-0119’s byte analysis, WP-0120’s progress study and WP-0121’s choices. I previously contributed syntax, scoring, register, boundary and expert research.

## Objective and acceptance criteria

Permit exclusion only after a proven B conflict with a known dead native fragment, a verified ordinary comma and a whole missing fragment whose exact bytes cannot form a valid UTF-8 prefix. Keep the guards, ranks, controls, whole additions, spelling, length checks and mode-specific fallbacks. Check the archived conflict and constructed failures.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0122/byte122.py` | `select` and its local `impossible` check use the frozen B gate and UTF-8 classifier |
| Added | `docs/research/WP-0122/byte122_test.py` | `ByteOption` exercises the archived score vector, callback boundaries, witness checks and fallback |
| Added | `docs/research/WP-0122/byte.md` | Evidence, proof, counterexamples, cost and falsifiers |

Only this report follows the deliverable. No external writes, installations, shared edits or sparse changes.

## Decisions and rationale

The missing piece remains missing. A candidate can be passed only on evidence from both ordinary byte lookups. A valid but unfinished leader such as C2, an unverified comma or a missing mapping cannot justify passage. Even an invalid raw native winner cannot initiate a change. The [memo](../../../research/WP-0122/byte.md) explains the unchanged projected checks for retry and horizontal choices. No witness forces a digit. Only `second_survivor` reports an available retry.

## Verification

I ran these commands on the exact deliverable.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check 707a63f50d06155ae72666b41c6c6cd7e5a31f05 HEAD
git diff --name-status 707a63f50d06155ae72666b41c6c6cd7e5a31f05 HEAD
python3 -I -B --version
git diff --exit-code e0992c71c69f808e65256ccb592d93e42f348d23 HEAD -- docs/research/WP-0118/policy118.py
git diff --exit-code ed7fdf828a78bdb495834257833f05030bfefd1b HEAD -- docs/research/WP-0119/bytes119.py
git diff --exit-code 24c315f1fedb082880228858f0e35a03dd16964d HEAD -- docs/research/WP-0121/options121{,_test}.py
python3 -I -B docs/research/WP-0122/byte122_test.py
python3 -I -B docs/research/WP-0121/options121_test.py
python3 -I -B docs/research/WP-0119/bytes119_test.py
git status --short --branch
date -u +%FT%TZ
```

| Check | Actual result |
| --- | --- |
| Git and predecessors | Three source files added, clean branch, whitespace check passed. Prior selector, classifier and options sources match their pinned commits |
| WP-0122 | Seven tests passed in 3.427 seconds. Both archived spellings matched the contextual receipt. Raw lookups in each mode were ID 14 hex 2C and ID 227 hex 82 |
| WP-0121 and WP-0119 | Eight selector and four UTF-8 tests passed in 3.066 and 1.068 seconds respectively |

I checked every permutation of newline, two spaces, malformed coordinate and missing piece on a constructed conflict without byte evidence. All 72 decisions and the ordered piece queries matched the predecessor exactly.

```sh
python3 -I -B - <<'PY'
import itertools, sys
sys.path[:0] = ["docs/research/WP-0122", "docs/research/WP-0121"]
import byte122, options121
from options121_test import H, PARTS, vector
count = 0
for order in itertools.permutations((201, 262, 42, 227)):
    scores = vector(223, 40, *order)
    for mode in ("first", "second", "horizontal"):
        before, after = [], []
        old = options121.select(mode, H, scores, lambda k: before.append(k) or PARTS.get(k))
        new = byte122.select(mode, H, scores, lambda k: after.append(k) or PARTS.get(k),
                             lambda k: None)
        assert new == old and before == after
        count += 1
print("Matching decisions and piece lookup traces", count)
PY
```

I inspected predecessor sources and used the archived input through the pinned hashes in the tests. No tokenizer extraction, model execution, GPU, cache transaction or live scoring was performed. The assignment reserves those checks for the chair.

## Review map

Inspect [the frozen diff](https://github.com/jackgumpe/eledgercare/compare/707a63f50d06155ae72666b41c6c6cd7e5a31f05...149cfe6fc6c05672570f8957e36b56b770afe9f8), [selector](../../../research/WP-0122/byte122.py), [controls](../../../research/WP-0122/byte122_test.py), [WP-0119 frontier and classifier](../../../research/WP-0119/bytes119.py) and [WP-0120 receipt](../../../coordination/WP-0120/pieces.json) at `2329661d640ac043df35a4b2ceef5c0cc8883e3b`.

## Risks, disagreements, and unfinished work

The selector relies on exact ordinary bytes, stable pieces and independent verification of the entire contextual decode. Newline could restart the box and two spaces could also fail. The original failure remains in the evidence. No page recovery or advantage over A has been established here.

## Handoff

The chair /003 owns unchanged publication and integration. Reviewers /001 and /002 should challenge callback provenance, trigger boundaries, rollback and the measured results. Remote confirmation of both local commits is pending.
