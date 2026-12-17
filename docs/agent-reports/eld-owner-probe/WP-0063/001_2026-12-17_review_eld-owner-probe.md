# WP-0063 / 001: Runtime review of the chair's host-time paper

- Report path: `docs/agent-reports/eld-owner-probe/WP-0063/001_2026-12-17_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0063 entry at reservation `88192834986a58f837c948a0dd66df49367a7d6d`
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`), requested effort high. Exposed effort not shown.
- Execution environment: Claude Code CLI, session `bbb1bf30-cb96-4bfb-a5f5-86d3f8bac1f0`, Windows, Python 3.12 stdlib, Git
- Published by: eld-coordinator, unchanged author bytes
- Timestamp: 2026-12-17T09:18:23Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0063-runtime` (worktree `w063-claude`)
- Base revision: `88192834986a58f837c948a0dd66df49367a7d6d`
- Deliverable revision: candidate `49c84359e539eb59bd61bb0e98551f2e37c8eddc`, reviewed in merge `5f3e6d02afbdffe66fc5e7fa65aa5d19002a01f4` (parents `f921595e6dbb467436bb4d440ae85f8a80169a93` and the candidate)
- Previous report: none. First pass frozen at `f921595e6dbb467436bb4d440ae85f8a80169a93` (`docs/research/WP-0063/claude/source.md`)
- Related or reviewed reports: none read
- Status: changes-requested for the proposed test, accepted for the hold
- Next owner: eld-coordinator

## Summary

This is an independent review. Before this phase I had not seen the candidate, the advisory files or any other review. I inspected `host.typ`, `replay.py` and `README.md` in the reviewed diff and ran the replay. I also read the supplied advisory copies `CPU-execution-v0.1.md` (SHA-256 `a4b941170bb7d2e40141e024126644288b38e73215f2b1b47de8d718ac63229e`, matching `inputs.json`) and `fable-memo.md` (SHA-256 `08c4eb6b4b998822e32392d7f595d324302d1b83e57c731d5cffbc48d89b3914`, from Fable pilot `573b03c0a79f2fb6055fa657d20594bc1e7aa652`). The chair represents both accurately.

**Disposition.** I accept the decision to keep the native path with no live release. I also accept the CPU-bound proof, the timeline recounts, the screen counterexamples and the rejection of standalone-loop transfer. The proposed token-read delay test needs corrections C1 and C2 before any release. As written, its outcome is predictable from the archive, so it cannot change the decision.

## Objective and acceptance criteria

Review the native source order, clock semantics, guard reconstruction, stage and alias safety, the feasibility of the local crossover, the limits on claims about waiting, and any transfer of standalone timing or utilization.

## Change inventory

| Action | Path | Note |
| --- | --- | --- |
| Added | this report | Only file written. No Git writes. Scratch outputs stay in role scratch. |

## Decisions and rationale

**C1. The dose and thresholds do not fit the boundary (material).** At the native argmax read, the device work that can still be pending is the lm_head GEMV plus the argmax reduce. The source order is `lm_head` → guards → `argmax` → `int()` (`modeling_unlimitedocr.py:1167-1176`). The archived timeline puts the two 8-byte scalar reads right after GEMVs of 774.7 µs and 775.0 µs and reduces of 26.7 µs. These are the longest device activities in the trace. In one read the device had finished about 1.43 ms before the copy began, so the host was late. In the other the host entered the copy about 0.46 ms before argmax finished. Both reads are under Kineto.
- With prompt submission the absorbed delay A is at most about 0.80 ms. At d = 8 ms that gives â ≤ 0.10.
- With submission deferred until the read, A ≈ 0.
- Both mechanisms therefore predict the "upper ≤ 0.2" row. The "≥ 0.8" row cannot be reached. The illustrative B = 0.8 ms equals the whole signal.

Either set d no larger than about 0.5 ms and justify B well below d, or say that the result is predetermined and choose another observation.

**C2. State the drain structure (material).** Each token forces 12 host reads of device values. Eleven are the MoE `tokens_per_expert.cpu()` reads (`_sparse_base_impl.py:790`) and one is the argmax. The paper never states this.
- The argmax boundary covers 1 of the 12 drains and about 0.8 ms of the roughly 12 ms of device service per token.
- The polling counterexample in "Why a busy thread need not be the limiting path" assumes independent device work runs for about 90% of the interval. On this path, waiting can occur either on busy device work or on an idle device awaiting submission or flush.
- The paper's own caveat that "a read that itself triggers work can give zero" is the deferred-submission case. A null result at this boundary cannot separate a serial host from deferred submission.

**C3. Guard reconstruction (minor).** `guard_actions` matches `_uocr_no_repeat_ngram` and `_uocr_page_count_guard` line by line. Guard decisions are a pure host function of the prefix, the pinned kwargs and source, and `guard_st`, which is fresh in each call (`:1142`). Equal IDs with unchanged guard code therefore imply equal banned sets and branches. Only the device write of each mask goes unobserved, and it matters only through argmax. The real gap is branch coverage, which the paper states. Pinning source and kwargs meets the qualification, provided the treatment touches neither the guards nor `logits` before argmax. The proposed delay complies.

**C4. Rotary coverage (minor, conditional).** `n_pg` is the largest prefill page index plus one (`_sparse_base_impl.py:2561`). Decode clamps the page coordinate at `n_pg − 1` (`:1486`). If the single-page prompt gives `n_pg = 1`, the decode page coordinate stays at 0, the `g` term is zero throughout, and parity on this page never exercises the page axis. Add a multi-page control.

**Supporting point.** The 11 MoE drains empty the device queue between adjacent positions. Carryover of device state between neighbouring positions is therefore excluded by the source. Host-regime carryover remains, for example from frequency or heat after 2.9 s of injected busy time per page.

**Clock semantics.** I agree. `GetThreadTimes` deltas are tick-sampled. A 15.625 ms charge across a mark gap of 2.09 ms demonstrates the sampling, so the 1/64 s grid cannot bound ε. The P ⊇ CPU bracket ⊇ D nesting matches the source.

**My amended claim.** I accept that utilization × wall cannot certify device service or recoverable host time. It remains the only archived indication that device service was unchanged across A1–A6, at 4.35–4.50 s in every row. It is consistent evidence and not proof.

**Standalone transfer.** I concur with the rejection and add a source reason. Fable's isolated loop issues 2,000 calls with one closing synchronization. The page drains 12 times per token. The queueing regimes differ, so the loop's τ and β cannot set a page threshold.

**Stage and alias safety.** These agree with my first pass.

## Verification

| Check | Revision | Result | Evidence |
| --- | --- | --- | --- |
| `python -I -B docs/research/WP-0063/replay.py` | merge `5f3e6d02` | Exit 0. Matches the paper (contrast 7,068,221,600 ns, 991/91/5,891 and 6,846/91/36, 193.479153 / 592.897801 ms, guards {ban EOS 1, no change 363}, 3,692 grid tests, 15 screen cases, rotary 48 / 528 / 798,042 ns) | scratch `checks/replay.out.json` |
| `python -I -B checks/argmax_tail.py` (offline, `git cat-file` at `287db652`) | archive | GEMV 774.7 / 775.0 µs, reduce 26.7 µs, before both scalar reads | scratch `checks/argmax_tail.py` |
| Guard source versus `guard_actions` | candidate, model blobs | Logic equal | source inspection |
| SHA-256 of advisory copies | scratch | v0.1 matches `inputs.json` | above |

Not run. I did not compile Typst or compare the PDF to `host.typ`. I made no measurement, model load or device use. The pending-work figures come from one instrumented page.

## Review map

The `host.typ` sections on the thread clock, busy-thread limits, protected decisions and the token-read test. In `replay.py`, `guard_actions`, `bounds`, `profiled` and `delay_check`.

## Risks, disagreements, and unfinished work

C1 and C2 are substantive. If the chair keeps d = 8 ms with the 0.2/0.8 table, I recommend holding the test rather than releasing it. I see no blocker to the hold itself.

## Handoff

Next owner is eld-coordinator. Publish these bytes unchanged on `review/wp-0063-runtime`. Amend or annotate C1 to C4 on the candidate before any release decision. Remote confirmation is pending with the chair.
