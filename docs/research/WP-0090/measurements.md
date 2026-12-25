# First-use timings for the dense register

[Design](README.md) · [Release order](../../coordination/WP-0090/release.json) · [All clocks and decisions](../../coordination/WP-0090/summary.json)

A always executes eagerly. In the graph comparison B captures and replays from its own live inputs. In the repeat comparison B executes eagerly too. AB means A ran first. Positive differences favor B. Each percentage uses its own A time. Graph costs are already included in elapsed time.

## Complete request and decode

The two halves of each row cover the same paired requests. Units are seconds.

### Fresh graph comparison

| Pair | Order | Elapsed A | Elapsed B | Saved | Saved % | Decode A | Decode B | Saved | Saved % |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 142.656 | 126.386 | 16.270 | +11.41% | 141.458 | 125.360 | 16.098 | +11.38% |
| 2 | BA | 142.212 | 125.005 | 17.207 | +12.10% | 141.190 | 123.997 | 17.193 | +12.18% |
| 3 | BA | 141.422 | 124.797 | 16.625 | +11.76% | 140.238 | 123.788 | 16.449 | +11.73% |
| 4 | AB | 144.975 | 125.329 | 19.646 | +13.55% | 143.947 | 124.276 | 19.670 | +13.66% |
| 5 | AB | 144.762 | 126.412 | 18.350 | +12.68% | 143.709 | 125.201 | 18.508 | +12.88% |
| 6 | BA | 141.678 | 125.871 | 15.807 | +11.16% | 140.621 | 124.824 | 15.797 | +11.23% |
| 7 | BA | 135.169 | 123.588 | 11.581 | +8.57% | 134.160 | 122.568 | 11.591 | +8.64% |
| 8 | AB | 135.527 | 120.594 | 14.933 | +11.02% | 134.526 | 119.577 | 14.950 | +11.11% |

### Fresh graph comparison by position

Each saving is the paired difference in milliseconds per step over the same 512 positions. The final column subtracts late saving from early saving. Positive values indicate less saving late in that pair.

| Pair | Order | Early | Middle | Late | Early − late |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | +6.142 | +5.561 | +6.876 | -0.734 |
| 2 | BA | +6.285 | +6.934 | +5.736 | +0.549 |
| 3 | BA | +4.182 | +6.459 | +4.895 | -0.713 |
| 4 | AB | +5.276 | +7.888 | +9.146 | -3.870 |
| 5 | AB | +5.998 | +5.829 | +7.100 | -1.102 |
| 6 | BA | +5.523 | +5.203 | +5.333 | +0.190 |
| 7 | BA | +3.606 | +3.558 | +5.483 | -1.877 |
| 8 | AB | +4.882 | +4.714 | +5.703 | -0.821 |

### Eager repeat control

| Pair | Order | Elapsed A | Elapsed B | Saved | Saved % | Decode A | Decode B | Saved | Saved % |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 145.442 | 142.658 | 2.785 | +1.91% | 144.423 | 141.474 | 2.949 | +2.04% |
| 2 | BA | 142.810 | 142.889 | -0.079 | -0.06% | 141.787 | 141.878 | -0.091 | -0.06% |
| 3 | BA | 140.659 | 140.746 | -0.087 | -0.06% | 139.629 | 139.721 | -0.092 | -0.07% |
| 4 | AB | 148.494 | 146.296 | 2.198 | +1.48% | 147.468 | 145.243 | 2.225 | +1.51% |
| 5 | AB | 145.112 | 143.197 | 1.916 | +1.32% | 144.071 | 142.164 | 1.907 | +1.32% |
| 6 | BA | 141.325 | 142.222 | -0.897 | -0.63% | 140.297 | 141.187 | -0.890 | -0.63% |
| 7 | BA | 141.838 | 141.898 | -0.060 | -0.04% | 140.637 | 140.869 | -0.232 | -0.17% |
| 8 | AB | 135.043 | 135.302 | -0.259 | -0.19% | 134.044 | 134.132 | -0.088 | -0.07% |

