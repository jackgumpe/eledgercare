# Timing the main projections in isolation

[Findings](findings.md) · [Pair chart](pairs.svg) · [Protocol](README.md) · [Offline checks](reproduction.md) · [Full precision JSON](../../coordination/WP-0094/summary.json)

Each sweep issues 2,520 ordered layer visits. A calls the native modules inline and B uses the resident graph. All durations are in milliseconds unless stated otherwise. Savings are A minus B. Positive values favor replay. Rounding follows full precision arithmetic.

## Matched comparisons

The primary clock ends at the final synchronization. Host issue ends immediately before that synchronization. The drain is the difference. A/A controls use the subtraction order of the corresponding treatment pair.

| Round | Order | A | B | A total | B total | Total saved | Saved % | Issue Δ | Drain Δ | AA labels | AA total Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 0 | 1 | 119.280 | 106.398 | 12.882 | 10.80% | 12.850 | 0.032 | 2 − 3 | 1.426 |
| 2 | BA | 5 | 4 | 119.168 | 106.609 | 12.558 | 10.54% | 12.529 | 0.029 | 7 − 6 | -1.184 |
| 3 | BA | 9 | 8 | 120.117 | 106.926 | 13.191 | 10.98% | 13.159 | 0.032 | 11 − 10 | -0.219 |
| 4 | AB | 14 | 15 | 119.338 | 107.367 | 11.972 | 10.03% | 11.948 | 0.023 | 12 − 13 | -0.473 |
| 5 | AB | 18 | 19 | 119.307 | 106.358 | 12.949 | 10.85% | 12.916 | 0.033 | 16 − 17 | 1.015 |
| 6 | BA | 23 | 22 | 119.615 | 108.028 | 11.588 | 9.69% | 11.561 | 0.027 | 21 − 20 | 0.848 |
| 7 | BA | 27 | 26 | 128.450 | 107.703 | 20.748 | 16.15% | 20.713 | 0.035 | 25 − 24 | -0.105 |
| 8 | AB | 28 | 29 | 128.980 | 114.406 | 14.574 | 11.30% | 14.552 | 0.022 | 30 − 31 | 0.753 |

## Decision checks

Paired median and balanced saving use different estimators. The balanced value is the median of the four adjacent opposite-order block means. The hurdle measures variation and order sensitivity. The floor uses the largest two-round mean absolute repeat difference.

| Clock | Wins | Median Δ | Median % | Balanced | Hurdle | Repeat floor | AA veto | Total Δ | Direction or failed checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Host issue | 8 | 12.883 | 10.81% | 12.622 | 1.283 | 1.304 | No | 110.228 | Faster |
| Synchronized completion | 8 | 12.915 | 10.83% | 12.651 | 1.290 | 1.305 | No | 110.462 | Faster |

| Clock | Rounds | AB Δ | BA Δ | Mean | Order contrast | AA mean | AA mean absolute |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Host issue | 1–2 | 12.850 | 12.529 | 12.689 | 0.160 | 0.124 | 1.304 |
| Host issue | 3–4 | 11.948 | 13.159 | 12.554 | -0.605 | -0.345 | 0.345 |
| Host issue | 5–6 | 12.916 | 11.561 | 12.239 | 0.677 | 0.929 | 0.929 |
| Host issue | 7–8 | 14.552 | 20.713 | 17.632 | -3.080 | 0.327 | 0.420 |
| Synchronized completion | 1–2 | 12.882 | 12.558 | 12.720 | 0.162 | 0.121 | 1.305 |
| Synchronized completion | 3–4 | 11.972 | 13.191 | 12.581 | -0.610 | -0.346 | 0.346 |
| Synchronized completion | 5–6 | 12.949 | 11.588 | 12.269 | 0.681 | 0.931 | 0.931 |
| Synchronized completion | 7–8 | 14.574 | 20.748 | 17.661 | -3.087 | 0.324 | 0.429 |

## Time by stage

Arm medians use the eight treatment pairs only. Dividing the paired median by 2,520 converts the scale to microseconds per layer visit. Individual visits were never timed.

