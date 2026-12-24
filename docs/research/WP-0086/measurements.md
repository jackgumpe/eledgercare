# Measurement tables for the 48-page comparison

Read with the [findings](findings.md), [frozen protocol](README.md) and [replayable clocks](../../coordination/WP-0086/summary.json). There are three separate groups of eight pairs. Each group compares C with a new execution of B. The group name gives C. A uses stock code, R reuses summaries, E uses ordered Entmax and B includes both.

## All 24 adjacent pairs

All seconds include the complete document through durable publication and synchronization. The percentage uses C as the denominator. The first arm in the order column ran first.

| C | Pair | Order | C seconds | B seconds | C−B seconds | Saving |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| A | 1 | AB | 346.477 | 310.110 | 36.367 | 10.50% |
| A | 2 | BA | 343.122 | 311.691 | 31.431 | 9.16% |
| A | 3 | BA | 338.440 | 313.182 | 25.258 | 7.46% |
| A | 4 | AB | 352.826 | 316.618 | 36.208 | 10.26% |
| A | 5 | AB | 336.799 | 311.026 | 25.773 | 7.65% |
| A | 6 | BA | 350.571 | 315.857 | 34.714 | 9.90% |
| A | 7 | BA | 354.765 | 314.376 | 40.389 | 11.38% |
| A | 8 | AB | 363.398 | 309.871 | 53.527 | 14.73% |
| R | 1 | RB | 311.287 | 305.824 | 5.464 | 1.76% |
| R | 2 | BR | 309.531 | 305.618 | 3.914 | 1.26% |
| R | 3 | BR | 300.824 | 303.385 | -2.562 | -0.85% |
| R | 4 | RB | 301.207 | 297.627 | 3.580 | 1.19% |
| R | 5 | RB | 301.806 | 298.682 | 3.125 | 1.04% |
| R | 6 | BR | 302.173 | 298.413 | 3.760 | 1.24% |
| R | 7 | BR | 302.091 | 299.939 | 2.151 | 0.71% |
| R | 8 | RB | 303.034 | 297.582 | 5.452 | 1.80% |
| E | 1 | EB | 322.228 | 300.574 | 21.654 | 6.72% |
| E | 2 | BE | 320.967 | 299.411 | 21.556 | 6.72% |
| E | 3 | BE | 321.170 | 298.138 | 23.032 | 7.17% |
| E | 4 | EB | 320.491 | 289.655 | 30.836 | 9.62% |
| E | 5 | EB | 309.576 | 285.716 | 23.861 | 7.71% |
| E | 6 | BE | 310.345 | 288.658 | 21.686 | 6.99% |
| E | 7 | BE | 309.876 | 288.618 | 21.258 | 6.86% |
| E | 8 | EB | 311.074 | 288.911 | 22.163 | 7.12% |

## Balanced timing test

Within each adjacent two-pair block let x be the saving with C first and y the saving with B first. Then q = (x+y)/2 and r = (x−y)/2. With m the median of the four q, V the median absolute deviation of q from m and O the median of |r|, require m > 2 max(V,O). All four q must be positive with at least seven strict wins and three in each order. Mirror for slowdown. Apply to each linked unit separately. All figures except counts are seconds. Rounded display values do not enter the decision.

| C | Unit | q1 | q2 | q3 | q4 | V | O | C first wins | B first wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Document | 33.899 | 30.733 | 30.244 | 46.958 | 1.828 | 4.973 | 4 | 4 |
| A | w01 | 1.687 | 0.857 | 1.305 | 1.558 | 0.191 | 0.288 | 4 | 4 |
| A | w02 | 16.241 | 10.477 | 12.756 | 25.939 | 2.882 | 2.884 | 4 | 4 |
| A | w16 | 1.601 | 0.969 | 1.134 | 2.558 | 0.316 | 0.486 | 4 | 4 |
| R | Document | 4.689 | 0.509 | 3.442 | 3.802 | 0.623 | 1.213 | 4 | 3 |
| R | w01 | 0.083 | 0.144 | 0.279 | 0.521 | 0.098 | 0.127 | 4 | 4 |
| R | w02 | 2.136 | -0.010 | 1.060 | 1.704 | 0.538 | 0.308 | 4 | 3 |
| R | w16 | 0.036 | -0.036 | 0.077 | 0.134 | 0.049 | 0.118 | 2 | 3 |
| E | Document | 21.605 | 26.934 | 22.774 | 21.711 | 0.584 | 0.770 | 4 | 4 |
| E | w01 | 0.971 | 1.103 | 1.141 | 0.917 | 0.085 | 0.072 | 4 | 4 |
| E | w02 | 10.274 | 12.112 | 11.517 | 10.205 | 0.656 | 0.766 | 4 | 4 |
| E | w16 | 1.004 | 1.135 | 0.646 | 0.903 | 0.116 | 0.080 | 4 | 4 |

