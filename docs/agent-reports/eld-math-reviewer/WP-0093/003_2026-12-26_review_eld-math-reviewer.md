# WP-0093 / 003 · Independent outcome reconstruction for main projection replay

- Report path · `docs/agent-reports/eld-math-reviewer/WP-0093/003_2026-12-26_review_eld-math-reviewer.md` ([reservation](../../../../INDEX.md#wp-0093--linux-main-attention-projection-replay))
- Category and author · review, eld-math-reviewer · UTC `2026-12-26T06:46:52Z`
- Route and session · Antigravity CLI, requested Gemini 4 Neon xhigh, selected Gemini Neon xhigh (metering unexposed), session auto-assigned (`b9178aa0-4591-477b-ba7c-0d35c4cf4332`)
- Repo and revisions · jackgumpe/eledgercare `review/wp-0093-replay` (`/dev/shm/eld-wp0093-01a2949b/w093-gemini`), base `7bc69210b18d3ae37ef0f3d1391c6787e52b88fb`, inspected `6509e3c71f08fd8db339d6a150794281281a60e6`
- Related · [WP-0093 / 001](../../eld-rd-carbon/WP-0093/001_2026-12-26_research_eld-rd-carbon.md), [WP-0093 / 002](../../eld-owner-probe/WP-0093/002_2026-12-26_review_eld-owner-probe.md) · Status · accepted · Next owner · eld-coordinator

## Disposition

**Accepted with no release blockers or required corrections.** This independent non-author review verifies the sealed WP-0093 evidence and its non-adoption verdict (`faster=False`, `combined=False`) for incremental main Q/K/V graph replay.

## Supplied readings and performed checks

Dispatch supplied routing, plan, README, /001, /002, release excerpt and WP-0093 modules. I ran only the five authorized commands (`date -u` and `git status --short --branch` twice showing clean `review/wp-0093-replay`, `git rev-parse HEAD` confirming `6509e3c71f08fd8db339d6a150794281281a60e6`, `python3 -I -B docs/research/WP-0093/check.py` passing with `real torch decorator False`, and `python3 -I -B docs/research/WP-0093/report.py --brief` confirming `38` valid slots and `32` timed requests). Native views inspected `check.py`, WP-0086 `series.py`, WP-0087 `study.py`, WP-0091 `replay.py` and `allocator.py`, `release.json`, `source-review.json`, `checks.json` (`276` files), `summary.json`, WP-0090 `trace-1.json` and raw WP-0093 receipts.

## Timing reconstruction and decision

Raw `time-2/3.json` and `trace-2/3.json` reconcile Pair 0 (`AB`) exactly. Slot 2 (`A`) spans `9,231,697,553 ns` (`551,298,363` pre-choice, `8,660,880,031` decode with `46,773,867` step 0 and `8,614,106,164` rest, `19,519,159` tail). Slot 3 (`B`) spans `9,163,702,569 ns` (`541,495,967` pre-choice, `8,601,059,539` decode with `52,493,616` step 0 and `8,548,565,923` rest, `21,147,063` tail), including `6,955,492 ns` capture in step 0 and `280,703 ns` disposal in tail (`adjusted_ns=9,156,466,374`, `d=+67,994,984 ns` or `+0.737%`). Raw `time-4/5.json` and `trace-4/5.json` reconcile Control 0 (`AA` labeled `AB`) at `9,169,367,285` vs `9,356,898,775 ns` (`d=-187,531,490`, decode `-193,360,666`, step 0 `+1,312,000`, rest `-194,672,666`), which pairs with Control 1 (`+36.452 ms`) to set the `111.992 ms` repeat floor.

Every clock has `veto=False`. `elapsed_ns` splits `4/8` (`2 AB`, `2 BA`), median `d=-0.276 ms` (`-0.003%`), balanced `m=-7.938 ms` inside `171.933` hurdle and `111.992 ms` floor (`sign=0`, net `-54.915 ms`, `73.893` vs `73.948 s`). `decode_ns` matches (`4/8`, `d=-0.106 ms`, `m=-39.019 ms`, hurdle `149.550`, floor `123.551 ms`, `sign=0`, net `-340.528 ms`), the whole-vs-decode gap reflecting post-stop `tail_ns` spikes on `A` slots `7` (`135.8 ms`) and `11` (`187.8 ms`). `first_step_ns` slows `8/8` (`d=-7.039 ms` or `-15.720%`, `m=-7.219 ms` over `1.300` hurdle and `1.295 ms` floor, `sign=-1`, net `-56.646 ms`), tracking `54.307` capture (`6.763` median) and `2.307 ms` disposal (`0.286` median). Both `rest_ns` (`4/8`, `d=+6.932 ms` or `+0.081%`, `m=-32.216 ms`, hurdle `148.833`, floor `123.952 ms`, net `-283.881 ms`) and `adjusted_ns` (`4/8`, `d=+6.690 ms`, `m=-0.865 ms`, net `+1.699 ms`) stay `sign=0`. Preceding-`A` sums to `-90.083 ms` (`5/8` positive), and `following` (median `-8.503 ms`) shows no positive carryover.

## Memory, diagnostics and eligibility

Snapshots match `34+24B` MiB on side stream `1`. Above `7,134 MiB` (post-warm), router bank `1` adds `58 MiB` (`34` untagged, `24` pools `1–12`), eight timed main banks add `24 MiB` each (`+250 MiB` to `7,384 MiB`), and diagnostic banks `35–36` add `48 MiB` (`+298 MiB` to `7,432 MiB`, `264 MiB` in `132` pools). Slot `37` reuse is flat in total and tagged bytes, `26` non-capture slots and `36` gaps show `0` delta, retries are `0`, and weak refs hold `72` router (`0` at `34`, `37`) and `60` main (`60` at `36`, `0` after disposal).

Router bank `1` runs `7,140` visits/layer, bank `35` runs `630`, and main bank `36` carries `210` visits into slot `37` (`420` total), disposing before bank `35`. Diagnostics confirm `7,560` raw coordinates (`[274,1]` to `[342,3]`) and KV tails, `5,040`/`5,028` main and `7,560`/`7,548` router byte checks, twelve-layer digest parity across `35–37` and the WP-0090 pin. All `37` `w09` outputs match stock `65eb1975...` (`210` tokens, witness `211` coord calls), `36` main and `60` router weights stay invariant, and `release.json` (`source` `401e2f16...`, `release_commit` `ef86ecee...`), `terminal.json` and `return.json` verify the `384.8 s` run met GPU (`7,790 MiB` peak owned), disk (`10.51 GiB` min free), retirement and lock-return guards.

## Causal limits and next observation

This null outcome applies to the guarded Python wrapper (`25.8 MB` payload plus per-visit checks across `2,520` visits) amid `112–124 ms` repeat noise, sporadic stalls (slots `5`, `6`, `7`, `11`, `21`) and a `43–57 °C` rise (`2,962` to `2,947 MHz` near slot `21`), not replay generally. Still, `rest_ns` (`+6.93 ms` median or `<3 µs`/visit, `-32.22 ms` balanced) does not warrant a retained three-projection retry on `w09`. The smallest useful next observation is testing CPU core affinity to cut host jitter before wider capture boundaries.

Nonblocking limits are no `--torch-cpu` or `--render` run here, byte checks only on diagnostics, idle cached Torch pools after disposal and one synthetic input on one GPU. No denials, writes or external calls occurred. This inline report is my sole change, pending verbatim publication and remote receipt by `eld-coordinator`.
