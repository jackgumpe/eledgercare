# Linux observer timing appendix

[Findings](findings.md) · [Protocol and decision rules](README.md) · [Complete clocks and comparisons](../../coordination/WP-0087/summary.json) · [Raw evidence](evidence/)

Times in milliseconds unless marked. Data use all eight measured pairs per contrast. Slots 0–4 are excluded warm-ups. Each cell in a contrast table refers to its own adjacent F control. Positive differences favor X. The two members of F/F are physically identical modes assigned virtual roles. In AB the reference F goes first. In BA it goes second. A directional F/F decision would veto attribution on its endpoint. A dash marks an unavailable clock.

## Render through synchronized publication

Median absolute F/F difference 149.574 ms. Largest two-round mean absolute F/F difference U 347.530 ms. The identical control showed no consistent direction.

| X | F | X time | F−X | % | AB difference | BA difference | Median q | 2 max(V,O) | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 11,025.011 | 11,043.925 | -56.509 | -0.519 | -66.122 | -12.698 | -39.410 | 220.328 | unresolved |
| N | 11,004.836 | 10,953.200 | 11.831 | 0.108 | 46.604 | -0.974 | 28.093 | 224.336 | unresolved |
| L | 10,956.718 | 10,750.548 | 215.121 | 1.977 | 180.083 | 241.295 | 212.023 | 187.273 | unresolved |
| D | 11,010.691 | 11,349.583 | -315.715 | -2.857 | -327.774 | -315.715 | -317.954 | 152.878 | unresolved |

F and X are median times. The next four columns give medians of paired differences, paired percentages and differences with F first and second. The block median and hurdle use paired two-round means. V is the median absolute deviation of these means and O is the median absolute order term.

