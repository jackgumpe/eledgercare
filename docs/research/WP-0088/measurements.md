# CPU placement and synchronization measurements

[Findings](findings.md) · [Protocol and tests](README.md) · [All records](evidence/) · [Retrospective reconstruction](../../coordination/WP-0088/supplement.json)

**Primary withheld.** The [original 24-upload test](../../coordination/WP-0088/primary-status.json) stopped. These tables use the [separate reconstruction](replay.md). No live result was replaced.

All times are milliseconds unless noted. Positive differences favor the candidate. Each of 32 pairs used the same request, with the two CPU masks shown in reference and candidate order. The physical order follows the slot numbers. U compares unrestricted repeats, P limits the candidate to one logical CPU, S replaces an SMT sibling pair with separate cores sharing L3, and T compares distinct cores within an L3 group to distinct cores across groups. The two shared-L3 rows use separate calls.

## Render to saved result

Identical-repeat floor 290.846 ms. Directional veto false. Each median is computed separately. AB puts the reference first. BA puts it second. The balanced estimate m is the median of four opposite-order block averages. The hurdle column is twice the larger of the block median absolute deviation and the median absolute order term.

| Pair | A | B | A−B | % | AB difference | BA difference | B wins | m | Hurdle | B result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 10,537.155 | 10,616.304 | -99.717 | -0.949 | -11.236 | -136.946 | 2 | -70.938 | 132.015 | unresolved |
| P | 10,588.894 | 10,546.524 | 7.009 | 0.065 | 59.650 | -134.616 | 4 | -123.805 | 502.263 | unresolved |
| S | 10,339.828 | 10,558.568 | 19.155 | 0.175 | -22.844 | 112.034 | 4 | 151.506 | 491.908 | unresolved |
| T | 10,489.126 | 10,485.890 | -3.310 | -0.036 | -3.310 | 6.985 | 4 | -10.225 | 333.864 | unresolved |

Spread includes all eight calls per arm. For the two-CPU masks only, the last columns show absolute differences between visits to each identical mask in the two halves, ordered by the first appearance of the mask.

| Pair and arm | Median | MAD | Min | Max | Same-mask differences | Median absolute gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| U All | 10,537.155 | 72.490 | 10,435.534 | 10,854.161 | – | – |
| U All repeat | 10,616.304 | 77.522 | 10,518.070 | 11,229.689 | – | – |
| P All | 10,588.894 | 51.634 | 10,436.304 | 10,658.354 | – | – |
| P CPU 1 | 10,546.524 | 109.270 | 10,415.350 | 11,193.566 | – | – |
| S Siblings | 10,339.828 | 258.354 | 10,063.572 | 11,604.618 | 579.369, 261.441, 167.139, 743.773 | 420.405 |
| S Same L3 | 10,558.568 | 80.566 | 10,187.370 | 10,765.705 | 42.246, 315.859, 11.339, 5.277 | 26.793 |
| T Same L3 | 10,489.126 | 89.923 | 10,179.297 | 10,688.233 | 21.501, 57.819, 135.086, 179.846 | 96.452 |
| T Across L3 | 10,485.890 | 33.224 | 10,359.241 | 10,764.804 | 114.113, 26.155, 249.349, 109.558 | 111.835 |

## First choice to stop

Identical-repeat floor 302.053 ms. Directional veto false. Each median is computed separately. AB puts the reference first. BA puts it second. The balanced estimate m is the median of four opposite-order block averages. The hurdle column is twice the larger of the block median absolute deviation and the median absolute order term.

