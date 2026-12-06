# WP-0056 / 001: Independent Saved-Output Replay and Source Review

- **Report:** `docs/agent-reports/eld-math-reviewer/WP-0056/001_2026-12-06_review_eld-math-reviewer.md` (`INDEX.md` WP-0056 `/001`, category: review, published unchanged by `eld-coordinator`)
- **Author / model / session:** `eld-math-reviewer` (independent non-author), Gemini 4 Neon (`xhigh` requested; `XHigh` selected in Google Antigravity CLI; backend-applied effort unexposed), session `9332267c-0e28-494d-9f19-1d4c96684bc3`, CPU-only stdlib Python `3.12.10` (`-I -B`; no device/model/network calls)
- **Pins:** candidate `4ea37b302544de47595ce5aa4073a8d33fd456ee`; frozen checker `000ce4df16e9db6db07da7b2592a00c0be32f828` (`docs/research/WP-0056/review/check.py`, SHA-256 `9a2c002806855ad9c1b2926755db6b8d958bb9e394ca0be87be9348ffb556f1a`, unmodified); frozen evidence `c59805f1adffa0dca1495eb478aa3b1b36b82695`; replay output `docs/research/WP-0056/review/result.json`

## Verdict & Six-Read Replay

**Verdict: `FAIL_SPREAD`** (unmodified `check.py` CLI exit `1`, matching `summary.json`). All `6/6` assigned reads completed in one resident process (PID `23024`, main TID `28840`; cold load `46.399112 s`; excluded `00-warmup` `28.184767 s`, `57` IDs, `stop`), passed `6/6` exact WP-0015 dense AB archive parity (`363` IDs, raw text, source-linked `page-001.json`, `stop`, `forward_count=364`, `ngram_guard=page_guard=364`, `stream_put=363`, `kernel_path="triton_import_failed_dense_fallback"`, 1 unchanged model fingerprint), monotonic `ns` clocks, `7,480,541,184 B` (`6.967 GiB <= 8 GiB`) reserved VRAM, and `<= 48.33 s <= 120 s`.

| Row | `outer_sync_ns` (`s`) | `first_cb->gen_end` (`s`) | Main TID CPU (`s`, `u/k`) | GPU `gfx/mem` MHz (`n`) |
| --- | ---: | ---: | ---: | --- |
| `01-A1` | `47,636,237,700` (`47.636238`) | `46.896659` | `46.66` (`33.77/12.89`) | `2715–2962 / 7001` (`22`) |
| `02-A2` | `47,938,851,600` (`47.938852`) | `47.322341` | `47.13` (`33.44/13.69`) | `2887–2962 / 7001` (`22`) |
| `03-A3` | `47,417,346,400` (`47.417346`) | `46.780913` | `46.77` (`34.19/12.58`) | `2662–2962 / 7001` (`22`) |
| `04-A4` | `47,948,309,400` (`47.948309`) | `47.323977` | `47.13` (`33.92/13.20`) | `2632–2947 / 7001` (`22`) |
| `05-A5` | `48,330,587,900` (`48.330588`) | `47.748225` | `47.52` (`34.58/12.94`) | `2730–2947 / 7001` (`22`) |
| `06-A6` | `40,786,045,000` (`40.786045`) | `40.132141` | `40.31` (`29.69/10.63`) | `2947–2947 / 7001` (`19`) |

- **True integer spread:** `max_ns = 48,330,587,900` (`05-A5`), `min_ns = 40,786,045,000` (`06-A6`), `span_ns = 7,544,542,900`. Under `20 * span_ns <= min_ns`, `150,890,858,000 > 40,786,045,000` (`margin_ns = -110,104,813,000`, exact `75445429/407860450` = **`18.4979%`** `> 5%`; `first_cb->gen_end` = `18.9775%`; `01-A1..05-A5` alone spanned `1.9260%`).

## Source, CPU/Clock Scope & Discrepancies

- **Source & boundaries (`4ea37b30`):** `stock.py` runs `00-warmup` + `01-A1..06-A6` via unchanged WP-0055 `run_row(..., observed=False)` with `verify_teardown` asserted before/after (tool 3/4 clear, profiler off). `supervise.py` enforces ordinary-user token (`integrity_rid=8192`, `25` admitted desktop `C+G` contexts), `120 s` per-row progress-marker timeout, `2026-12-06T15:37:00Z` cutoff, and `~2 s` `nvidia-smi` polling (`166` samples over `359.7 s`, `8,876 MiB` peak used, `0–12%` util).
- **CPU/clock interpretation & limits:** Main-thread `GetThreadTimes` stayed `97.9–98.8%` of wall time on all 6 rows and dropped with wall time on `06-A6` (`47.52 -> 40.31 s`) while GPU clocks held `2947/7001 MHz` (`56.9–58.8 °C`, `68.3–71.0 W`), ruling out GPU downclocking or long OS blocking. Limitations: `cpu_times()` brackets post-sync parity/publish work (`~1 s` extra process CPU) and omits CPU frequency, P/E-core affinity, and IPC; `stock.py` omits a persisted teardown JSON and parity-triggered abort.
- **Discrepancies:** Zero numeric discrepancies (`0.0` diff vs `summary.json`/`.call.json`; `54/54` raw artifact SHA-256s match). Published `evidence/` relocated `stock.py`'s `rows/*.cpu.json` to `evidence/cpu/`, allowing unmodified `check.py` to pass `no_unexpected_row_entries=true` without an adapter.