| X | Round | Order | F slot | X slot | F | X time | F−X | % | Block q | Order r |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 1 | AB | 5 | 6 | 10,839.798 | 11,018.265 | -178.467 | -1.646 |  |  |
| F | 2 | BA | 18 | 17 | 10,953.493 | 11,140.233 | -186.740 | -1.705 | -182.603 | 4.136 |
| F | 3 | BA | 28 | 27 | 11,111.258 | 10,996.694 | 114.564 | 1.031 |  |  |
| F | 4 | AB | 31 | 32 | 10,833.311 | 10,992.498 | -159.187 | -1.469 | -22.312 | -136.876 |
| F | 5 | AB | 43 | 44 | 11,096.528 | 11,069.584 | 26.943 | 0.243 |  |  |
| F | 6 | BA | 48 | 47 | 10,931.741 | 11,071.701 | -139.961 | -1.280 | -56.509 | 83.452 |
| F | 7 | BA | 54 | 53 | 11,556.963 | 10,990.552 | 566.412 | 4.901 |  |  |
| F | 8 | AB | 65 | 66 | 11,618.075 | 11,489.427 | 128.648 | 1.107 | 347.530 | -218.882 |
| N | 1 | AB | 7 | 8 | 10,911.885 | 10,896.054 | 15.831 | 0.145 |  |  |
| N | 2 | BA | 14 | 13 | 11,063.939 | 10,668.981 | 394.958 | 3.570 | 205.395 | -189.564 |
| N | 3 | BA | 26 | 25 | 10,964.920 | 10,974.699 | -9.780 | -0.089 |  |  |
| N | 4 | AB | 35 | 36 | 10,921.542 | 10,927.049 | -5.507 | -0.050 | -7.643 | 2.136 |
| N | 5 | AB | 41 | 42 | 11,119.492 | 11,042.114 | 77.377 | 0.696 |  |  |
| N | 6 | BA | 52 | 51 | 10,939.533 | 10,931.701 | 7.832 | 0.072 | 42.605 | 34.773 |
| N | 7 | BA | 56 | 55 | 11,044.753 | 11,309.351 | -264.598 | -2.396 |  |  |
| N | 8 | AB | 61 | 62 | 11,289.260 | 10,997.499 | 291.760 | 2.584 | 13.581 | 278.179 |
| L | 1 | AB | 11 | 12 | 10,838.723 | 10,522.189 | 316.534 | 2.920 |  |  |
| L | 2 | BA | 16 | 15 | 10,943.466 | 10,931.402 | 12.064 | 0.110 | 164.299 | 152.235 |
| L | 3 | BA | 22 | 21 | 10,865.804 | 10,669.137 | 196.668 | 1.810 |  |  |
| L | 4 | AB | 33 | 34 | 10,969.971 | 10,843.380 | 126.591 | 1.154 | 161.630 | -35.038 |
| L | 5 | AB | 37 | 38 | 10,890.043 | 10,656.469 | 233.574 | 2.145 |  |  |
| L | 6 | BA | 50 | 49 | 10,981.732 | 10,695.809 | 285.922 | 2.604 | 259.748 | -26.174 |
| L | 7 | BA | 60 | 59 | 11,336.888 | 10,805.287 | 531.601 | 4.689 |  |  |
| L | 8 | AB | 63 | 64 | 11,001.123 | 10,964.797 | 36.326 | 0.330 | 283.964 | -247.638 |
| D | 1 | AB | 9 | 10 | 10,962.177 | 11,067.656 | -105.478 | -0.962 |  |  |
| D | 2 | BA | 20 | 19 | 11,000.175 | 11,293.304 | -293.129 | -2.665 | -199.304 | 93.825 |
| D | 3 | BA | 24 | 23 | 10,837.881 | 11,115.849 | -277.967 | -2.565 |  |  |
| D | 4 | AB | 29 | 30 | 11,021.206 | 11,310.693 | -289.487 | -2.627 | -283.727 | -5.760 |
| D | 5 | AB | 39 | 40 | 11,040.261 | 11,406.322 | -366.061 | -3.316 |  |  |
| D | 6 | BA | 46 | 45 | 11,091.861 | 11,430.163 | -338.302 | -3.050 | -352.181 | -13.879 |
| D | 7 | BA | 58 | 57 | 10,904.039 | 11,388.473 | -484.434 | -4.443 |  |  |
| D | 8 | AB | 67 | 68 | 11,118.324 | 11,831.142 | -712.818 | -6.411 | -598.626 | -114.192 |

## First choice through stop

Median absolute F/F difference 152.926 ms. Largest two-round mean absolute F/F difference U 358.847 ms. The identical control showed no consistent direction.

| X | F | X time | F−X | % | AB difference | BA difference | Median q | 2 max(V,O) | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 10,450.144 | 10,461.600 | -52.552 | -0.509 | -67.406 | -16.051 | -41.728 | 203.774 | unresolved |
| L | 10,383.047 | 10,181.824 | 210.040 | 2.038 | 176.172 | 234.885 | 207.191 | 173.554 | unresolved |
| D | 10,432.822 | 10,765.842 | -307.738 | -2.937 | -327.388 | -304.924 | -312.749 | 152.367 | unresolved |

F and X are median times. The next four columns give medians of paired differences, paired percentages and differences with F first and second. The block median and hurdle use paired two-round means. V is the median absolute deviation of these means and O is the median absolute order term.