| Pair | A | B | A−B | % | AB difference | BA difference | B wins | m | Hurdle | B result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 9,967.829 | 9,989.895 | -61.238 | -0.619 | -5.594 | -102.217 | 3 | -35.178 | 134.076 | unresolved |
| P | 10,020.869 | 9,974.467 | 11.648 | 0.115 | 57.749 | -120.347 | 4 | -123.863 | 488.878 | unresolved |
| S | 9,763.116 | 9,992.262 | 7.764 | 0.068 | -38.368 | 31.638 | 4 | 103.099 | 455.470 | unresolved |
| T | 9,920.216 | 9,917.631 | -13.785 | -0.144 | -13.785 | -2.019 | 4 | -11.570 | 335.482 | unresolved |

Spread includes all eight calls per arm. For the two-CPU masks only, the last columns show absolute differences between visits to each identical mask in the two halves, ordered by the first appearance of the mask.

| Pair and arm | Median | MAD | Min | Max | Same-mask differences | Median absolute gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| U All | 9,967.829 | 67.430 | 9,853.873 | 10,283.530 | – | – |
| U All repeat | 9,989.895 | 58.959 | 9,899.216 | 10,121.480 | – | – |
| P All | 10,020.869 | 50.323 | 9,873.865 | 10,088.362 | – | – |
| P CPU 1 | 9,974.467 | 97.499 | 9,856.283 | 10,627.974 | – | – |
| S Siblings | 9,763.116 | 254.484 | 9,488.924 | 11,027.414 | 565.220, 249.781, 157.956, 895.441 | 407.500 |
| S Same L3 | 9,992.262 | 79.729 | 9,619.455 | 10,195.745 | 54.576, 313.462, 12.607, 11.128 | 33.591 |
| T Same L3 | 9,920.216 | 84.179 | 9,617.743 | 10,123.919 | 22.006, 47.296, 157.445, 168.357 | 102.371 |
| T Across L3 | 9,917.631 | 31.427 | 9,797.744 | 10,191.095 | 111.298, 17.678, 246.044, 104.742 | 108.020 |

## Count reads and greedy selection together

Identical-repeat floor 8.576 ms. Directional veto false. Each median is computed separately. AB puts the reference first. BA puts it second. The balanced estimate m is the median of four opposite-order block averages. The hurdle column is twice the larger of the block median absolute deviation and the median absolute order term.

| Pair | A | B | A−B | % | AB difference | BA difference | B wins | m | Hurdle | B result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 101.495 | 102.906 | -1.914 | -1.897 | -0.986 | -1.914 | 3 | -0.432 | 6.401 | unresolved |
| P | 103.036 | 102.341 | 2.561 | 2.519 | 1.649 | 2.710 | 6 | 1.238 | 3.252 | unresolved |
| S | 96.577 | 102.367 | -1.437 | -1.569 | 0.562 | -2.373 | 4 | 0.342 | 9.496 | unresolved |
| T | 100.159 | 100.299 | -1.736 | -1.722 | -2.024 | 1.950 | 3 | -0.276 | 9.557 | unresolved |

Spread includes all eight calls per arm. For the two-CPU masks only, the last columns show absolute differences between visits to each identical mask in the two halves, ordered by the first appearance of the mask.

| Pair and arm | Median | MAD | Min | Max | Same-mask differences | Median absolute gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| U All | 101.495 | 2.851 | 98.064 | 107.895 | – | – |
| U All repeat | 102.906 | 0.916 | 99.628 | 106.949 | – | – |
| P All | 103.036 | 1.147 | 100.254 | 105.760 | – | – |
| P CPU 1 | 102.341 | 1.833 | 98.087 | 106.053 | – | – |
| S Siblings | 96.577 | 5.636 | 90.609 | 108.496 | 5.492, 4.341, 2.173, 1.883 | 3.257 |
| S Same L3 | 102.367 | 3.865 | 90.357 | 109.689 | 3.010, 12.774, 6.258, 0.193 | 4.634 |
| T Same L3 | 100.159 | 3.177 | 93.431 | 106.372 | 1.602, 0.037, 6.715, 6.083 | 3.843 |
| T Across L3 | 100.299 | 1.597 | 96.707 | 108.903 | 1.188, 3.194, 12.196, 3.361 | 3.277 |

