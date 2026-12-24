# WP-0088 / 003 · Independent evidence reconstruction and replay review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0088/003_2026-12-24_review_eld-math-reviewer.md`
- Reservation: [INDEX.md WP-0088](../../../../INDEX.md#wp-0088--linux-cpugpu-synchronization-and-core-topology)
- Category and author: review · `eld-math-reviewer`
- Route and session: Requested Gemini 4 Neon at `xhigh` via Antigravity CLI (actual backend and effort unexposed locally), session `2ab042bd-62e2-4dc1-9643-057737dee568` (chair records on return)
- Timestamp: `2026-12-24T20:57:39Z`
- Repository and branch: `jackgumpe/eledgercare` · `review/wp-0088-replay`, clean
- Exact base inspected: `f5d1c48a88e7a097fb1ecb7d91c6d934836f06aa` (release `f7942fe07fb737c5ff4e24772536cf17cab47de6`, source `5809cf08735555e3cb48a1280c45c840c155e790`, `/002` `bda1a2faaacb9148f54c3f3de7ddf98c69fad4e2`, evidence `b12d1fac29095bafff46ccd4a1b776743b4c50aa`, supplement `de0ac65f9daa8ea4c0f12fc921c6cfc47ec342e2`)
- Status: accepted for sealed evidence and retrospective findings within limits · primary withheld
- Next owner: `eld-coordinator`

## Disposition

**Keep the primary withheld at `copy census`, and accept the sealed evidence and retrospective conclusions within their limits.** All 80 slots completed with exact stock outputs, 489 verified seals, and safe device return (`881.48 s` elapsed vs `1,800 s` cap, `7,430 MiB` peak GPU, `14.01 GiB` minimum free disk, `16.79 MiB` peak directory, `0` compute jobs left). No release blocker prevents closing WP-0088 pending separate `/006` review of [recount.py](../../../research/WP-0088/recount.py), and no new hardware run is needed.

## Guard census and stream interpretation

Primary analysis failed because [timeline.py](../../../research/WP-0088/timeline.py) fixed host uploads at `24`, whereas slot 79 recorded `16` uploads and `112` stream syncs with all `88` count reads and `8` choice reads intact. Inspecting `_uocr_page_count_guard` in [hf-modeling_unlimitedocr.py.txt](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L605) confirms `logits[eos_id] = -inf` writes only when cumulative page markers `M(j) < 3`. WP-0083 slot 20 places markers at `0, 71, 209` (`M(j) = 2` on `194–201`, predicting `24` uploads), whereas WP-0088 slot 79 places them at `0, 70, 141` (`M(j) = 3`, predicting `16`). Per-step copy sizes and order match in both traces.

The four `Q` slots (`71, 72, 74, 77`) corroborate this transition in-series. Choice-site `stream.query()` reported ready exactly `141` of `210` times in every `Q` call. Reading [trace-71.json](../../../research/WP-0088/evidence/trace-71.json) confirms steps `1–141` were `100%` ready right after the guard's synchronizing scalar write, then steps `142–210` flipped `100%` pending once writes stopped after offset `141`. Slot 79's `choice_split_ns[0]` (`2.074 ms`) captures `lm_head` and `argmax` inside `[1176, 1177]`, not pre-entry GPU backlog.

## Paired contrasts and synchronization

Recalculating [supplement.json](../../../coordination/WP-0088/supplement.json) confirms no `U` veto and **unresolved** decisions for `P`, `S`, and `T` on all endpoints. Repeat floors are `290.85 ms` (`elapsed_ns`), `302.05 ms` (`decode_ns`), and `8.58 ms` (`read_ns`). On `elapsed_ns`, `P`, `S`, and `T` split `4–4` with block medians `m` (hurdles) of `-123.81 ms` (`502.26 ms`), `+151.51 ms` (`491.91 ms`), and `-10.23 ms` (`333.86 ms`). Median `decode_ns` is `9.76–10.02 s` (`46.49–47.72 ms/ID`), and `read_ns` is `96–103 ms` (`~1%` of decode). Pinning `P` to CPU 1 gave `0` migrations yet raised involuntary switches (`404–2,892`) and run-queue delay (`13.31–89.71 ms`). Zero-migration two-CPU calls still spanned `10.18 s` (`[9,10]` on CPU 9) to `11.60 s` (`[1,7]` on CPU 1), and cross-L3 `X` ran `90.5%` of choice samples in L3-0 (`3/8` zero-migration), realizing `/001`'s residence imbalance in reverse.

Slot 79 partitions cleanly to `553,590,704 ns` (`8.23%` kernels `45.54 ms`, `0.10%` copies `0.58 ms`, `91.64%` gaps `507.33 ms` split `58.92%` pre-API, `22.91%` launch API, `9.81%` launch-to-start, `0.03%` borders). Versus WP-0083 slot 20, kernels match at `24,548` (`3,068.5/token`), queued kernels are `298/24,547` (`1.21%` vs `0.81%`), and count-read backlog is `0 ns` (`0/88` vs `46,451 ns`, `1/88`). Untraced `Q` count probes (`99.2%–99.5%` ready) confirm low GPU backlog without CUPTI's `+49.8%` (`+184.04 ms`) inflation.

## Blockers, limits, and next work

- **Release blockers** None for closing WP-0088 with primary withheld, pending `/006`. Minimal future correction is computing expected uploads from actual guard predicates and excluding `choice_split_ns` from backlog claims.
- **Optional limitations** Both traces sit at constant regimes (`[1]*8`, `[0]*8`), CUPTI omits call-site identity, tracing inflates gaps, and `Q` corroboration is retrospective.
- **Next step** Stop targeting blocking reads or adaptive CPU pinning. Reduce the `~3,068` Python-dispatched kernels per token behind `~59%` pre-API and `~23%` launch-API host time via decode graph capture or op fusion.

## Operations and custody

- **Performed myself** Ran standalone `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0088/check.py`, and `python3 -I -B docs/research/WP-0088/recount.py --brief` (all exit `0`, `copy census` reproduced, `489` seals verified). Read `check.py`, `page_worker.py`, `hf-modeling_unlimitedocr.py.txt`, `WP-0087/study.py`, `WP-0086/series.py`, `WP-0069/activity.cpp`, `/002`, `source-review.json`, `checks.json`, `supplement.json`, and raw evidence JSONs (`opening`, `terminal`, `return`, `loaded`, `verified`, `fixtures`, `cutoff`, `output-20/79`, `time-78/79`, `valid-79`, `trace-71/79`, `observations`). Zero denials, writes, or hardware calls.
- **Supplied readings** Routing docs, assignment, plan, amendment, `primary-status.json`, `replay.md`, `recount.py`, `README.md`, `/001`, `/005`, `release.json` excerpt, and WP-0088 core scripts.
- **Unverified** External binaries, CUPTI library, and live host outside this checkout. Publication receipt pending `eld-coordinator`.
