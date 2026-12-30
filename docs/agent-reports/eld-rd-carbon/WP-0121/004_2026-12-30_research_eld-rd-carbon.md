# WP-0121 / 004 · Choices at the original comma

- Report path `docs/agent-reports/eld-rd-carbon/WP-0121/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/0cf6eeb40e295eb6994872a1eab48762570b6df1/INDEX.md#L2872) · [Assignment](../../../coordination/WP-0121/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-30T01:28:27Z`
- `jackgumpe/eledgercare` · branch `research/wp-0121-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w121-policy`
- Base `0cf6eeb40e295eb6994872a1eab48762570b6df1` over closed packet `1f076650b07f840dc04aa58f9900c6b306db06e1`
- Deliverable `24c315f1fedb082880228858f0e35a03dd16964d`
- Previous [WP-0120 /004](../WP-0120/004_2026-12-30_research_eld-rd-carbon.md) at `9e0446be55a3b3b1a497567bb3a02b627d995658`
- Related [Fable WP-0120 /007](../../eld-fixture-fable/WP-0120/007_2026-12-30_research_eld-fixture-fable.md) at `8bea7ac3e9ed38d85f9f453d70d04242594b9287` and [WP-0120 /003](../../eld-coordinator/WP-0120/003_2026-12-30_verification_eld-coordinator.md) at `033f8be0fd90021918246a386eb81eb7d0f40dd9`
- Status ready-for-review · Next owners `eld-owner-probe` /001 then `eld-math-reviewer` /002 · Publisher `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

All eight constructed CPU tests and a separate 24-permutation check passed. The retry alternative keeps B exactly on unavailability. The horizontal comparison keeps native on abstention. No byte exception is used. This is author verification. I wrote WP-0118’s selectors, WP-0119’s byte analysis and WP-0120’s immediate-progress study and previously contributed to syntax, scoring, register, token boundary and expert research.

## Objective and acceptance criteria

At one eligible B decision expose the first survivor, the next survivor in score order and the first certified addition with horizontal leading whitespace. Keep the original guards, full-fragment checks, higher barriers, spelling and length conditions. Exercise the distinct fallbacks without any model, labels or later scores.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0121/options121.py` | `select` returns the original decision keys. `_check` validates concrete spelling budgets and projected repeat bans |
| Added | `docs/research/WP-0121/options121_test.py` | `Options` provides constructed controls for modes, masks, ranks and uncertainty |
| Added | `docs/research/WP-0121/options.md` | Search proof, example, falsifiers, costs and caller obligations |

Only this report follows the deliverable. The sparse checkout was unchanged in scope. No external files, services, installations or runtime state were created.

## Decisions and rationale

The original B call already checks every higher survivor before its first success. Both new scans reuse that result and verify the concrete witness before passing or selecting a viable candidate. Only `second_survivor` signals a retry. Otherwise second mode returns B’s entire dictionary, including its reason. On horizontal success the reason is `horizontal_survivor`. A failed horizontal search returns native at rank one with null witness. The [memo](../../../research/WP-0121/options.md) explains the different decisions after a higher unknown and the distinction between optional leading padding and whitespace later in a fused piece.

## Verification

I ran the following commands against the frozen deliverable.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check 0cf6eeb40e295eb6994872a1eab48762570b6df1 HEAD
git diff --name-status 0cf6eeb40e295eb6994872a1eab48762570b6df1 HEAD
python3 -I -B --version
sha256sum docs/research/WP-0118/policy118.py
git diff --exit-code e0992c71c69f808e65256ccb592d93e42f348d23 HEAD -- docs/research/WP-0118/policy118.py
python3 -I -B docs/research/WP-0121/options121_test.py
git status --short --branch
date -u +%FT%TZ
```

The base diff added only the three files above, the whitespace check passed and the branch was clean. The WP-0118 selector matched its source commit and SHA-256 `412c31449219b6bc99639886186ac5ac19ebaf28d9bf12efc4f19d509e03fca9`. All eight tests passed in 2.980 seconds. Cases included a rank-503 survivor, a projected repeat ban on the first witness digit, exact page and total length limits, ambiguous bytes and structure, controls, tied scores and unmodified inputs. The constructed rank-two newline reaches two spaces at rank four after a malformed coordinate. The extra check below passed all 24 orderings at the same revision.

```sh
python3 -I -B - <<'PY'
from itertools import permutations
import runpy
p = runpy.run_path('docs/research/WP-0121/options121_test.py')
b, h, piece = p['b'], p['H'], p['PARTS'].get
# 201 only newline, 262 horizontal, 42 malformed, 227 unresolved.
count = 0
for order in permutations((201, 262, 42, 227)):
    scores = p['vector'](223, 40, *order)
    old = b.decide('B', h, scores, piece, set())
    possible = [k for k in order[:order.index(227)] if k in (201, 262)]
    assert old['choice'] == (possible or [40])[0]
    second = p['select']('second', h, scores, piece)
    horizontal = p['select']('horizontal', h, scores, piece)
    if len(possible) < 2:
        assert second == old
    else:
        assert second['reason'] == 'second_survivor'
        assert second['choice'] == possible[1] and second['rank'] == order.index(possible[1])+2
    chosen = 262 if 262 in possible else 40
    assert horizontal['choice'] == chosen
    assert horizontal['rank'] == (order.index(262)+2 if chosen == 262 else 1)
    count += 1
print('four-piece permutations passed', count)
PY
```

I inspected the predecessor selector, spacing comparison, prior guard instrumentation and Fable proposal. The old ranking source was read via `git show 1f076650b07f840dc04aa58f9900c6b306db06e1:docs/research/WP-0120/rank120.py`. No tokenizer replay, model, GPU, cache rollback, real scores or placement test was run in this assignment.

## Review map

Inspect [the frozen diff](https://github.com/jackgumpe/eledgercare/compare/0cf6eeb40e295eb6994872a1eab48762570b6df1...24c315f1fedb082880228858f0e35a03dd16964d), [selector](../../../research/WP-0121/options121.py), [controls](../../../research/WP-0121/options121_test.py), [original B](../../../research/WP-0118/policy118.py) and [prior spacing test](../../../research/WP-0120/rank120.py).

## Risks, disagreements, and unfinished work

A witness certifies only one spelling. Other spellings could fit after a failed check. Neither a second survivor nor horizontal padding guarantees a valid continuation. The caller must verify exact contextual decoding, deferred output and prefix restoration. A repeated call on a changed history is a different decision.

## Handoff

The chair /003 owns unchanged publication and the integrated harness. Reviewers /001 and /002 should challenge the source, original-history identity and retained outcome separately. Remote confirmation of both local commits is pending.