## Scheduler observations

Counts cover the period between placement and restoration. The CPU is sampled at every choice including stop. CPU transitions count observed changes between successive samples within a call. The kernel can move the issuer and move it back between samples. These observations do not measure time spent on each CPU. Run queue, voluntary and involuntary switches and garbage collections use deltas of cumulative counters. GC counts cover the Python process. Queue delay can read zero when accounting is unavailable.


| Arm | Median ms/ID | Counts median | Greedy median | Moves | Zero-move calls | Observed changes | Queue total | Voluntary | Involuntary | GC | CPU × samples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U All | 47.466 | 74.102 | 27.300 | 416 | 0 | 110 | 69.246 | 40 | 1583 | 48 | 0×349 1×372 2×7 3×7 4×1 6×415 7×529 8×3 9×3 10×1 11×1 |
| U All repeat | 47.571 | 75.887 | 27.330 | 297 | 0 | 94 | 48.802 | 24 | 1295 | 48 | 0×255 1×317 2×8 3×8 6×612 7×485 8×2 10×1 |
| P All | 47.718 | 75.851 | 27.237 | 264 | 0 | 81 | 33.156 | 20 | 1159 | 48 | 0×256 1×275 2×26 3×5 6×823 7×298 8×5 |
| P CPU 1 | 47.497 | 74.187 | 27.680 | 0 | 8 | 0 | 218.923 | 22 | 6764 | 48 | 1×1688 |
| S Siblings | 46.491 | 69.388 | 27.582 | 33 | 1 | 29 | 35.466 | 32 | 1273 | 48 | 0×197 1×274 3×71 4×296 6×225 7×148 9×351 10×126 |
| S Same L3 | 47.582 | 75.202 | 27.602 | 55 | 4 | 27 | 21.668 | 16 | 977 | 48 | 0×308 1×114 3×344 4×78 6×211 7×211 9×422 |
| T Same L3 | 47.239 | 73.098 | 27.295 | 41 | 3 | 23 | 23.465 | 17 | 1037 | 48 | 0×237 1×185 3×248 4×174 6×413 7×9 9×422 |
| T Across L3 | 47.227 | 72.627 | 27.719 | 124 | 3 | 30 | 68.194 | 13 | 1593 | 48 | 0×385 1×397 3×37 4×25 6×422 7×324 10×98 |

## All adjacent comparisons

All means CPUs 0–11. The last two columns split total elapsed time around decode and include input preparation and result handling respectively. The middle columns give A−B changes in elapsed time, decode and host read spans. Each separate pair has 210 generated IDs per arm.

