# WP-0079 / 006: Runtime cross-review of the six-ID schedule proposal

- Path: `docs/agent-reports/eld-owner-probe/WP-0079/006_2026-12-22_review_eld-owner-probe.md`
- Category: review · Author: eld-owner-probe
- Route: claude-opus-5-5 via Claude Code. High effort was requested but is not exposed. Session `2bd9b701-a6bc-4789-b3b9-c3f8189a881a`
- UTC: 2026-12-22T18:42:12Z (`date -u`)
- Branch: `research/wp-0079-runtime`, clean. Reviewed HEAD `4a6f7a69a7344ce077a261c1c9fe7c9ad5517f26`. Packet base `41017ec05faed29cee993fcd5ab3fa50bbeded82`
- Independence: I wrote opening 002. I review the chair proposal and openings 001, 003 and 004 here. I do not certify 002.
- Status: ready-for-review · Next owner: eld-coordinator

## Checks I ran

| Command | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean at the SHA above |
| `python3 -I -B docs/research/WP-0079/check.py` | PASS. Output matches lines 1–31 of supplied `offline.txt` exactly |
| `python3 -I -B docs/research/WP-0079/trace.py` | PASS. Output matches the last 7 lines exactly |
| Read gate source lines 522–573 | No host sync before `topk`. This settles the gap that Fable left unchecked |

The proposal text, openings and other source excerpts come from the dispatch. I did not re-derive them.

## Runtime findings

1. **The transfer identity holds.** The 64 `int64` counts make 512 bytes, which matches the 88 nested transfers. Six `int64` IDs make 48 bytes. B keeps one blocking read at the same place.
2. **The first guard to check is host order against device order.** B uses device `idxs` for the packed rows and host-sorted IDs to choose experts. These agree only when the IDs are distinct. The diagnostic must check `sorted(ids) == topk_ids.view(-1)[idxs]` at every visit. Shape `(1,6)`, the range 0–63, `ep_size==1` and inference mode must be checked on the host after the read. If any check fails, the layer falls back to native. A device-side assert would add syncs.
3. **The narrowed B has a small ceiling.** It drops roughly three of the seven `sort_pack` kernels (zeros, scatter, sum) and the scan over 64 entries. The packing gather, the `idxs` scatter and combination stay. The loop-only gap over expanded history was 0.032 ms on the three-page input. A null result would therefore show little about wider dispatch simplification.
4. **Aliasing.** `x[idxs//6]` copies, so B's inputs keep native storage and offsets. My earlier suggestion to call experts on `x` directly would pass a view that shares storage with `identity`, which the shared branch reads later. The expert source has not been checked for in-place work, so the chair is right to defer that change.
5. **Gate-order calls.** The expert outputs are independent, so calling experts in gate order would not change the sum if native inverse placement is kept. Ascending order is still the smaller change.
6. **Bias in the waits evidence.** In the WP-0069 trace, GPU tracing slowed the host by 52%. That pushes the measurement toward looking host-bound. The finding that nothing was pending at the count reads is supportive but biased.
7. **Reset.** B carries no state from one request to the next. Only the router-key buffer needs a reset for each request.

## Positions

- **Priority at measured lengths:** agree. Dispatch first, router-key buffer next.
- **Priority at long prefixes:** agree. History comes first after length-matched `count_read` and `casts` readings.
- **Smallest experiment:** narrow it. I accept the narrowed B together with the offline fixture and the eight-pair rule. The eight pairs suit the variation seen between blocks.
- **Dissent:** I object to one consequence. The proposal says a valid miss would move the router-key buffer ahead. Given finding 3, a miss should rule out only the count-table representation. Before history is promoted at ordinary lengths, the wider exact change should be considered, meaning packing skipped behind an aliasing check.

## Limitations

These are host clocks taken before Entmax. Kernel time per copy, the long-prefix crossover and the expert source behind finding 4 are unmeasured. I made no writes, timings or device access, and nothing was denied. Publication receipt is pending.