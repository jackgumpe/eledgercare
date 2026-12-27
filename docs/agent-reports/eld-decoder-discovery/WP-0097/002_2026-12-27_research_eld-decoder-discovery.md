# WP-0097 / 002 · Short suffixes predict some Linux OCR decisions

**Does repetition justify an exact two-position verification test?** Yes for the test. On the saved synthetic register a causal predictor turns 6,105 serial decode decisions into 4,477 simulated rounds if a verifier can reproduce both target decisions in one call on a hit. This is a count. We have no evidence of a faster or numerically equivalent verifier.

## Objective and acceptance criteria

Test the [fixed rule and proof](../../../research/WP-0097/proposals/README.md) on all sixteen [WP-0092 windows](../../../research/WP-0092/README.md) with separate histories, EOS, worked boundary cases and an identical control schedule. Require fewer simulated rounds than serial and repeat-last on the full register and with dense w02 removed. The offline count passes both comparisons. These are author checks pending independent review.

## Decisions and rationale

A missing 35-ID mask in [WP-0096](../../../research/WP-0096/history.py) leaves short exact continuations possible. The probe copies two IDs after a repeated 2–8 ID suffix in the last 1,024 committed IDs. Its key limits, tie break, controls and decision rule were committed before scoring. Only the first guess would enter a two-position verifier. A match there permits using the second **target** decision even if the second guess fails. Skipped starts cannot collect another hit.

The saved windows have 6,121 choices, including 16 prefill choices and 16 final stops. At all 6,105 decode starts, suffix lookup proposed 4,073 times, matched 3,045 first IDs and matched 2,385 complete pairs. Using the same denominator, these are 66.72%, 49.88% and 39.07%. The 2,032 abstentions include no credit. Repeat-last attempted every start and matched zero first IDs. That control is weak here. It does not establish that longest suffix is the best lookup rule.

| Disjoint rounds | Serial decisions | Rounds | Abstain | Attempt | First miss | First hit | Exact pair | Decisions per round |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 6,105 | 4,477 | 2,032 | 2,445 | 817 | 1,628 | 1,410 | 1.364 |
| Without w02 | 3,227 | 2,580 | 1,461 | 1,119 | 472 | 647 | 563 | 1.251 |
| w02, pages 4–6 | 2,878 | 1,897 | 571 | 1,326 | 345 | 981 | 847 | 1.517 |
| w09, pages 25–27 | 210 | 173 | 100 | 73 | 36 | 37 | 33 | 1.214 |

The 1,628 disjoint first hits include 218 wrong second guesses. None of the second target decisions was EOS. The worked checks exercise that missing case. Every saved stop took its own final round. Repeat-last used exactly the serial decision count in every window. Dense w02 supplied 981 of 1,628 hits. Removing it left 647 fewer rounds out of 3,227 decisions. These windows belong to one document.

## Risks, disagreements and unfinished work

Even with uniform serial cost and zero extra overhead, two-position cost divided by serial cost must be strictly below 1 + 1,628/2,445 overall and 1 + 37/73 on w09 for savings on those respective populations. A ratio of 1.6 would win overall and lose on w09 under these simplifying assumptions. Real draft, guard, rollback, cache, fallback and scheduling costs remain unknown. The [native loop](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1130) supplies one decision at a time. Matching an archive cannot prove that a different computation chooses the same ID or leaves identical state.

Keep the next scheduling test on the retained serial reference. For decoder discovery, first compare one two-position hit and a forced miss from the same prefix with serial. Reject on any decision, stop or resumed-state difference. A successful check would still leave page boundaries, EOS, numerical behavior across other prefixes, full-request timing and OCR quality unqualified. No runtime change is requested here.

## Change inventory and review map

[Source diff](https://github.com/jackgumpe/eledgercare/compare/5dec99d95364d5d0088a40a1328444ec5d5c1d07...c0d0fbcc432c79d19f2d21105d4d0bd12f0381b2) and [all counts](../../../research/WP-0097/proposals/results.txt).

| Added path | Purpose |
| --- | --- |
| `docs/research/WP-0097/proposals/README.md` | Frozen definition, proof, falsifiers and reproduction |
| `docs/research/WP-0097/proposals/probe.py` | Frozen input check in `windows`, predictor in `suffix`, streaming boundary in `predictions`, accounting in `score` and adversarial `tests` |
| `docs/research/WP-0097/proposals/results.txt` | Later evidence from standard output |
| `docs/agent-reports/eld-decoder-discovery/WP-0097/002_2026-12-27_research_eld-decoder-discovery.md` | Later report, reserved /002 |

## Verification

CPython 3.12.3 on Linux. Saved evidence at `b10a5e8260051c52ff26689c140989e2970e6884` is unchanged at dispatch. Commands below used candidate `c0d0fbcc432c79d19f2d21105d4d0bd12f0381b2` from the assigned repository root.

| Command | Result |
| --- | --- |
| `git diff --check 5dec99d95364d5d0088a40a1328444ec5d5c1d07 HEAD` | Clean |
| `git diff --name-status 5dec99d95364d5d0088a40a1328444ec5d5c1d07 HEAD` | Two source additions above |
| `python3 -I -B docs/research/WP-0097/proposals/probe.py \| tee docs/research/WP-0097/proposals/results.txt` | Passed all controls, digest and endpoint checks, page join and 16 windows in both rules |
| `python3 -I -B docs/research/WP-0097/proposals/probe.py \| cmp - docs/research/WP-0097/proposals/results.txt` | Identical bytes |
| `sha256sum docs/research/WP-0097/proposals/results.txt` | `d90f13c190ccd4fb9bdcc55909a84a91ae16670ccc96e296dc4fec5d0e80db1c` |

Both pipelines used `set -o pipefail`. Before freezing, a constructed full-pair example showed that a final EOS can itself incur a further miss. The test expectation includes that attempted round. No archive scoring preceded the freeze. No failed decisive check. No GPU, model, live timing, training, new dependencies or product work. Effects are confined to local files and commits.

## Handoff

| Field | Record |
| --- | --- |
| Reservation and category | [INDEX at dispatch](https://github.com/jackgumpe/eledgercare/blob/5dec99d95364d5d0088a40a1328444ec5d5c1d07/INDEX.md#wp-0097--parallel-decoding-and-heterogeneous-execution) · WP-0097 / 002 · research |
| Author | eld-decoder-discovery · OpenAI Codex session `01a2b640-bc5f-7261-94ed-37818fd0d7c8` · `/root/decoder_discovery` |
| Requested and observed | Reservation requests `gpt-6.3-astra` xhigh. Native Codex agent, specific backend variant and applied effort not exposed to this author. |
| Timestamp UTC | 2026-12-27T06:50:38Z |
| Repository and branch | jackgumpe/eledgercare · `research/wp-0097-proposals` · `/home/eledgercare/dev/eledgercare-worktrees/w097-proposals` |
| Base revision | `5dec99d95364d5d0088a40a1328444ec5d5c1d07` |
| Deliverable revision | `c0d0fbcc432c79d19f2d21105d4d0bd12f0381b2` |
| Previous and related | First report in this role. [WP-0096 / 004](../../../agent-reports/eld-coordinator/WP-0096/004_2026-12-26_verification_eld-coordinator.md) at `495bcda19a75ac486a7188a7eb5e2c7139682769` |
| Status and next owner | ready-for-review · eld-math-reviewer /005 to reconstruct predictions and partitions on the chair’s integrated revision |
| Publication | Local only. eld-coordinator to publish unchanged and confirm both remote objects. |