| Pair | A slot | B slot | A mask | B mask | A time | B time | Elapsed Δ | Decode Δ | Reads Δ | Before Δ | Tail Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U1 | 4 | 5 | All | All | 10,435.534 | 10,641.697 | -206.163 | -219.791 | -8.885 | 15.295 | -1.667 |
| U2 | 17 | 16 | All | All | 10,854.161 | 11,229.689 | -375.528 | 384.314 | 8.267 | 2.413 | -762.255 |
| U3 | 27 | 26 | All | All | 10,452.957 | 10,526.779 | -73.821 | -79.520 | -2.786 | 5.028 | 0.670 |
| U4 | 30 | 31 | All | All | 10,550.113 | 10,530.889 | 19.224 | 31.952 | 2.050 | -12.121 | -0.607 |
| U5 | 42 | 43 | All | All | 10,622.746 | 10,590.911 | 31.835 | 31.768 | 3.487 | -0.166 | 0.233 |
| U6 | 47 | 46 | All | All | 10,536.656 | 10,662.269 | -125.613 | -124.913 | -4.477 | -0.078 | -0.622 |
| U7 | 53 | 52 | All | All | 10,537.655 | 10,685.933 | -148.278 | -153.170 | -1.041 | 4.461 | 0.431 |
| U8 | 64 | 65 | All | All | 10,476.374 | 10,518.070 | -41.696 | -42.956 | -4.023 | 2.770 | -1.510 |
| P1 | 6 | 7 | All | 1 | 10,601.415 | 10,415.350 | 186.065 | 176.502 | 0.342 | 9.525 | 0.038 |
| P2 | 13 | 12 | All | 1 | 10,570.073 | 10,876.177 | -306.104 | -287.779 | 3.252 | -18.539 | 0.214 |
| P3 | 25 | 24 | All | 1 | 10,658.354 | 11,193.566 | -535.212 | -541.593 | -1.599 | 5.665 | 0.716 |
| P4 | 34 | 35 | All | 1 | 10,436.304 | 10,459.159 | -22.855 | -23.789 | 2.955 | 1.751 | -0.816 |
| P5 | 40 | 41 | All | 1 | 10,488.774 | 10,940.649 | -451.875 | -448.825 | -1.426 | -2.331 | -0.718 |
| P6 | 51 | 50 | All | 1 | 10,630.241 | 10,553.548 | 76.693 | 64.650 | 2.167 | 11.634 | 0.409 |
| P7 | 55 | 54 | All | 1 | 10,576.372 | 10,539.500 | 36.872 | 47.084 | 3.341 | -10.041 | -0.172 |
| P8 | 60 | 61 | All | 1 | 10,650.814 | 10,508.659 | 142.155 | 139.288 | 3.442 | 4.144 | -1.277 |
| S1 | 8 | 9 | 0,6 | 0,1 | 10,354.643 | 10,579.691 | -225.048 | -232.023 | -6.440 | 6.947 | 0.028 |
| S2 | 19 | 18 | 3,9 | 3,4 | 10,063.572 | 10,765.705 | -702.133 | -706.821 | -19.080 | 5.729 | -1.041 |
| S3 | 23 | 22 | 4,10 | 9,10 | 10,099.376 | 10,198.710 | -99.334 | -103.722 | -5.342 | 4.475 | -0.087 |
| S4 | 28 | 29 | 1,7 | 6,7 | 11,604.618 | 10,610.978 | 993.640 | 985.673 | 5.202 | 4.434 | 3.534 |
| S5 | 38 | 39 | 4,10 | 3,4 | 10,266.515 | 10,449.846 | -183.331 | -195.987 | -3.469 | 11.787 | 0.869 |
| S6 | 45 | 44 | 1,7 | 0,1 | 10,860.845 | 10,537.445 | 323.401 | 166.999 | 4.979 | -4.120 | 160.522 |
| S7 | 57 | 56 | 0,6 | 6,7 | 10,934.011 | 10,605.701 | 328.311 | 322.133 | 0.596 | 6.065 | 0.112 |
| S8 | 66 | 67 | 3,9 | 9,10 | 10,325.013 | 10,187.370 | 137.643 | 119.250 | 4.593 | 19.107 | -0.714 |
| T1 | 10 | 11 | 3,4 | 1,4 | 10,499.877 | 10,359.241 | 140.635 | 133.475 | 0.466 | 7.538 | -0.377 |
| T2 | 15 | 14 | 9,10 | 7,10 | 10,179.297 | 10,472.272 | -292.974 | -290.798 | -5.002 | -1.735 | -0.441 |
| T3 | 21 | 20 | 6,7 | 6,9 | 10,688.233 | 10,515.455 | 172.778 | 178.868 | 9.665 | -4.198 | -1.892 |
| T4 | 32 | 33 | 0,1 | 0,3 | 10,387.666 | 10,449.006 | -61.340 | -67.824 | -2.078 | 7.312 | -0.828 |
| T5 | 36 | 37 | 9,10 | 6,9 | 10,237.116 | 10,764.804 | -527.688 | -526.056 | -15.435 | -1.390 | -0.243 |
| T6 | 49 | 48 | 3,4 | 0,3 | 10,478.376 | 10,558.564 | -80.189 | -77.725 | -1.501 | -2.690 | 0.226 |
| T7 | 59 | 58 | 0,1 | 1,4 | 10,567.512 | 10,473.354 | 94.158 | 73.687 | 5.402 | 20.687 | -0.216 |
| T8 | 62 | 63 | 6,7 | 7,10 | 10,553.147 | 10,498.426 | 54.721 | 40.255 | -1.970 | 15.109 | -0.644 |