### Eager repeat control by position

Each saving is the paired difference in milliseconds per step over the same 512 positions. The final column subtracts late saving from early saving. Positive values indicate less saving late in that pair.

| Pair | Order | Early | Middle | Late | Early − late |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | +3.047 | +0.484 | +0.807 | +2.240 |
| 2 | BA | -0.003 | -0.792 | +0.426 | -0.429 |
| 3 | BA | -0.177 | +0.230 | -0.019 | -0.159 |
| 4 | AB | -1.050 | +2.414 | -0.141 | -0.910 |
| 5 | AB | +2.068 | +1.952 | -1.155 | +3.223 |
| 6 | BA | +0.269 | -0.929 | +0.141 | +0.128 |
| 7 | BA | -0.553 | +0.143 | +0.010 | -0.564 |
| 8 | AB | +0.344 | -0.252 | +0.161 | +0.183 |

## Decision checks

For each primary clock and the signed contrast the balanced result must exceed both thresholds in magnitude and pass sign and order checks. The middle window is descriptive.

| Endpoint | Unit | Balanced saving or erosion | Order and spread threshold | Repeat threshold | Result |
| --- | --- | ---: | ---: | ---: | --- |
| elapsed | s | 16.909 | 2.782 | 1.432 | faster |
| decode | s | 16.899 | 2.966 | 1.520 | faster |
| early | ms/step | 5.244 | 1.485 | 1.525 | faster |
| middle | ms/step | 5.882 | 1.657 | 1.441 | faster |
| late | ms/step | 6.261 | 1.453 | 0.648 | faster |
| change | ms/step | -0.903 | 1.287 | 1.675 | unresolved |

## All slots

W is the stock warm-up. D marks excluded byte diagnostics. For timed calls E is eager and G is first-use replay. A blank indicates a phase or diagnostic outside that call. Links show the native clocks and the per-layer trace.

