# WP-0104 / 006 Independent mathematical reconstruction and decision review

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-math-reviewer/WP-0104/006_2026-12-28_review_eld-math-reviewer.md` |
| Reservation | `INDEX.md` WP-0104 row 006 · review · `eld-math-reviewer` |
| Route | Requested `gemini-4-neon-xhigh` at `xhigh` via Antigravity CLI. Environment reports Gemini Neon with XHigh effort requested only and no separate provider receipt. |
| Session and UTC | `716ab39e-ac50-434f-a71f-17412000a616`, recorded by chair on return · `2026-12-28T06:51:41Z` |
| Branch and base | `jackgumpe/eledgercare` · `review/wp-0104-models` · `601cee58589a289f58aa77ca33975b2bf5e52264`, clean |
| Disposition | **Accepted** for offline WP-0104 comparison. Next owner `eld-coordinator`, publication receipt pending. |

## Disposition

The offline comparison in `docs/research/WP-0104/README.md` is mathematically supportable and **accepted** with zero release blockers. All counts, bounds, worked examples and interaction formulas reproduce from actual source and WP-0103 records. No live GPU, model or code change is released.

## Supplied readings versus own operations

Dispatch supplied routing files, `assignment.md`, `budget.json`, `WP-0104/{README,grouping,device,independent,selection}.md`, `check.py`, `checks.txt` and `004`. Independently I ran `date -u`, `git status --short --branch`, `git rev-parse HEAD` and separate `python3 -I -B` invocations of `docs/research/WP-0103/recount.py`, `docs/research/WP-0103/budget.py` and `docs/research/WP-0104/check.py`. All six exited zero and matched `summary.json`, `budget.json` and `checks.txt` verbatim. I also read `hf-config.json.txt`, `hf-_sparse_base_impl.py.txt`, `hf-modeling_deepseekv2.py.txt`, `proposal.py`, `oracle.py`, `checked.py`, `transaction.py`, `probe.py`, `page_worker.py`, `position.md`, `WP-0102/README.md`, `WP-0103/{findings,plan}.md` and reports `001`–`003`. No writes, denials, device calls or external sources occurred.

## Independent reconstruction

- **Selection replay and sensitivity.** All 14 walks and winning intervals (`[0,3/29]`, `[3/29,17/22]`, `[17/22,1]` short and `[0,1/3]`, `[1/3,267/431]`, `[267/431,654/715]`, `[654/715,1]` dense) verify, and serial dominates `z > 1` since `H <= B`. Short `k=6` loses less (`139.153` ms) than `k=3` (`249.124` ms) only because all cutoffs lose above `z = 17/22`. Dense C's `k=6` lower bound (`+341.305` ms, `0.477` ms/attempt versus `8.231` at `k=2` and `2.060` from P) spans `-1516.9` to `+1845.5` ms across triples (two negative) and flips from `+883.735` to `-546.265` ms under length-dependent costs at identical means.
- **Submitted objections versus chair reconciliation.** In `004`, `T_Gamma(0) == T_Omega` contradicts its model by `a + g - h`, duplicating a row at `k=6` hides swaps, and `[T_Gamma(0)-T_Gamma(6)]/6` confounds width-two batching with twelve-versus-six weight locality. Its `11Xa` serial term reflects per-row removal, not pair-only dispatch, and chance overlap (`0.5625`) only refutes isolated uniform-cost grouping at `k=2`. `README.md` reconciles these via tighter predictor bounds (`1.149` dense C, `2.404` short C, valid since `T_C/(D+X) < T_A/D`), fixed-overlap distinct-row contrasts and `G' = G - 11(Xa+Bs)` from `002`.
- **Workload bytes and interactions.** Geometry verifies `F = 203,980,800` B, `Q = 117,964,800` B, `H = 184,320n` B, crossover `n = 1107` (`1,247/1,326` dense, `0/73` short), `6,881,280` B/expert, bijective slot recovery, `001`/`002` thresholds and `I = T11 - T10 - T01 + T00`.

## Preferred test, rival, falsifier and minimal notes

**Preferred first comparison.** Compare paired fixed feed-forward weights (`F`) against split-and-copy singletons while capturing routed IDs and weights on identical early and late attempts, then cross any winner with selective admission (`k=6` dense, `k=3` short) in four interaction cells. **Strongest rival.** Disjoint twelve-slot versus two six-slot GPU dispatch (`002`) against improved six-slot serial A, with `H` as late dense challenger. **Falsifier.** Any byte mismatch rejects a variant, and synchronized `F` savings within repeat variation or too small for the dense `k=6`/`k=2` gap falsify `F` and elevate slot dispatch.

**Blockers versus optional limitations.** Zero release blockers for WP-0104. Minimal optional notes before any live release are asserting `b <= b0` in `check.py` `bound()`, keeping `004`'s cross-overlap estimator excluded and noting `F`-versus-`H` parity equates read-only weights with FP32 writes.