## Scheduling counters by individual slot

| Slot | Mask | Moves | Changes | Voluntary | Involuntary | Queue | Thread CPU | Decode | GC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | All | 77 | 20 | 27 | 246 | 7.142 | 9,843.409 | 9,853.873 | 6 |
| 5 | All | 33 | 6 | 15 | 96 | 5.045 | 10,066.247 | 10,073.664 | 6 |
| 6 | All | 22 | 7 | 11 | 83 | 3.073 | 10,028.013 | 10,032.785 | 6 |
| 7 | 1 | 0 | 0 | 8 | 506 | 17.217 | 9,837.289 | 9,856.283 | 6 |
| 8 | 0,6 | 7 | 7 | 8 | 55 | 0.743 | 9,784.675 | 9,787.527 | 6 |
| 9 | 0,1 | 3 | 3 | 6 | 202 | 6.842 | 10,011.551 | 10,019.550 | 6 |
| 10 | 3,4 | 19 | 7 | 10 | 99 | 1.438 | 9,928.269 | 9,931.219 | 6 |
| 11 | 1,4 | 4 | 2 | 2 | 650 | 26.190 | 9,770.668 | 9,797.744 | 6 |
| 12 | 1 | 0 | 0 | 2 | 487 | 16.857 | 10,278.961 | 10,296.731 | 6 |
| 13 | All | 19 | 7 | 2 | 84 | 1.500 | 10,006.623 | 10,008.953 | 6 |
| 14 | 7,10 | 1 | 1 | 1 | 52 | 0.629 | 9,907.084 | 9,908.541 | 6 |
| 15 | 9,10 | 0 | 0 | 1 | 60 | 0.706 | 9,616.279 | 9,617.743 | 6 |
| 16 | All | 17 | 8 | 2 | 88 | 1.208 | 9,897.139 | 9,899.216 | 6 |
| 17 | All | 12 | 8 | 4 | 83 | 2.261 | 10,280.268 | 10,283.530 | 6 |
| 18 | 3,4 | 28 | 6 | 2 | 124 | 1.811 | 10,192.985 | 10,195.745 | 6 |
| 19 | 3,9 | 5 | 5 | 3 | 49 | 0.504 | 9,487.564 | 9,488.924 | 6 |
| 20 | 6,9 | 0 | 0 | 2 | 69 | 0.910 | 9,943.480 | 9,945.051 | 6 |
| 21 | 6,7 | 0 | 0 | 1 | 93 | 1.548 | 10,121.728 | 10,123.919 | 6 |
| 22 | 9,10 | 0 | 0 | 2 | 57 | 0.699 | 9,630.662 | 9,632.062 | 6 |
| 23 | 4,10 | 2 | 2 | 1 | 77 | 0.971 | 9,526.658 | 9,528.341 | 6 |
| 24 | 1 | 0 | 0 | 3 | 2892 | 89.710 | 10,537.502 | 10,627.974 | 6 |
| 25 | All | 17 | 7 | 1 | 48 | 0.556 | 10,085.147 | 10,086.381 | 6 |
| 26 | All | 65 | 15 | 2 | 337 | 20.259 | 9,942.843 | 9,963.908 | 6 |
| 27 | All | 119 | 24 | 2 | 386 | 18.998 | 9,864.426 | 9,884.388 | 6 |
| 28 | 1,7 | 0 | 0 | 1 | 725 | 25.519 | 11,001.320 | 11,027.414 | 6 |
| 29 | 6,7 | 0 | 0 | 1 | 57 | 1.278 | 10,039.906 | 10,041.741 | 6 |
| 30 | All | 25 | 5 | 2 | 101 | 4.506 | 9,987.002 | 9,992.164 | 6 |
| 31 | All | 61 | 20 | 1 | 245 | 6.309 | 9,953.164 | 9,960.212 | 6 |
| 32 | 0,1 | 8 | 6 | 1 | 380 | 11.410 | 9,802.441 | 9,814.372 | 6 |
| 33 | 0,3 | 46 | 16 | 1 | 136 | 10.735 | 9,870.775 | 9,882.196 | 6 |
| 34 | All | 58 | 12 | 1 | 295 | 9.082 | 9,864.033 | 9,873.865 | 6 |
| 35 | 1 | 0 | 0 | 1 | 562 | 20.822 | 9,875.528 | 9,897.654 | 6 |
| 36 | 9,10 | 0 | 0 | 1 | 44 | 0.526 | 9,663.926 | 9,665.039 | 6 |
| 37 | 6,9 | 0 | 0 | 2 | 84 | 3.252 | 10,186.895 | 10,191.095 | 6 |
| 38 | 4,10 | 6 | 4 | 2 | 81 | 1.161 | 9,684.432 | 9,686.297 | 6 |
| 39 | 3,4 | 16 | 12 | 1 | 87 | 1.024 | 9,880.689 | 9,882.283 | 6 |
| 40 | All | 21 | 10 | 1 | 190 | 4.725 | 9,914.066 | 9,919.330 | 6 |
| 41 | 1 | 0 | 0 | 1 | 660 | 22.145 | 10,345.445 | 10,368.156 | 6 |
| 42 | All | 36 | 12 | 1 | 223 | 13.031 | 10,034.004 | 10,047.651 | 6 |
| 43 | All | 14 | 6 | 1 | 87 | 4.599 | 10,010.787 | 10,015.883 | 6 |
| 44 | 0,1 | 8 | 6 | 1 | 297 | 7.901 | 9,956.606 | 9,964.974 | 6 |
| 45 | 1,7 | 4 | 4 | 1 | 140 | 4.160 | 10,127.250 | 10,131.973 | 6 |
| 46 | All | 39 | 14 | 1 | 166 | 4.603 | 10,087.100 | 10,092.262 | 6 |
| 47 | All | 59 | 6 | 1 | 152 | 10.343 | 9,956.364 | 9,967.349 | 6 |
| 48 | 0,3 | 71 | 9 | 1 | 154 | 10.253 | 9,975.912 | 9,986.939 | 6 |
| 49 | 3,4 | 4 | 2 | 1 | 61 | 0.812 | 9,907.840 | 9,909.214 | 6 |
| 50 | 1 | 0 | 0 | 4 | 750 | 22.412 | 9,968.486 | 9,991.352 | 6 |
| 51 | All | 12 | 4 | 1 | 72 | 0.847 | 10,054.674 | 10,056.002 | 6 |
| 52 | All | 36 | 15 | 1 | 137 | 2.797 | 10,118.148 | 10,121.480 | 6 |
| 53 | All | 30 | 16 | 2 | 174 | 3.939 | 9,963.827 | 9,968.309 | 6 |
| 54 | 1 | 0 | 0 | 1 | 503 | 16.452 | 9,942.279 | 9,957.582 | 6 |
| 55 | All | 48 | 14 | 2 | 159 | 3.270 | 10,003.831 | 10,004.666 | 6 |
| 56 | 6,7 | 0 | 0 | 2 | 81 | 1.269 | 10,031.818 | 10,030.613 | 6 |
| 57 | 0,6 | 5 | 5 | 15 | 78 | 1.568 | 10,350.574 | 10,352.746 | 6 |
| 58 | 1,4 | 2 | 2 | 1 | 385 | 12.323 | 9,898.954 | 9,909.042 | 6 |
| 59 | 0,1 | 9 | 7 | 1 | 205 | 5.618 | 9,979.283 | 9,982.729 | 6 |
| 60 | All | 67 | 20 | 1 | 228 | 10.104 | 10,080.198 | 10,088.362 | 6 |
| 61 | 1 | 0 | 0 | 2 | 404 | 13.307 | 9,937.794 | 9,949.074 | 6 |
| 62 | 6,7 | 1 | 1 | 1 | 95 | 1.408 | 9,967.011 | 9,966.474 | 6 |
| 63 | 7,10 | 0 | 0 | 3 | 63 | 3.900 | 9,923.748 | 9,926.219 | 6 |
| 64 | All | 58 | 19 | 1 | 218 | 9.027 | 9,905.369 | 9,912.791 | 6 |
| 65 | All | 32 | 10 | 1 | 139 | 3.982 | 9,953.423 | 9,955.746 | 6 |
| 66 | 3,9 | 4 | 2 | 1 | 68 | 0.838 | 9,739.329 | 9,738.705 | 6 |
| 67 | 9,10 | 0 | 0 | 1 | 72 | 0.844 | 9,619.996 | 9,619.455 | 6 |

