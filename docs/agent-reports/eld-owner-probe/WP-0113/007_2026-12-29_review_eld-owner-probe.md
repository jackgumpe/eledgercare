# WP-0113 / 007: Review of the raw output diagnostic

- Report path: `docs/agent-reports/eld-owner-probe/WP-0113/007_2026-12-29_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: `claude-opus-5-6` requested and shown by the session. Effort xhigh requested, observed value not exposed
- Environment: Claude Code CLI, session `8dd8ae41-c3ac-42be-b020-5439887b6e87`
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T06:30:25Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0113-raw`
- Base and inspected revision: `b91cf58f26e3e33a7b9fd36afdad36cbab9a88e3`
- Related report: WP-0113 / 004, same role in an earlier session
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted for one separately supervised 278-slot raw series, subject to the chair's release steps below.** I found no source blocker and wrote none of this code.

## Findings

The dispatch supplied the plans, protocol, raw modules and scorers. I opened the raw supervisor, worker and CPU harness, the inherited input, parser, witness, router, bank and challenge code, and selected primary records.

- **Runtime change.** The raw supervisor, worker, document and CPU harness equal the primary files after the listed substitutions.
- **Separation.** The raw run has its own private directory, release and review receipt, and uses the same GPU lock. An existing series directory stops a second launch. Primary windows and lengths are never read as references.
- **Native checks.** Raw capture replaces only the page parser. Token, page, stop, witness, raster and digest checks remain. Later passes must still match the first Stock pass byte for byte.
- **Strict reading.** The offline scorer calls the same `visible_page` function. Rejected pages become empty and earn no credit.
- **Timing.** Strict parsing is outside every clock for both engines. These times exclude usable-document conversion and cannot replace the failed primary result.

## Checks run

| Check | Result |
| --- | --- |
| `precheck113.py` | Passed |
| `raw_precheck.py` | Passed. All 22 saved windows verified and page 67 rejected |
| `clocks113_test.py`, `quality113_test.py` | 8 tests passed in each |
| `offline-inputs.sha256` | All pins matched |
| Git status and HEAD | Clean at the assigned revision |

From the primary timestamps I estimate about 5,600 seconds if all four passes ran at Stock speed, against the 9,000-second limit. Dense window 2 took about 145 seconds against 420.

## Before release

1. **Record a passing `raw_cpu.py` run on this revision.** It was outside my allowed commands and I found no record of it here. An import fault in the raw document would otherwise appear only at slot 22, after admission.
2. **Confirm the launch checkout is complete.** This sparse worktree lacks the WP-0066 and WP-0086 coordination files.
3. **Recheck free disk.** The primary run fell to 11.62 GB, about 0.82 GiB above the floor.

## Limitations that do not block

- A missing or empty page still stops the run before that window's IDs are saved. The plan accepts this failure.
- The offline scorer catches only `RuntimeError`. A badly nested table could stop scoring, though saved output would survive.
- The precheck fills windows 24 to 64 with reused primary output. It predicts nothing about rejections there.
- The offline pins omit the WP-0113 files themselves. I did not check those against `cpu.sha256`.

## Not checked

No GPU, model, native build or fresh render was used, and no command was denied. The raw release and receipt do not exist here yet, so I could not review their values.

## Handoff

This report is the only change. The chair should publish it verbatim, complete the three steps and bind the release to the inspected revision. Any change to guarded source needs another review.