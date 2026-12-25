# WP-0090 / 003 · Independent evidence review of dense first-use replay

- Report path · `docs/agent-reports/eld-math-reviewer/WP-0090/003_2026-12-25_review_eld-math-reviewer.md`
- Reservation · [INDEX.md WP-0090 /003](../../../../INDEX.md#wp-0090--linux-long-decode-and-first-use-router-replay) · Review · `eld-math-reviewer` · `2026-12-25T06:06:29Z` · Status · **accepted** · Next · `eld-coordinator`
- Route · Antigravity CLI, requested `Gemini 4 Neon` at `xhigh` (`gemini-4-neon-xhigh`). Backend model and effort unexposed locally. Conversation `180d3a9f-0492-441c-9ffd-71aa70f55407`, chair records session.
- Checkout · `jackgumpe/eledgercare` · `review/wp-0090-replay` · `/dev/shm/eld-wp0090-01a2949b/w090-gemini`
- Revisions · Base `2a618ad1b844f389e07663230d0dbe1110230a98`, inspected `16ebfc07b6fc9f1639f0e81a3bf83e3e367d3c23`, source `5178460e1d31d7d6cd37cad9522678163b933ada`, release `2762fcd8896cf315ae0dba126a7e777c86bcb547`
- Related · [WP-0090/001](../../eld-rd-carbon/WP-0090/001_2026-12-25_research_eld-rd-carbon.md), [WP-0090/002](../../eld-owner-probe/WP-0090/002_2026-12-25_review_eld-owner-probe.md) · Uninvolved reviewer, no WP-0090 authorship · Chair publishes verbatim (remote receipt pending).

## Dispositions

I accept [WP-0090](../../../coordination/WP-0090/summary.json) at `16ebfc07b6fc9f1639f0e81a3bf83e3e367d3c23` with no blockers or required corrections.

- **Full first-use recovery** · Accepted (`passed = True`). Elapsed and decode pass `faster`, summing to `+130.420 s` after charging capture and disposal once (`30.905–33.402 ms`, median `32.189 ms`, total `0.258 s`).
- **Early and late persistence** · Accepted (`persistent = True`, combined `True`). `[30, 542)` and `[2366, 2878)` both pass `faster`. Middle `[1054, 1566)` is descriptive only.
- **Signed erosion** · Accepted as `unresolved`. Paired `early − late` (`6` negative, `2` positive) fails wins, hurdle and repeat floor, proving neither erosion nor constant saving.

## Eligibility, parity and lease return

All 36 slots (`0–35`) completed validly (`not_started = []`, `returncode = 0`, `released = true`, 224 sealed files in [checks.json](../../../coordination/WP-0090/checks.json)). Stock SHA256 digests match pinned outputs across slot 0, short `w09` slots 1 and 3 (`65eb1975...`) and all 33 dense `w02` slots (`a6fd2ec3...`). Diagnostic bank 1 spanned slots 1–3 (`incoming` `0, 210, 3,088`, ending `3,298` per layer) with `39,576` Q/K byte checks, `39,564` overwrite rechecks and 12 matching short digests confirmed directly between `trace-1.json` and `trace-3.json` before `0.934 ms` disposal. Timed G captured 12 banks inside `(e0, e1)`, ran `34,536` visits and disposed cleanly (`remaining = 0`, restored bindings). Timed E had zero visits. [return.json](../../../research/WP-0090/evidence/return.json) confirms clean teardown (`eld-wp0090-native-01.service` inactive, lock returned, `compute = 0`, `2,229` samples, unchanged weights, `4,613.5 s` wall, `17.5 s` load, `155.4 s` max slot, `7.477 GiB` peak Torch reserved, `12.745 GiB` min free disk, `7.50 MiB` run dir, `365.8 KiB` log).

## Worked check and reconstruction

Raw [time-6.json](../../../research/WP-0090/evidence/time-6.json), [time-7.json](../../../research/WP-0090/evidence/time-7.json), `trace-6.json` and `trace-7.json` (G Pair 0, AB) give slot 6 (E) `142.656 s` (`0.907 s` first choice + `141.458 s` decode + `0.291 s` tail, exact), `early 25.003 s`, `late 25.442 s`. Slot 7 (G) took `126.386 s`, `decode 125.360 s`, `early 21.859 s`, `late 21.921 s`, with 12 captures in `(e0, e1)` (`31.157 ms`) and disposal in `(e2878, phase2)` (`1.086 ms`) matching `costs_ns[0] = 32.243 ms`. Pair 0 `E − G` gains are `16.270 s` (`11.41%`) elapsed, `16.098 s` (`11.38%`) decode, `3.145 s` early, `3.520 s` late and `-0.376 s` (`-0.734 ms/step`) erosion.

All 32 raw `time-4.json` through `time-35.json` files yield G elapsed gains `16.270, 17.207, 16.625, 19.646, 18.350, 15.807, 11.581, 14.933 s` (4 AB, 4 BA), balanced `q = 16.739, 18.136, 17.079, 13.257 s`, `m = 16.909 s` (`16,908,603,209.25 ns`), `net_ns = 130.420 s`, no E/E veto.

| Endpoint | Wins | `m` (s) | Median `d` (`%`) | Hurdle (s) | R floor (s) | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `elapsed_ns` | 8/8 | `16.909` | `16.447 s` (`11.58%`) | `2.782` | `1.432` | `faster` |
| `decode_ns` | 8/8 | `16.899` | `16.273 s` (`11.55%`) | `2.966` | `1.520` | `faster` |
| `early_ns` | 8/8 | `2.685` | `2.764 s` (`11.00%`) | `0.760` | `0.781` | `faster` |
| `middle_ns` (desc.) | 8/8 | `3.011` | `2.916 s` (`11.45%`) | `0.848` | `0.738` | `faster` |
| `late_ns` | 8/8 | `3.206` | `2.928 s` (`11.94%`) | `0.744` | `0.332` | `faster` |
| `change` | 6 neg | `-0.462` | `-0.903 ms/step` (`m`) | `0.659` | `0.858` | `unresolved` |

For `decode_ns`, windows and `change`, I verified 8-pair math from [summary.json](../../../coordination/WP-0090/summary.json) (and checked that `interaction()` implies 3+ wins per order whenever 7 of 8 win). Trace extraction on pairs 1–7, stock parity and 224-file SHA256 checks rely on [report.py](../../../research/WP-0090/report.py).

## Nonblocking limits, carryover and next question

- **VRAM ratchet** · Each fresh bank capture (slot 1 plus eight G slots) added `58.0 MiB` (`60,817,408 bytes`) to `cuda_max_reserved_bytes` (`7,134` to `7,656 MiB`), while `owned_mib` stepped identically to `8,012 MiB` and stayed flat after disposal. Safe inside 12 GiB here, yet unpooled capture would hit 12 GiB near 80 requests.
- **Carryover and drift** · E after G beat the next E in 5 of 6 transitions (no slowdown carryover). Slots 30–35 shifted faster in both arms, compressing Pair 6 (`11.581 s`) and raising G's order term (`1.391 s`).
- **Bounds and next question** · Scope covers one loaded process, one dense family and one RTX 5070 Ti, with byte checks on the short-captured diagnostic bank and differing late text and guard histories. Next, test persistent bank reuse or a shared CUDA graph pool across mixed lengths to check whether the `+58 MiB` ratchet vanishes with byte parity intact before widening capture.

## Verification and handoff

Dispatch supplied routing, plan, README, WP-0090/001, WP-0090/002, release excerpt and WP-0090 scripts. I directly read `check.py`, `series.py`, `summary.json`, `release.json`, `checks.json`, `source-review.json`, `rasters.json`, lifecycle receipts, all 36 `time-*.json`, `trace-1/2/3/6/7/8/9/32/33.json` and `observations.json` slices. Standalone runs passed (`date -u`, clean `git status --short --branch`, `git rev-parse HEAD` at `16ebfc07...`, `python3 -I -B docs/research/WP-0090/check.py` exit 0 with `real torch decorator False`, `python3 -I -B docs/research/WP-0090/report.py --brief` exit 0 matching `summary.json`). Omitted `--torch-cpu`, `--render` and all GPU, model, write or external work. Handoff to `eld-coordinator` for verbatim publication on `review/wp-0090-replay` (remote receipt pending) and `WP-0090/004`.