## Query controls

A query checks the current stream without blocking. It runs just before the count read or just before launching argmax. Query time includes callback work through the recorded response. Positive Q−H means the extra probes slowed the call. Counts of readiness use 2,310 count and 210 greedy sites per call.

| H slot | Q slot | Count ready | Before argmax ready | Query span | Q−H decode | Q−H elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 70 | 71 | 2296 | 141 | 13.318 | -18.169 | -28.491 |
| 73 | 72 | 2294 | 141 | 14.243 | -87.841 | 89.490 |
| 75 | 74 | 2291 | 141 | 13.106 | -7.021 | 9.420 |
| 76 | 77 | 2299 | 141 | 13.229 | 35.955 | 30.506 |

H−F decode shifts in the two clock controls (slots 3−2 and 68−69) were 1,604.004 and 13.882 ms. Slots 78 and 79 measured the same eight-step window in 369.555 and 553.591 ms respectively. The recorded interval was longer by 184.036 ms.

## Process-local stream comparison

Columns use the old inspection and new delivery window at corresponding positions. Kernel and copy time, three gap categories and both edge margins together exhaust each eight-step window. Counts use independent units. Host read spans overlap activity and must be reported separately.

| Quantity | WP-0083 | WP-0088 |
| --- | ---: | ---: |
| Elapsed | 556.637 | 553.591 |
| Kernel launches | 24548 | 24548 |
| Kernel time | 49.013 | 45.539 |
| All copies | 0.629 | 0.579 |
| Gap before runtime entry | 329.130 | 326.173 |
| Gap within runtime call | 127.482 | 126.835 |
| Gap after return | 50.244 | 54.323 |
| Margins | 0.139 | 0.141 |
| Early kernel calls | 200 | 298 |
| Share of eligible calls | 0.81% | 1.21% |
| 88 host count reads | 3.527 | 3.412 |
| Reads with unfinished kernel | 1 | 0 |
| Through kernel end | 0.046 | 0.000 |
| Then to copy | 1.904 | 1.864 |
| Count transfer | 0.028 | 0.028 |
| Then to host return | 1.548 | 1.520 |
| Host transfer API calls | 1.456 | 1.414 |
| Stream synchronizations | 2.165 | 2.026 |

The 88 count reads per window transfer 512 bytes each. There are also eight choice returns in each window and 24 uploads in WP-0083 versus 16 here. The stream synchronization counts are 120 and 112. No global GPU utilization or transferable saving follows from a gap in this process's stream.
