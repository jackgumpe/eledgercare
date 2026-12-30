# WP-0120 / 004 · Can an immediate digit still reach a useful top?

- Report path `docs/agent-reports/eld-rd-carbon/WP-0120/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/4bb188d0e4afaf5bc85439180776d75a3fa5325f/INDEX.md#L2857) · [Assignment](../../../coordination/WP-0120/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · CPython 3.12.3 isolated · Unicode 15.0 · CPU standard library · `2026-12-30T01:05:19Z`
- `jackgumpe/eledgercare` · branch `research/wp-0120-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w120-policy`
- Base `4bb188d0e4afaf5bc85439180776d75a3fa5325f` over closed packet `411725508bacac3a407bc06f890e4edad21159fe`
- Deliverable `982b115f9d0aad54f786e820de1aacba8ed7a843`
- Previous [WP-0119 /004](../WP-0119/004_2026-12-30_research_eld-rd-carbon.md) at `925e23f2b36cfb8bcb7b521bf3cb24bc211054f1`
- Related [WP-0119 /002](../../eld-math-reviewer/WP-0119/002_2026-12-30_review_eld-math-reviewer.md) at `9645b127d928e14af90ca8425ff185904749596c` and [WP-0119 /003](../../eld-coordinator/WP-0119/003_2026-12-30_verification_eld-coordinator.md) at `69e6cf835e26cd7e59ff8453e9af4c60360ae7ba`
- Status ready-for-review · Next owners `eld-owner-probe` /001 and `eld-math-reviewer` /002 · Publisher `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

**Keep A. My first B alternative after the exchange is horizontal spacing at the original conflict.** The frozen memo preferred testing immediate digits first. The chair’s subsequent replay meets that proposal’s failure criterion on the moved input. I verified the byte obstruction and the geometry bound. I authored both WP-0118 selectors and the WP-0119 byte analysis, advocated A and previously contributed syntax, scoring, register, boundary and expert research. This is author verification.

## Objective and acceptance criteria

Compare writing a digit immediately with allowing whitespace. Prove which incomplete scalar prefixes can be rejected within the top field. Supply executable counterexamples, a falsifier and priorities without adopting a policy or generating a continuation.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0120/progress120.py` | `fragment`, `first`, `scalar_index`, `partial`, `tops` and synthetic checks |
| Added | `docs/research/WP-0120/progress.md` | Ordered search, completion proof, rival, placement limit and falsifiers |

Only this report follows the deliverable. No external writes, installation, runtime changes or shared edits.

## Decisions and rationale

The frozen [memo](../../../research/WP-0120/progress.md) first tests a digit at the original repeat to avoid overriding an unblocked structural winner. It predicts failure if either newer window encounters an unresolved candidate or eliminates every acceptable top.

After freeze the chair relayed initial ranks from [the replay source](https://github.com/jackgumpe/eledgercare/blob/5fc9b445cde9f4fa02e12cf271dbdb1ef1f76d0d/docs/research/WP-0120/rank120.py). These ranks and mappings are chair observations. I tested the supplied bytes independently below.

- At 196 on moved, rank 156 ID 174 starts with hex `EF`. It admits every decimal digit, so the sharper exclusion still abstains. The deeper fullwidth one at rank 19,616 also cannot reach the moved band. On aligned, ruling out rank 345 ID 2522 only opens the next check. No later selection follows automatically.
- After the actual newlines at 197, even a veto of the block restart encounters a page marker at rank three on both paths. A delayed response remains the strongest rival if it can work without skipping another control.
- Two spaces, ID 262, were reported at ranks 44 and 12 at 196. This also preserves the earlier successful choice. I now favor testing the chair’s horizontal restriction. Keep the masks, trigger, ambiguity, spelling and budget checks. Admit horizontal space or tab padding and certified digits with horizontal or empty leading padding. Skip verified line breaks under this restriction only. A restart after spaces would defeat the hypothesis. No scores for that successor history are inferred.

## Verification

I ran these commands on the deliverable.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check 4bb188d0e4afaf5bc85439180776d75a3fa5325f HEAD
git diff --name-status 4bb188d0e4afaf5bc85439180776d75a3fa5325f HEAD
python3 -I -B --version
wc -l docs/coordination/WP-0119/{offline-inputs.sha256,SHA256SUMS}
sha256sum --check --quiet docs/coordination/WP-0119/offline-inputs.sha256
sha256sum --check --quiet docs/coordination/WP-0119/SHA256SUMS
python3 -I -B docs/research/WP-0120/progress120.py
git status --short --branch
date -u +%FT%TZ
```

| Check | Result |
| --- | --- |
| Git and WP-0119 inventories | Clean branch, exactly two added files, whitespace check passed, all 445 offline and 93 packet entries verified |
| Synthetic ranking and fragments | 19 fragment controls passed. Newline, two spaces and one digit each allow a malformed restart in the construction. Controls and unknowns halt the immediate search |
| Every non-ASCII scalar against the reader | 17,651 proper nonempty prefixes. Before the first digit, 17,573 cannot become a decimal or whitespace and 78 remain unresolved. These counts describe the Unicode set, with no token-frequency weighting |
| Top bounds against direct spellings | Eight cases passed. Zero permits all 999 tops. One permits 111 with 13 aligned and zero moved. Six and fullwidth ten leave zero in either band |

I also ran this check on the same revision using the chair’s four relayed cases.

```sh
CUDA_VISIBLE_DEVICES='' python3 -I -B - <<'PY'
import runpy
m = runpy.run_path('docs/research/WP-0120/progress120.py')
_, legal = m['scalar_index']()
for token, h, expected in [(2522,'e692','dead'), (174,'ef','unknown'),
                           (1869,'e599','dead'), (128819,None,'unknown')]:
    b = bytes.fromhex(h) if h else None
    result = m['partial'](b, True, legal)
    print(token, h, result, sorted(legal.get(b, ())))
    assert result == expected
assert '１'.encode().hex() == 'efbc91'
assert m['tops']('１') == m['tops']('1')
PY
```

IDs 2522 and 1869 had empty admissible sets. ID 174 admitted decimal values 0–9. Added ID 128819 had no certified ordinary bytes and remained unknown. I did not independently extract the tokenizer mapping, rank the saved scores, access a model or GPU, or run any policy on new histories. The assignment separates those measurements.

## Review map

Inspect [the frozen diff](https://github.com/jackgumpe/eledgercare/compare/4bb188d0e4afaf5bc85439180776d75a3fa5325f...982b115f9d0aad54f786e820de1aacba8ed7a843), [constructed checks](../../../research/WP-0120/progress120.py), [reader](../../../research/WP-0015/astra/formats.py), [policy](../../../research/WP-0118/policy118.py) and [byte test](../../../research/WP-0119/bytes119.py). The script uses the unchanged predecessor routines at the closed packet pin.

## Risks, disagreements, and unfinished work

The partial test requires exact ordinary bytes, known closure, correct numeric state and the pinned Unicode tables. Character feasibility alone cannot certify tokenization, budget, model behavior or placement. Horizontal padding can restart, change downstream masks or lose a previously recovered page. No archived alternative earns page credit.

## Handoff

Reviewers /001 and /002 should verify the byte premises and challenge the proposed horizontal restriction at the integrated freeze. The chair /003 owns unchanged publication, remote confirmation and disposition. Neither commit has been pushed by this author.