| Stage | A median | B median | Median Δ | Δ per visit (µs) | A summed | B summed | Total Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Host issue | 119.417 | 107.112 | 12.883 | +5.112 | 973.744 | 863.516 | 110.228 |
| Drain | 0.064 | 0.035 | 0.030 | +0.012 | 0.511 | 0.277 | 0.234 |
| Completion | 119.477 | 107.146 | 12.915 | +5.125 | 974.255 | 863.794 | 110.462 |

Acquisition took 5.977 ms and disposal took 0.372 ms. The eight-pair balance after charging both once was **104.112 ms**. The sum of preceding A minus B was 101.254 ms. The median of first following A minus second following A was -0.266 µs.

## All 32 scored sweeps

The [raw record](evidence/sweeps.json) contains all three clocks per sweep. The last two columns use only synchronized completion. The three [verification sweeps](evidence/parity.json) preceded measurement and remain excluded.

| Index | Round | Contrast | Path | Issue | Drain | Total | Preceding A − B | Following A1 − A2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | AB | A | 119.213 | 0.067 | 119.280 | — | — |
| 1 | 1 | AB | B | 106.363 | 0.035 | 106.398 | 12.882 | 1.426 |
| 2 | 1 | AA | A | 120.780 | 0.068 | 120.847 | — | — |
| 3 | 1 | AA | A | 119.352 | 0.069 | 119.421 | — | — |
| 4 | 2 | BA | B | 106.574 | 0.035 | 106.609 | 12.812 | -1.487 |
| 5 | 2 | BA | A | 119.103 | 0.064 | 119.168 | — | — |
| 6 | 2 | AA | A | 120.583 | 0.071 | 120.654 | — | — |
| 7 | 2 | AA | A | 119.403 | 0.068 | 119.471 | — | — |
| 8 | 3 | BA | B | 106.894 | 0.032 | 106.926 | 12.545 | 0.503 |
| 9 | 3 | BA | A | 120.053 | 0.064 | 120.117 | — | — |
| 10 | 3 | AA | A | 119.547 | 0.067 | 119.613 | — | — |
| 11 | 3 | AA | A | 119.327 | 0.067 | 119.395 | — | — |
| 12 | 4 | AA | A | 120.109 | 0.064 | 120.173 | — | — |
| 13 | 4 | AA | A | 120.581 | 0.065 | 120.646 | — | — |
| 14 | 4 | AB | A | 119.280 | 0.059 | 119.338 | — | — |
| 15 | 4 | AB | B | 107.331 | 0.035 | 107.367 | 11.972 | 1.015 |
| 16 | 5 | AA | A | 119.914 | 0.064 | 119.979 | — | — |
| 17 | 5 | AA | A | 118.901 | 0.063 | 118.964 | — | — |
| 18 | 5 | AB | A | 119.240 | 0.068 | 119.307 | — | — |
| 19 | 5 | AB | B | 106.324 | 0.035 | 106.358 | 12.949 | -0.848 |
| 20 | 6 | AA | A | 118.327 | 0.062 | 118.388 | — | — |
| 21 | 6 | AA | A | 119.171 | 0.065 | 119.236 | — | — |
| 22 | 6 | BA | B | 107.993 | 0.035 | 108.028 | 11.209 | -0.504 |
| 23 | 6 | BA | A | 119.554 | 0.062 | 119.615 | — | — |
| 24 | 7 | AA | A | 120.050 | 0.070 | 120.119 | — | — |
| 25 | 7 | AA | A | 119.957 | 0.058 | 120.015 | — | — |
| 26 | 7 | BA | B | 107.668 | 0.035 | 107.703 | 12.312 | -0.530 |
| 27 | 7 | BA | A | 128.380 | 0.070 | 128.450 | — | — |
| 28 | 8 | AB | A | 128.922 | 0.058 | 128.980 | — | — |
| 29 | 8 | AB | B | 114.370 | 0.035 | 114.406 | 14.574 | 0.753 |
| 30 | 8 | AA | A | 119.969 | 0.063 | 120.032 | — | — |
| 31 | 8 | AA | A | 119.222 | 0.058 | 119.279 | — | — |