| X | Round | Order | F slot | X slot | F | X time | F−X | % | Block q | Order r |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 1 | AB | 5 | 6 | 10,272.843 | 10,440.847 | -168.004 | -1.635 |  |  |
| F | 2 | BA | 18 | 17 | 10,383.457 | 10,556.586 | -173.130 | -1.667 | -170.567 | 2.563 |
| F | 3 | BA | 28 | 27 | 10,517.984 | 10,421.324 | 96.660 | 0.919 |  |  |
| F | 4 | AB | 31 | 32 | 10,255.966 | 10,414.436 | -158.470 | -1.545 | -30.905 | -127.565 |
| F | 5 | AB | 43 | 44 | 10,516.831 | 10,493.173 | 23.658 | 0.225 |  |  |
| F | 6 | BA | 48 | 47 | 10,353.592 | 10,482.353 | -128.761 | -1.244 | -52.552 | 76.210 |
| F | 7 | BA | 54 | 53 | 10,983.218 | 10,412.907 | 570.311 | 5.193 |  |  |
| F | 8 | AB | 65 | 66 | 11,039.057 | 10,891.675 | 147.382 | 1.335 | 358.847 | -211.465 |
| L | 1 | AB | 11 | 12 | 10,261.974 | 9,957.161 | 304.814 | 2.970 |  |  |
| L | 2 | BA | 16 | 15 | 10,367.022 | 10,341.579 | 25.442 | 0.245 | 165.128 | 139.686 |
| L | 3 | BA | 22 | 21 | 10,293.715 | 10,098.044 | 195.672 | 1.901 |  |  |
| L | 4 | AB | 33 | 34 | 10,403.514 | 10,275.578 | 127.936 | 1.230 | 161.804 | -33.868 |
| L | 5 | AB | 37 | 38 | 10,316.542 | 10,092.134 | 224.408 | 2.175 |  |  |
| L | 6 | BA | 50 | 49 | 10,399.072 | 10,124.975 | 274.098 | 2.636 | 249.253 | -24.845 |
| L | 7 | BA | 60 | 59 | 10,740.943 | 10,238.672 | 502.271 | 4.676 |  |  |
| L | 8 | AB | 63 | 64 | 10,408.652 | 10,390.579 | 18.073 | 0.174 | 260.172 | -242.099 |
| D | 1 | AB | 9 | 10 | 10,384.536 | 10,490.957 | -106.421 | -1.025 |  |  |
| D | 2 | BA | 20 | 19 | 10,431.284 | 10,713.897 | -282.613 | -2.709 | -194.517 | 88.096 |
| D | 3 | BA | 24 | 23 | 10,272.124 | 10,541.110 | -268.985 | -2.619 |  |  |
| D | 4 | AB | 29 | 30 | 10,434.359 | 10,722.601 | -288.242 | -2.762 | -278.614 | -9.628 |
| D | 5 | AB | 39 | 40 | 10,455.457 | 10,821.991 | -366.533 | -3.506 |  |  |
| D | 6 | BA | 46 | 45 | 10,517.729 | 10,844.964 | -327.235 | -3.111 | -346.884 | -19.649 |
| D | 7 | BA | 58 | 57 | 10,334.638 | 10,809.083 | -474.444 | -4.591 |  |  |
| D | 8 | AB | 67 | 68 | 10,538.004 | 11,257.771 | -719.767 | -6.830 | -597.106 | -122.661 |

## Where the elapsed differences occurred

Each entry is the median of the eight paired differences on the indicated portion. Render, inference including teardown, raw write through witness completion, and synchronized output write partition the endpoint. Start to first choice, decode and tail form a second partition. They sum per pair. Their medians need not sum. The completion column includes parsing and raw output durability, so it cannot isolate the cost of checking positions.

| X | Render | Inference | Completion | Write | Through first | Decode | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F | -3.299 | -52.562 | 0.035 | 0.108 | -6.561 | -52.552 | 0.630 |
| N | 0.337 | 11.305 | 0.182 | 0.025 | – | – | – |
| L | 1.040 | 209.069 | 6.835 | 0.112 | 3.351 | 210.040 | 6.890 |
| D | 0.213 | -314.773 | -0.195 | 0.027 | -5.376 | -307.738 | -0.227 |

## Detailed host intervals

Each D call has 210 measured intervals. Sum across eight D calls for shares and means. The residual includes the interval before each first attention mark plus unclassified transitions. It is excluded from the leader test. The list is ordered by median named total per call. An interval includes all work until the next mark, including any waits and instrumentation effects.

