# WP-0106 / 005 · Source and runtime review of the competing kernel designs

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0106/005_2026-12-28_review_eld-owner-probe.md` |
| Category, author | review, `eld-owner-probe` |
| Route | Requested claude-opus-5-6 at xhigh via Claude Code. The session identifies itself as claude-opus-5-6. Applied effort is not exposed. Session a21b29a2-8a9f-43d1-9593-c8af865f0f26 as stated by dispatch |
| Timestamp | 2026-12-28T09:19:17Z at start |
| Repository, branch | jackgumpe/eledgercare, `review/wp-0106-runtime`, worktree w106-claude |
| Inspected base | `f921551d5ee5f71c00b9856482312e300f4aa25a`, clean |
| Reservation | INDEX.md WP-0106 /005 |
| Status, next owner | accepted as an offline design comparison, `eld-coordinator` |

## Disposition

**I accept the [integrated study](../../../research/WP-0106/README.md) with no blocker to its publication.** Three gaps in the controls must be closed in any later device protocol. I authored no material in this design. This acceptance releases no execution.

## Required before a device release

1. **Cover every input column.** The listed address columns and the dense signed control share a blind spot. A kernel that reads weight column 7 in place of column 5 passes both, because the signs match and column 5 is never the active input. Sweep all 1,280 gate and up columns and all 896 down columns for each digit. Only the input changes within a digit. Until then, do not call operands verified.
2. **Read each signature at one output.** The panel puts twelve probes at outputs 71–82, which span two 16-output tiles. A library that varies its order by output would return a mixed signature. Repeat the twelve rows across all outputs and rotate them so each output sees every probe.
3. **Test conversion separately.** Far32 with a truncating BF16 conversion gives the same twelve digits as Far32 with nearest-even. Add rows with products (1, 2⁻⁸) and (1+2⁻⁷, 2⁻⁸). Nearest-even gives `0x3f80` and `0x3f82`. Each sum is exact in FP32, so order cannot matter.

## Source findings

- **Cause.** Pair and split replays of the grid gave identical digests on all 1,413 pairs. That weakens stale-buffer and timing explanations. The grid changed 1,552 of 17,326,848 dense gate words. I would expect a systematic wrong operand to change far more. Rounding is the more likely cause, but it remains unproven.
- **Projection swaps.** `_linear` in [slot.py](../../../research/WP-0105/slot.py) accepts any one projection. A custom down kernel after gather needs the product tuple joined into one contiguous tensor. Charge that copy.
- **Matched tiles.** The guard in [challenge105.py](../../../research/WP-0105/challenge105.py) only clamps IDs, so duplicates reach the kernel. The README's safe-ID substitution is mandatory for this schedule.
- **Transport.** Direct copy is feasible as 24 fixed launches. `Replay` exposes only stage outputs, so staged weights need caller-owned buffers before they can be compared or poisoned. The observer also always builds the duplicate bank, so memory claims need a separate harness.
- **Selective correction.** `Replay.run` already blocks on one validity flag. A whole-round abstain flag could share that readback. Host-selected fallback per projection adds synchronization between projections.

## Fable /004 and /008

I accept the counterexample and the chair's corrections. The fallback probabilities remain unadopted. The native accumulator is not established as FP32 nearest-even. Under the README's own rejection rule, the certificate must therefore abstain everywhere today. Keep this option last.

## Recommended order

1. Run the full operand sweep, conversion rows and arithmetic panel on the native singleton and frozen grid at both widths.
2. Compare packed copy with the existing gather, then direct copy with packed copy.
3. Build an explicit tree only for a shape whose native signature matches and survives held-out probes.
4. Apply the seven-stage gate, then timing. Test tile sharing and retention separately before combining them.

**The strongest rival is direct copy with native projections.** It avoids the unknown reduction order and could remove the 420 MiB bank. It wins if no listed order survives. Its 24 launches could still cost more than they save.

## Checks and gaps

| Command | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Time, clean branch and base above |
| `python3 -I -B docs/research/WP-0105/crosscheck.py` | Passed, reproduced the findings figures |
| `python3 -I -B docs/research/WP-0106/check.py` | Passed, agrees by eye with the retained `checks.txt` |
| `python3 -I -B docs/research/WP-0105/recount.py` | Passed, zero split disagreements |

I opened the prior observer, plan, fixtures, protocol and part of the recount. The README, four memos and both kernels came as supplied readings. The three control gaps are my hand derivations and were not executed.

One read used a wrong path for the native layer source, and I did not open the correct file. I did not inspect Triton lowering, generated instructions or the linked Triton documentation. The interactive tree and brief were not under the WP-0106 paths and are unreviewed. These are limitations, not blockers.

There were no denials, writes or external effects. Publication receipt is pending with `eld-coordinator`.