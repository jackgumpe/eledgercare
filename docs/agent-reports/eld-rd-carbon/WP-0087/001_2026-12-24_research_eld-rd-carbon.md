# WP-0087 / 001 · Can a monitoring effect clear repeat variation?

**Compare each observation change to its own adjacent full run. Require a margin above identical repeats as well as the [balanced decision](../../../research/WP-0086/README.md#timing-and-falsification).** Keep the combined configuration unchanged. Select a host phase for investigation only if the detailed clocks survive a separate sensitivity check.

## What changed before

I reconstructed all 24 combined B documents from [WP-0086 receipts](../../../research/WP-0086/evidence/). Each document had 6,105 IDs. Sum first-choice-to-stop time over the 16 calls before dividing by 6,105. Medians over eight executions per chronological group follow.

| B grouped by comparator | Whole document s | Decode ms/ID | w09 decode ms/ID |
| --- | ---: | ---: | ---: |
| A | 312.437 | 49.311 | 49.344 |
| R | 299.310 | 47.140 | 47.261 |
| E | 289.283 | 45.493 | 45.414 |

The same code drifted across groups. In consecutive B documents 9 and 10 (zero-based), w09 differed by 558.779 ms. Fifteen other calls separate those windows. This supplies no adjacent-request noise floor. In A versus B, B won eight times on w09 but its 1,154.285 ms balanced median missed the 1,344.492 ms hurdle from order. Decode alone also missed, 1,142.288 versus 1,327.446 ms. A short repeat on this selected window cannot explain the earlier multi-hour shift.

## Rotate position and order together

Let S denote F paired with F, and N, L, D denote F paired with that mode. Use rounds `SNDL NLSD LDNS DSLN LDNS DSLN SNDL NLSD`. In each round put the reference F first (+) or second (−) according to `+ − − + + − − +`, including virtual labels on S. Each pair occupies every position once per order. Every ordered transition between different pairs occurs twice within rounds.

Repeating the first four rounds unchanged would confound position with order. With no treatment effect, suppose the first minus second time by pair position is (−6,+6,−6,+6) ms. N would show eight apparent +6 ms savings. The proposed rotation gives four +6 then four −6. Carryover across rounds can still persist.

For each mode X use signed d = F−X in ns from render through synchronized publication. Positive favors X, so D overhead is negative. In each adjacent two-round block average the two differences to get q and halve their order-specific difference to get r. With m = median(q), require ≥7 wins, ≥3 per order, four positive q and m > 2 max(median|q−m|, median|r|). Mirror for slowdown.

For identical-pair differences e use U = max over blocks of (|e₁|+|e₂|)/2 on the same endpoint. Also require |m| > U. The triangle inequality makes U cover any sign assignment of the observed repeat gaps within blocks. It cannot bound unobserved disturbances. For gaps (1,−3,2,−4,7,−1,2,3) ms, U = 4 ms and equality fails. Show all gaps, chronology and the placebo decision. A directional S pass flags residual order bias. Withhold attribution pending reconciliation.

## What each contrast can support

- F−N measures the optional [clock path](../../../research/WP-0086/chronology.py) removed. Name any input clocks removed too. N has no choice-based decode duration. F−L measures the lighter witness bundle with common choice clocks. Split at first choice and stop. The [full witness](../../../research/WP-0067/paired_observer.py#L144-L157) checks 2,520 positions in the tail. A tail-only saving cannot explain faster token generation.
- In D partition 210 inter-choice intervals into disjoint spans and residual, including waits. Reconcile exactly. Check 12 attention visits and 11 mixture visits per step. For a recurring lead require the same leader in all eight D calls and require its smallest per-call lead over the runner-up in summed milliseconds to exceed both the largest absolute matched D−F decode shift and the decode U. Report sensitivity to unequal callback counts. Offset between phases can hide probe cost. A reversal or failed margin leaves the ranking open.
- Preserve [common checks](../../../coordination/WP-0087/plan.md), exact stock, markers 0,70,141, natural stop, reset and restoration. Mark any omitted optional checks explicitly. Stop on coverage, parity or safety failure. No host share, even near-full thread occupancy, proves device cost or removable delay.

## Record

- Research · eld-rd-carbon · 2026-12-24T15:36:30Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0086/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`. Requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0086 /001 author, distinct from chair. No self-acceptance.
- jackgumpe/eledgercare · `research/wp-0087-design` · `/dev/shm/eld-wp0087-01a2949b/w087-astra`. Base `0214798c3fb50ead10b78a53bf38b1759d75c768`, clean inspected dispatch `3483bd13230ca7b43ccc055196036c80b19218bd` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` verified sampled file hashes against the WP-0086 inventory at evidence `f1f12a6704b05420c655240892fc94cb82b7e921`, reconstructed 384 B window clocks and A-group w09 pairs, checked schedule and examples. No new measurement, model, device or external work.
- Only [reserved](../../../../INDEX.md#wp-0087--linux-decode-timing-and-observer-cost) addition `docs/agent-reports/eld-rd-carbon/WP-0087/001_2026-12-24_research_eld-rd-carbon.md`. No staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