## Aggregate time and cost per unit

Each total covers eight documents, 384 pages and 48,840 emitted IDs. Full elapsed time divided by emitted IDs includes work outside decode. Pooled saving divides the summed differences by the total comparator time.

| C | Total C s | Total B s | Saved s | Pooled | C s/page | B s/page | C ms/ID | B ms/ID |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 2786.398 | 2502.730 | 283.668 | 10.18% | 7.256 | 6.518 | 57.052 | 51.243 |
| R | 2431.954 | 2407.070 | 24.884 | 1.02% | 6.333 | 6.268 | 49.794 | 49.285 |
| E | 2525.728 | 2339.681 | 186.047 | 7.37% | 6.577 | 6.093 | 51.714 | 47.905 |

## Elapsed time by phase

Each row gives arithmetic means per document in seconds for that arm within its group. Sum the first-choice intervals from render start, decode from first choice to stop, window tails through synchronized publication, and the residual document work including joins and intervening checks. Together they account for every nanosecond in a document clock.

| C | Arm | Through first choices | Decode | Tails | Between calls and assembly | Whole |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | A | 10.177 | 336.036 | 0.597 | 1.490 | 348.300 |
| A | B | 9.985 | 301.262 | 0.399 | 1.195 | 312.841 |
| R | R | 9.807 | 292.527 | 0.327 | 1.334 | 303.994 |
| R | B | 9.814 | 289.329 | 0.363 | 1.378 | 300.884 |
| E | E | 9.773 | 304.047 | 0.360 | 1.536 | 315.716 |
| E | B | 9.735 | 280.839 | 0.379 | 1.506 | 292.460 |

Summed seconds saved across eight pairs in each group. A negative value adds to elapsed time.

| C | Through first choices | Decode | Tails | Between calls and assembly | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 1.533 | 278.192 | 1.583 | 2.360 | 283.668 |
| R | -0.052 | 25.579 | -0.292 | -0.351 | 24.884 |
| E | 0.300 | 185.665 | -0.159 | 0.241 | 186.047 |

Here are the median window measurements for the three enlarged windows, in milliseconds. Rendering and input construction are inside the first-choice interval. Each value uses its own eight observations. Reading the last column across groups cannot isolate a treatment.

| C | Arm | Window | Render | Build input | To first choice | Tail | Decode ms/ID |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | A | w01 | 284.003 | 310.332 | 840.828 | 15.187 | 53.903 |
| A | A | w02 | 375.849 | 311.637 | 932.254 | 109.827 | 54.309 |
| A | A | w16 | 282.351 | 308.739 | 838.634 | 15.238 | 54.409 |
| A | B | w01 | 280.373 | 306.603 | 828.822 | 14.965 | 49.293 |
| A | B | w02 | 369.365 | 308.925 | 919.838 | 104.687 | 49.438 |
| A | B | w16 | 286.092 | 312.992 | 845.478 | 15.227 | 49.077 |
| R | R | w01 | 275.609 | 303.216 | 822.467 | 14.556 | 48.178 |
| R | R | w02 | 364.367 | 304.985 | 908.501 | 103.078 | 47.531 |
| R | R | w16 | 274.975 | 302.849 | 821.135 | 14.613 | 47.537 |
| R | B | w01 | 276.262 | 304.634 | 824.007 | 14.703 | 47.040 |
| R | B | w02 | 363.676 | 303.667 | 911.983 | 104.690 | 47.064 |
| R | B | w16 | 276.304 | 303.331 | 817.469 | 14.256 | 47.429 |
| E | E | w01 | 272.741 | 303.996 | 818.308 | 14.177 | 50.077 |
| E | E | w02 | 359.064 | 302.156 | 899.564 | 102.011 | 49.861 |
| E | E | w16 | 273.444 | 302.433 | 819.221 | 13.939 | 49.723 |
| E | B | w01 | 274.548 | 304.980 | 816.009 | 14.264 | 45.713 |
| E | B | w02 | 357.836 | 303.172 | 902.306 | 101.689 | 45.702 |
| E | B | w16 | 269.949 | 302.232 | 815.352 | 14.549 | 45.754 |