| Start label | Spans per ID | Median per call | Mean per ID | Mean µs per span | % of decode |
| --- | ---: | ---: | ---: | ---: | ---: |
| attention_input | 12 | 1,379.286 | 6.564 | 546.99 | 12.79 |
| expert | 66 | 1,226.763 | 5.832 | 88.37 | 11.37 |
| index_projection | 12 | 960.716 | 4.569 | 380.71 | 8.90 |
| entmax | 12 | 893.658 | 4.246 | 353.84 | 8.28 |
| score | 12 | 701.300 | 3.341 | 278.44 | 6.51 |
| mask | 12 | 631.570 | 3.002 | 250.14 | 5.85 |
| bias | 12 | 473.979 | 2.253 | 187.77 | 4.39 |
| rotate_clean | 12 | 450.969 | 2.145 | 178.76 | 4.18 |
| index_rotary | 12 | 449.079 | 2.137 | 178.08 | 4.16 |
| attention_math | 12 | 434.972 | 2.157 | 179.78 | 4.20 |
| eligibility | 12 | 325.024 | 1.549 | 129.12 | 3.02 |
| pack | 11 | 319.578 | 1.518 | 137.98 | 2.96 |
| shared | 11 | 278.943 | 1.327 | 120.60 | 2.59 |
| combine | 11 | 268.040 | 1.273 | 115.76 | 2.48 |
| gate | 11 | 253.129 | 1.202 | 109.30 | 2.34 |
| dispatch | 77 | 189.578 | 0.900 | 11.69 | 1.75 |
| main_append | 12 | 84.881 | 0.405 | 33.74 | 0.79 |
| read_counts | 11 | 83.224 | 0.400 | 36.36 | 0.78 |
| head_and_guards | 1 | 76.161 | 0.363 | 362.82 | 0.71 |
| output | 12 | 73.354 | 0.349 | 29.05 | 0.68 |
| topk | 12 | 70.646 | 0.336 | 27.97 | 0.65 |
| convert | 12 | 55.423 | 0.264 | 22.00 | 0.51 |
| index_append | 12 | 46.822 | 0.222 | 18.54 | 0.43 |
| argmax | 1 | 28.864 | 0.137 | 137.32 | 0.27 |
| other | 24 | 1,012.496 | 4.819 | 200.80 | 9.39 |


| D slot | Largest | Time | Second | Time | Selected lead | D−F decode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | attention_input | 1,343.058 | expert | 1,195.139 | 147.919 | 106.421 |
| 19 | attention_input | 1,373.973 | expert | 1,222.663 | 151.310 | 282.613 |
| 23 | attention_input | 1,330.109 | expert | 1,203.160 | 126.949 | 268.985 |
| 30 | attention_input | 1,372.136 | expert | 1,223.179 | 148.958 | 288.242 |
| 40 | attention_input | 1,384.598 | expert | 1,233.629 | 150.969 | 366.533 |
| 45 | attention_input | 1,391.273 | expert | 1,235.681 | 155.591 | 327.235 |
| 57 | attention_input | 1,387.173 | expert | 1,230.347 | 156.826 | 474.444 |
| 68 | attention_input | 1,445.082 | expert | 1,254.761 | 190.321 | 719.767 |

Smallest signed gap for attention_input against its closest named rival per call was 126.949 ms. The required margin was 719.767 ms. Individual lead test unresolved.

## Chronology of the repeated control

Five F calls per round include the two F/F members. Thread CPU is user plus system on the issuer over a slightly wider interval. Samples of the last CPU used by the worker's main thread, frequency, SM clock and temperature are taken only within call boundaries. Frequency samples are instantaneous readings and do not measure effective CPU throughput. Environmental quantities pool available F samples in the round. No sample is taken as proof of an entire call's placement.

