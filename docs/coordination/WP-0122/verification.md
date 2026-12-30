# Reproducing the byte comparison and useful-newline search

[Findings](../../research/WP-0122/findings.md) · [Protocol](plan.md) · [Reconstruction](cross.txt) · [Initial newline decisions](claims.txt) · [Separate storage work](storage.md)

## Exact evidence

Ubuntu coordination session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` owns `coordination/bootstrap` in jackgumpe/eledgercare. See the [assignment](assignment.md) for roles, branches, worktrees and constraints. The test extends the existing byte argument and Fable's [one-step recovery](../WP-0121/plan.md) to the earlier failure. It also prospectively searches for a useful newline. The chair implemented the capture, analysis and integration. Source contributors own their original commits. The chair published their work unchanged and recorded verbatim independent reviews with the reviewers' attribution.

| Milestone | Revision |
| --- | --- |
| Handoff from WP-0121 | `d55bb7d31355bbaf30fc84ddf908631a04da29fd` |
| Reservations and assigned starting point | `707a63f50d06155ae72666b41c6c6cd7e5a31f05` |
| /004 candidate and [report](../../agent-reports/eld-rd-carbon/WP-0122/004_2026-12-30_research_eld-rd-carbon.md) | `149cfe6fc6c05672570f8957e36b56b770afe9f8` and `23addc4955a6af2cdb4bb2d28345d4bba940e73f` |
| /005 candidate and [report](../../agent-reports/eld-decoder-systems/WP-0122/005_2026-12-30_research_eld-decoder-systems.md) | `1b6b93c02f8c9c66644f3b439f3af261460a9f3c` and `a2cfa19c055d41e9dab5a54ea95621c2cbffd357` |
| Protocol, fifteen rasters, source and review target | `a913990cd97f4d28f4aeb9073eb542ec3ebd1e8c` |
| [/001 independent review](../../agent-reports/eld-owner-probe/WP-0122/001_2026-12-30_review_eld-owner-probe.md) | `af0a5d73647a443a5ca72a2a05b6810e83b95c0e` |
| Integrated [source review receipt](source-review.json) | `844d145b97cb29d2389d2746425281e0e2c2efba` |
| One [spent GPU release](release.json) | `2db31fdd2436aae13ba76a967056272c8123141e` |
| Native evidence and chair return | `f1c5e2dd7c6fa9675320dd35bd6589c54c210769` |
| Separate post-run computation | `f8f65acd3fc226683fbb2f5214845d1797cd9949` |
| Findings and independent outcome review target | `b635259c22dd1171a5f303bae095df00c20e5fa1` |
| [/002 independent review](../../agent-reports/eld-math-reviewer/WP-0122/002_2026-12-30_review_eld-math-reviewer.md) | `969ac8f136bf20dafb9f8fc5d72273ba07b286a0` |
| Integrated [outcome review receipt](math-review.json) | `3ebaa90e4151af0ed6c7de3e210b32f2c0312e95` |

## Independent reviews

The continuing native contributors were prior authors of policy and layout work. Their exact sessions and requested settings are recorded in /004 and /005. They are not accepting reviewers. In /001 Claude Code 2.1.358 metered Opus 5.6 in session `101b281f-eddd-408f-a095-2cd3eee8d147`, with xhigh requested but no separate effort meter. The reviewer accepted the byte premise, real ranks and guard behavior and ran the two CPU suites, archived decision check and input hashes.

The chair addressed all three pre-run checks. The frozen CPU test rendered fifteen pages, reproduced the five archived choices, and passed the constructed controls and hook removal checks. The WP-0118 page scorer accepted all four new names. Using historical output with the new layout references deliberately failed stale geometry while preserving recognized text. Replaying the archived malformed middle page produced a reader error and two lost order credits on each new reference. A malformed three-page envelope, unlike a syntax error inside one page, stops the suite at native validation. A null parse cannot enter an accepted trial.

The source reviewer also identified a distinction between a diagnostic field in [recount122.py](../../research/WP-0122/recount122.py) and the protocol's first actual substitution. The [first-watch check](../../research/WP-0122/claims122.py) recomputes the first edited whitespace in the first attempt, verifies the recorded fork, separates untouched native LF and tests actual page success. We use that check for the result. The [separate computation](../../research/WP-0122/cross122.py) reads the same records and independently checks recorded choices and masks. It is limited to the observed cases. Evidence reuse is not independent inference.

In /002 the independent reviewer accepted the narrow conclusions at the findings pin. Antigravity CLI 1.6.5 requested `gemini-4-neon-xhigh` in conversation `fa0f8083-29e5-4a72-8bcf-85b614c9ef4c`. The reviewer identified as Gemini Neon. The CLI exposed no independent model or effort meter. The reviewer ran both suites, the two original manifest checks, archived choices, scoring and both replay checks. The review reproduced the two losses and the distinction between the two watched and two native newline cases. Keep the first-watch check primary if reusing the replay.

The reviewer relied on executable replay for raw evidence and left the installed tokenizer to the chair. The chair also opened the returned histories. On slots 8 and 14 the output begins the order text immediately after two newlines inside the box header. With the WP-0066 Python environment the chair used `tokenizers.Tokenizer.from_file` on the pinned tokenizer and `decode([k], skip_special_tokens=False)` on the IDs below.

| ID | Decoded fragment |
| --- | --- |
| 14 | Comma |
| 201 / 271 | One / two line feeds |
| 223 / 262 | One / two spaces |
| 343 | Space then open parenthesis |
| 14073 | `Order` |
| 18085 / 18369 / 24896 | 279 / 278 / 458 |
| 128828 | `<BLOCK>` |

The emitted block marker after a native newline is visible in the histories. The next score vector on those two layouts was never captured. Observing a restart there is enough to motivate testing a new trigger. Whether it would satisfy every alarm condition remains an open question.

## Installation, release and return

One isolated native Linux series used the unmodified pinned checkpoint at `0480966938291445591f69f08a13b041c073a96a`, the WP-0066 environment and the specified synthetic inputs. The actual scripts for the two installation captures, CPU checks, watched service, process checks and retirement appear under operations in the release. These historical commands are evidence only. No live lease remains. The coordinator first verified that the service and workspace were available, the sole advisory lock could be acquired, and the selected GPU had no compute job. This run used a new private directory under `~/eLedgerCare-Speed/WP-0122`. Existing calibration files, global settings, provider configuration, production code and older outputs were untouched.

Service `eld-wp0122-native-01.service`, invocation `f96989127e1b4a1186b9444896003999`, opened at 02:09:18 UTC on 2026-12-30. Supervisor 567511 observed no compute job, 14,912 MiB free device memory and 12,825,587,712 free disk bytes. Worker 567554 finished the warm-up and seventeen scheduled trials, with three recorded cancellations and no skipped trials. The supervisor collected 210 samples. Observed peaks were 7,418 MiB owned device memory and 14,989,338 bytes in the run directory. Free disk stayed at or above 12,819,976,192 bytes in these samples. The [terminal receipt](../../research/WP-0122/evidence/terminal.json) recorded a clean exit and zero compute jobs at 02:16:33 UTC. The [separate check](../../research/WP-0122/evidence/return.json) at 02:16:35 verified both processes absent, the service inactive, no compute jobs and successful reacquisition and return of the file lock. Installation, model, fixtures and rasters matched afterward. The CPU audit reproduced decoded bytes and IDs, candidate fragments and completions. This monitored series includes setup, evidence collection and cancellations. Its elapsed time is unsuitable for comparing performance.

## Offline reproduction

Start on the published packet with Linux CPython 3.12. The frozen study and result checks need only the standard library and checked-in bytes. Three manifests list earlier file dependencies. The initial minimal extraction failed at import because the test suite reuses `options121_test.py` from WP-0121. Both reviewer checkouts already included it. The [additional test manifest](test-inputs.sha256) pins that unchanged helper separately. The corrected extraction reproduced all eleven tests, the archived choices, the recorded decisions, scores, grades and the vocabulary and piece tables without changing source or evidence. The [packet checksums](SHA256SUMS) cover packet-specific source, data, evidence, publications and the brief. The [change inventory](inventory.txt) also lists the two shared documents and the manifest itself. The archive check extracts all listed packet files and all three dependency sets to private scratch. It repeats the comparisons and rebuilds the PDF there with the WP-0099 Typst 0.14.9 Python package.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=''
co=docs/coordination/WP-0122
rd=docs/research/WP-0122
sha256sum --check --quiet "$co/SHA256SUMS"
sha256sum --check --quiet "$co/offline-inputs.sha256"
sha256sum --check --quiet "$co/replay-inputs.sha256"
sha256sum --check --quiet "$co/test-inputs.sha256"
python3 -I -B "$rd/byte122_test.py"
python3 -I -B "$rd/layout122_test.py"
python3 -I -B "$rd/check122.py" | cmp - "$co/archived.txt"
python3 -I -B "$rd/cross122.py" | cmp - "$co/cross.txt"
python3 -I -B "$rd/recount122.py" | cmp - "$co/results.txt"
python3 -I -B "$rd/recount122.py" details | cmp - "$co/results.json"
python3 -I -B "$rd/claims122.py" | cmp - "$co/claims.txt"
```

To rederive the small encounter table and vocabulary receipt with the installed tokenizer, repeat the following offline steps. These are distinct from the standard-library replay.

```bash
modeldir="$HOME/models/Unlimited_OCR_2_04809669"
v66="$HOME/eLedgerCare-Speed/WP-0066/venv"
python3 -I -B "$rd/vocab122.py" "$modeldir/tokenizer.json" | cmp - "$co/vocab.txt"
"$v66/bin/python" -I -B "$rd/parts122.py" "$modeldir/tokenizer.json" | cmp - "$co/parts.json"
```

## Disposition

The historical control and the four new windows answer different questions. The byte check alone reached the previously hidden newline without recovering the page. Both combinations recovered it. On the new layouts, horizontal spacing preserved two pages the retry lost. Neither improved on A's order counts. No first watched newline survived. Keep A as a reference. A targeted trigger test on the near layout and a separate choice test on the far layout would isolate the next decisions. Neither test is released here. No production change, speed claim, general accuracy estimate, pruning or outstanding device lease.