| Slot | Case | Arm | Elapsed s | Decode s | First step ms | Setup ms | Disposal ms | Peak reserved MiB |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [0](evidence/time-0.json) | warm | W | 5.889 | — | — | — | — | 7134.0 |
| [1](evidence/time-1.json) | w09 | [D](evidence/trace-1.json) | 11.876 | 10.815 | 89.616 | 35.072 | — | 7192.0 |
| [2](evidence/time-2.json) | w02 | [D](evidence/trace-2.json) | 155.384 | 153.989 | 57.909 | — | — | 7192.0 |
| [3](evidence/time-3.json) | w09 | [D](evidence/trace-3.json) | 11.748 | 11.136 | 64.265 | — | 0.934 | 7192.0 |
| [4](evidence/time-4.json) | w02 | [E](evidence/trace-4.json) | 145.442 | 144.423 | 51.773 | — | — | 7192.0 |
| [5](evidence/time-5.json) | w02 | [E](evidence/trace-5.json) | 142.658 | 141.474 | 51.031 | — | — | 7192.0 |
| [6](evidence/time-6.json) | w02 | [E](evidence/trace-6.json) | 142.656 | 141.458 | 53.807 | — | — | 7192.0 |
| [7](evidence/time-7.json) | w02 | [G](evidence/trace-7.json) | 126.386 | 125.360 | 80.314 | 31.157 | 1.086 | 7250.0 |
| [8](evidence/time-8.json) | w02 | [G](evidence/trace-8.json) | 125.005 | 123.997 | 76.305 | 30.143 | 0.762 | 7308.0 |
| [9](evidence/time-9.json) | w02 | [E](evidence/trace-9.json) | 142.212 | 141.190 | 52.377 | — | — | 7308.0 |
| [10](evidence/time-10.json) | w02 | [E](evidence/trace-10.json) | 142.889 | 141.878 | 51.291 | — | — | 7308.0 |
| [11](evidence/time-11.json) | w02 | [E](evidence/trace-11.json) | 142.810 | 141.787 | 50.667 | — | — | 7308.0 |
| [12](evidence/time-12.json) | w02 | [E](evidence/trace-12.json) | 140.746 | 139.721 | 51.470 | — | — | 7308.0 |
| [13](evidence/time-13.json) | w02 | [E](evidence/trace-13.json) | 140.659 | 139.629 | 59.245 | — | — | 7308.0 |
| [14](evidence/time-14.json) | w02 | [G](evidence/trace-14.json) | 124.797 | 123.788 | 80.918 | 31.174 | 0.798 | 7366.0 |
| [15](evidence/time-15.json) | w02 | [E](evidence/trace-15.json) | 141.422 | 140.238 | 53.062 | — | — | 7366.0 |
| [16](evidence/time-16.json) | w02 | [E](evidence/trace-16.json) | 144.975 | 143.947 | 50.964 | — | — | 7366.0 |
| [17](evidence/time-17.json) | w02 | [G](evidence/trace-17.json) | 125.329 | 124.276 | 84.762 | 32.522 | 0.880 | 7424.0 |
| [18](evidence/time-18.json) | w02 | [E](evidence/trace-18.json) | 148.494 | 147.468 | 54.701 | — | — | 7424.0 |
| [19](evidence/time-19.json) | w02 | [E](evidence/trace-19.json) | 146.296 | 145.243 | 56.921 | — | — | 7424.0 |
| [20](evidence/time-20.json) | w02 | [E](evidence/trace-20.json) | 145.112 | 144.071 | 53.433 | — | — | 7424.0 |
| [21](evidence/time-21.json) | w02 | [E](evidence/trace-21.json) | 143.197 | 142.164 | 52.867 | — | — | 7424.0 |
| [22](evidence/time-22.json) | w02 | [E](evidence/trace-22.json) | 144.762 | 143.709 | 54.130 | — | — | 7424.0 |
| [23](evidence/time-23.json) | w02 | [G](evidence/trace-23.json) | 126.412 | 125.201 | 82.858 | 32.374 | 0.807 | 7482.0 |
| [24](evidence/time-24.json) | w02 | [G](evidence/trace-24.json) | 125.871 | 124.824 | 78.354 | 31.047 | 1.088 | 7540.0 |
| [25](evidence/time-25.json) | w02 | [E](evidence/trace-25.json) | 141.678 | 140.621 | 54.903 | — | — | 7540.0 |
| [26](evidence/time-26.json) | w02 | [E](evidence/trace-26.json) | 142.222 | 141.187 | 51.625 | — | — | 7540.0 |
| [27](evidence/time-27.json) | w02 | [E](evidence/trace-27.json) | 141.325 | 140.297 | 58.403 | — | — | 7540.0 |
| [28](evidence/time-28.json) | w02 | [E](evidence/trace-28.json) | 141.898 | 140.869 | 52.473 | — | — | 7540.0 |
| [29](evidence/time-29.json) | w02 | [E](evidence/trace-29.json) | 141.838 | 140.637 | 53.597 | — | — | 7540.0 |
| [30](evidence/time-30.json) | w02 | [G](evidence/trace-30.json) | 123.588 | 122.568 | 80.474 | 30.676 | 0.805 | 7598.0 |
| [31](evidence/time-31.json) | w02 | [E](evidence/trace-31.json) | 135.169 | 134.160 | 50.863 | — | — | 7598.0 |
| [32](evidence/time-32.json) | w02 | [E](evidence/trace-32.json) | 135.527 | 134.526 | 49.818 | — | — | 7598.0 |
| [33](evidence/time-33.json) | w02 | [G](evidence/trace-33.json) | 120.594 | 119.577 | 85.514 | 32.262 | 0.803 | 7656.0 |
| [34](evidence/time-34.json) | w02 | [E](evidence/trace-34.json) | 135.043 | 134.044 | 48.095 | — | — | 7656.0 |
| [35](evidence/time-35.json) | w02 | [E](evidence/trace-35.json) | 135.302 | 134.132 | 51.110 | — | — | 7656.0 |