## Checks and assembly outside the sixteen windows

As [the runtime review](../../agent-reports/eld-owner-probe/WP-0086/002_2026-12-24_review_eld-owner-probe.md) anticipated, scanning a growing evidence folder can add work as the run proceeds. Each value below is the document duration minus the sixteen window durations, in milliseconds. Each column is the pair number for that arm. This residual also includes other checks and final publication. The timestamps cannot separate these costs.

| C | Arm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | A | 1046.317 | 1077.346 | 1090.213 | 1833.347 | 1138.794 | 3287.596 | 1228.537 | 1218.455 |
| A | B | 1393.086 | 1073.179 | 1245.025 | 1138.395 | 1149.771 | 1167.226 | 1174.062 | 1219.389 |
| R | R | 1396.962 | 1274.150 | 1273.840 | 1294.599 | 1312.244 | 1350.986 | 1378.202 | 1390.034 |
| R | B | 1237.087 | 1414.981 | 1263.821 | 1503.974 | 1325.482 | 1340.712 | 1534.775 | 1401.467 |
| E | E | 1406.135 | 1447.929 | 1647.566 | 1471.117 | 1481.771 | 1520.042 | 1546.385 | 1770.328 |
| E | B | 1567.204 | 1442.612 | 1453.348 | 1473.946 | 1493.314 | 1506.139 | 1536.981 | 1576.452 |

The two halves use medians over four documents per arm. GPU values are maximum per-call PyTorch counters across the measured calls of that arm. Host RSS is the process high-water mark and can carry earlier work into later groups.

| C | Arm | First four s | Last four s | First four residual ms | Last four residual ms | Allocated MiB | Reserved MiB | Host MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | A | 344.799 | 352.668 | 1083.780 | 1223.496 | 6971.8 | 7134.0 | 7135.8 |
| A | B | 312.437 | 312.701 | 1191.710 | 1170.644 | 6971.8 | 7134.0 | 7135.8 |
| R | R | 305.369 | 302.132 | 1284.375 | 1364.594 | 6971.8 | 7134.0 | 7135.8 |
| R | B | 304.501 | 298.547 | 1339.401 | 1371.090 | 6971.8 | 7134.0 | 7135.8 |
| E | E | 321.069 | 310.110 | 1459.523 | 1533.213 | 6971.8 | 7134.0 | 7135.8 |
| E | B | 298.775 | 288.638 | 1463.647 | 1521.560 | 6971.8 | 7134.0 | 7135.8 |

## Length and cache behavior

Each positive count includes that page's marker. Cumulative counts give marker positions, starting with zero. The last forwarded position is 826+N for N emitted IDs. With a refresh at 827 and each subsequent multiple of 32, each cached layer records 1+floor((826+N)/32)−floor(827/32) builds. Per-layer hits equal N minus builds. Only R and B use this cache.

| Window | First page IDs | Second | Third | Last position | Builds per layer |
| --- | ---: | ---: | ---: | ---: | ---: |
| w01 | 84 | 85 | 84 | 1079 | 9 |
| w02 | 959 | 960 | 959 | 3704 | 91 |
| w03 | 70 | 70 | 69 | 1035 | 8 |
| w04 | 70 | 70 | 69 | 1035 | 8 |
| w05 | 70 | 71 | 69 | 1036 | 8 |
| w06 | 70 | 70 | 69 | 1035 | 8 |
| w07 | 70 | 70 | 69 | 1035 | 8 |
| w08 | 70 | 70 | 69 | 1035 | 8 |
| w09 | 70 | 71 | 69 | 1036 | 8 |
| w10 | 70 | 70 | 69 | 1035 | 8 |
| w11 | 70 | 70 | 69 | 1035 | 8 |
| w12 | 70 | 70 | 69 | 1035 | 8 |
| w13 | 70 | 71 | 70 | 1037 | 8 |
| w14 | 70 | 70 | 69 | 1035 | 8 |
| w15 | 70 | 70 | 69 | 1035 | 8 |
| w16 | 84 | 85 | 84 | 1079 | 9 |