| Round | Elapsed | Decode per ID | Thread CPU | Samples | CPUs seen | CPU MHz | SM MHz | °C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 10,911.885 | 49.239 | 10,886.276 | 25 | 5 | 4096.8 | 2947.0 | 54.0 |
| 2 | 11,000.175 | 49.673 | 10,981.018 | 27 | 6 | 4084.2 | 2947.0 | 59.0 |
| 3 | 10,964.920 | 49.465 | 10,942.139 | 26 | 5 | 4072.0 | 2947.0 | 56.0 |
| 4 | 10,969.971 | 49.541 | 10,951.246 | 26 | 6 | 4071.9 | 2947.0 | 52.5 |
| 5 | 11,069.584 | 49.967 | 11,042.081 | 26 | 6 | 4072.0 | 2962.0 | 50.0 |
| 6 | 10,981.732 | 49.519 | 10,953.917 | 26 | 6 | 4071.9 | 2962.0 | 48.0 |
| 7 | 11,044.753 | 49.834 | 11,019.067 | 27 | 7 | 4071.9 | 2962.0 | 48.0 |
| 8 | 11,289.260 | 51.005 | 11,268.020 | 27 | 5 | 4070.6 | 2962.0 | 48.0 |

## Earlier 48-page register

Combined B runs in chronological order grouped by the comparator of their own pair. Each document contains 6,105 IDs. The w09 columns use 210 IDs. Thread CPU is for w09 only. See the [earlier evidence](../WP-0086/evidence/) for all 16 calls per document.

| Doc index | Group | Seconds | Decode per ID | w09 elapsed | w09 decode per ID | w09 thread CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | A | 310.110 | 48.866 | 10,961.800 | 49.394 | 10,925.790 |
| 2 | A | 311.691 | 49.197 | 10,802.107 | 48.675 | 10,779.791 |
| 4 | A | 313.182 | 49.425 | 10,734.527 | 48.425 | 10,716.942 |
| 7 | A | 316.618 | 49.937 | 11,348.921 | 51.314 | 11,313.037 |
| 9 | A | 311.026 | 49.058 | 11,280.745 | 50.975 | 11,242.989 |
| 10 | A | 315.857 | 49.841 | 10,721.966 | 48.339 | 10,689.378 |
| 12 | A | 314.376 | 49.602 | 10,930.420 | 49.293 | 10,913.100 |
| 15 | A | 309.871 | 48.849 | 11,741.770 | 53.095 | 11,717.753 |
| 17 | R | 305.824 | 48.201 | 10,751.132 | 48.437 | 10,732.321 |
| 18 | R | 305.618 | 48.153 | 10,520.421 | 47.327 | 10,505.284 |
| 20 | R | 303.385 | 47.810 | 10,490.926 | 47.277 | 10,477.744 |
| 23 | R | 297.627 | 46.803 | 10,513.180 | 47.245 | 10,498.698 |
| 25 | R | 298.682 | 47.042 | 10,392.114 | 46.689 | 10,386.771 |
| 26 | R | 298.413 | 47.014 | 10,446.626 | 47.064 | 10,438.822 |
| 28 | R | 299.939 | 47.237 | 10,815.579 | 48.796 | 10,785.411 |
| 31 | R | 297.582 | 46.876 | 10,351.063 | 46.635 | 10,339.684 |
| 33 | E | 300.574 | 47.316 | 10,533.370 | 47.477 | 10,527.537 |
| 34 | E | 299.411 | 47.145 | 10,458.473 | 47.127 | 10,451.499 |
| 36 | E | 298.138 | 46.912 | 10,338.476 | 46.494 | 10,332.318 |
| 39 | E | 289.655 | 45.564 | 9,969.079 | 44.805 | 9,956.069 |
| 41 | E | 285.716 | 44.897 | 10,012.915 | 45.026 | 9,990.617 |
| 42 | E | 288.658 | 45.399 | 10,039.850 | 45.112 | 10,026.835 |
| 44 | E | 288.618 | 45.357 | 10,141.998 | 45.618 | 10,136.337 |
| 47 | E | 288.911 | 45.422 | 10,064.351 | 45.210 | 10,052.024 |
