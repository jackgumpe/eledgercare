# WP-0131 / 001: Independent systems review of the synthetic CPU fit

- Report path: `docs/agent-reports/eld-owner-probe/WP-0131/001_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0131, 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-6 as exposed by the session / xhigh requested, actual effort not exposed
- Execution environment: Claude Code CLI, session 97235f03-608a-4cca-af31-e7bec6b24bfc (ID from dispatch)
- Published by: eld-coordinator on behalf of the author, receipt pending
- Timestamp: 2026-12-30T20:50:10Z
- Repository / branch: jackgumpe/eledgercare / review/wp-0131-systems
- Base and inspected revision: dbb76375781816fd31e697647afd7b2a18149c2c, clean
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accept the bounded interpretation. No release blockers and no mandatory corrections.** The evidence supports success on tight synthetic strips, failure on the register, and keeping the incumbent.

## Checks I ran

| Check | Result |
| --- | --- |
| `score131.py` | Passed, all published counts reproduced |
| `diagnose131.py check` | Passed, all paired totals reproduced |
| `fit131.py check` | Passed, finite gradients, state unchanged, label, pixel and probe hashes equal `fit.json` |
| `read131.py replay` | Passed, 384 probes and 1,116 lines identical, output hash `3ec63ff8…8396` |
| `diagnose131.py replay` | Passed, 444 order fields identical |

I read the plan, diagnosis, findings and scripts as supplied in the dispatch. My own targeted searches confirmed the quoted examples on page 5 line 42, page 125 line 38 and “Miw hjjsc”. No order sentence has digits after its code, so the digits-only count of seven is sound.

## Findings

- **One fit.** `fit131.py:111` creates the output directory exclusively before the optimizer exists, so a repeat stops while that directory remains. Steps, batch size and threads stay within the assignment.
- **Separation.** The data check rejects full-string overlap among training, probes and register. Fonts and sampling rules are shared, as disclosed.
- **CPU scope.** Setup requires hidden accelerators, and each path confirms CUDA was never initialized. I found no network or external weight loading in the WP-0131 scripts.
- **Held weights.** All four register arms use one hash-checked state. Reference and page boxes are identical, so their equal scores are not independent evidence.
- **Failures.** Empty outputs cost their full length. Misses, repeated codes and zero exact pages remain visible.
- **Diagnostic.** Tightening gained 438 lines and lost none, with or without the word “Order”. The cuts use known template positions, and the findings correctly deny any field-detector claim.

## Optional improvements

1. The heading “identifies a crop problem” is slightly strong. “Identifies a crop-dependent failure” fits better. Training digits appear only with digits, capitals and a space, so tight crops nearly always show them at full height. The test cannot separate a crop defect from missing training variety.
2. The diagnosis plan requires exactly two large gaps. `cuts` checks only that a gap of at least 15 columns exists at each cut.
3. The preflight gradient runs in evaluation mode, so it does not exercise training-mode batch normalization.

## Gaps

- The source enforces 900 seconds only inside the optimization loop. I saw no record of the planned outer process timeout. The log ends at 38.18 seconds, so the limit was not approached. The 50.711-second process time is absent from `fit.json` and unverified here.
- Replay proves the checkpoint produces these outputs. It cannot prove that no earlier attempt was removed.
- Permitted commands excluded history and diffs. I did not independently compare c9b81a4adb55e6b25d0ef14c686e3f242d9498c0 with the current files. The supplied commit list places it after the primary predictions and before the diagnostic report.
- No command was denied. I ran no optimization and wrote no files.

## Handoff

eld-coordinator may publish this report unchanged and proceed to disposition with /002. This review releases no training, product or deployment work.