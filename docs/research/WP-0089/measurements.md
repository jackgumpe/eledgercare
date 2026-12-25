# Projection and complete request timings

All measurements below use milliseconds. Each local observation covers 210 decode positions across twelve layers. Positive differences favor arm B. AB runs arm A first and BA runs B first. In repeat controls both arms run eagerly. In replay comparisons A is eager and B is replay. Data come from the [complete timing record](../../coordination/WP-0089/summary.json). [Protocol](README.md) · [Local raw data](evidence/local.json) · [Return](evidence/return.json)

## Projection and publication · A eager, B replay

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 1,300.959 | 128.278 | 1,172.681 | +90.14% |
| 2 | BA | 1,277.866 | 127.977 | 1,149.889 | +89.99% |
| 3 | BA | 1,240.433 | 127.742 | 1,112.691 | +89.70% |
| 4 | AB | 1,315.988 | 127.991 | 1,187.997 | +90.27% |
| 5 | AB | 1,323.773 | 127.665 | 1,196.108 | +90.36% |
| 6 | BA | 1,321.610 | 127.993 | 1,193.617 | +90.32% |
| 7 | BA | 1,324.230 | 129.038 | 1,195.191 | +90.26% |
| 8 | AB | 1,274.437 | 127.590 | 1,146.846 | +89.99% |

The median paired difference was 1,180.339 ms and the median paired saving was +90.20%. The balanced difference was 1,166.152 ms against a dispersion and order threshold of 35.569 ms.

## Projection, publication and key append · A eager, B replay

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 1,362.630 | 153.753 | 1,208.877 | +88.72% |
| 2 | BA | 1,311.821 | 153.411 | 1,158.410 | +88.31% |
| 3 | BA | 1,299.243 | 142.430 | 1,156.812 | +89.04% |
| 4 | AB | 1,321.296 | 153.904 | 1,167.392 | +88.35% |
| 5 | AB | 1,335.040 | 156.037 | 1,179.004 | +88.31% |
| 6 | BA | 1,363.282 | 154.405 | 1,208.877 | +88.67% |
| 7 | BA | 1,371.185 | 155.997 | 1,215.189 | +88.62% |
| 8 | AB | 1,353.231 | 154.464 | 1,198.767 | +88.59% |

The median paired difference was 1,188.885 ms and the median paired saving was +88.60%. The balanced difference was 1,188.792 ms against a dispersion and order threshold of 23.334 ms.

Graph setup took 33.440 ms. Final disposal took 0.769 ms.

## Whole request · A eager, B eager

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 10,461.279 | 10,909.563 | -448.284 | -4.29% |
| 2 | BA | 11,564.239 | 11,417.180 | 147.059 | +1.27% |
| 3 | BA | 10,977.958 | 11,425.108 | -447.149 | -4.07% |
| 4 | AB | 11,034.387 | 10,836.104 | 198.283 | +1.80% |
| 5 | AB | 10,734.768 | 10,943.626 | -208.858 | -1.95% |
| 6 | BA | 11,809.766 | 11,131.833 | 677.933 | +5.74% |
| 7 | BA | 11,037.841 | 11,314.334 | -276.492 | -2.50% |
| 8 | AB | 11,266.294 | 11,308.530 | -42.235 | -0.37% |

The median paired difference was -125.547 ms and the median paired saving was -1.16%. The balanced difference was -137.523 ms against a dispersion and order threshold of 620.388 ms.

## Whole request · A eager, B replay

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 10,964.098 | 10,037.195 | 926.903 | +8.45% |
| 2 | BA | 11,019.683 | 10,283.775 | 735.908 | +6.68% |
| 3 | BA | 10,862.615 | 9,672.106 | 1,190.510 | +10.96% |
| 4 | AB | 10,839.732 | 9,553.005 | 1,286.727 | +11.87% |
| 5 | AB | 10,625.551 | 9,759.586 | 865.965 | +8.15% |
| 6 | BA | 11,006.144 | 9,755.107 | 1,251.038 | +11.37% |
| 7 | BA | 11,388.295 | 9,990.544 | 1,397.751 | +12.27% |
| 8 | AB | 11,392.044 | 9,857.159 | 1,534.885 | +13.47% |

The median paired difference was 1,220.774 ms and the median paired saving was +11.16%. The balanced difference was 1,148.560 ms against a dispersion and order threshold of 407.213 ms.

The repeat threshold was 443.396 ms. The repeat comparison did not trigger a directional veto. The result was **faster**.

## Decode · A eager, B eager

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 9,883.277 | 10,342.464 | -459.187 | -4.65% |
| 2 | BA | 10,962.550 | 10,781.597 | 180.952 | +1.65% |
| 3 | BA | 10,389.261 | 10,831.345 | -442.084 | -4.26% |
| 4 | AB | 10,453.562 | 10,264.946 | 188.616 | +1.80% |
| 5 | AB | 10,154.372 | 10,359.236 | -204.864 | -2.02% |
| 6 | BA | 11,224.532 | 10,559.560 | 664.972 | +5.92% |
| 7 | BA | 10,456.993 | 10,734.392 | -277.399 | -2.65% |
| 8 | AB | 10,681.706 | 10,700.910 | -19.204 | -0.18% |

The median paired difference was -112.034 ms and the median paired saving was -1.10%. The balanced difference was -132.926 ms against a dispersion and order threshold of 635.420 ms.

## Decode · A eager, B replay

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 10,359.592 | 9,441.387 | 918.205 | +8.86% |
| 2 | BA | 10,429.446 | 9,683.275 | 746.170 | +7.15% |
| 3 | BA | 10,252.069 | 9,093.208 | 1,158.861 | +11.30% |
| 4 | AB | 10,265.237 | 8,970.405 | 1,294.831 | +12.61% |
| 5 | AB | 10,058.277 | 9,160.654 | 897.623 | +8.92% |
| 6 | BA | 10,414.107 | 9,176.091 | 1,238.015 | +11.89% |
| 7 | BA | 10,800.371 | 9,408.877 | 1,391.493 | +12.88% |
| 8 | AB | 10,805.822 | 9,266.610 | 1,539.212 | +14.24% |

The median paired difference was 1,198.438 ms and the median paired saving was +11.60%. The balanced difference was 1,147.333 ms against a dispersion and order threshold of 394.658 ms.

The repeat threshold was 434.918 ms. The repeat comparison did not trigger a directional veto. The result was **faster**.

## Single request sensitivity · A eager, B replay plus all setup and disposal

| Pair | Order | A | B | A − B | Saving |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 10,964.098 | 10,071.404 | 892.694 | +8.14% |
| 2 | BA | 11,019.683 | 10,317.984 | 701.699 | +6.37% |
| 3 | BA | 10,862.615 | 9,706.315 | 1,156.300 | +10.64% |
| 4 | AB | 10,839.732 | 9,587.214 | 1,252.518 | +11.55% |
| 5 | AB | 10,625.551 | 9,793.795 | 831.756 | +7.83% |
| 6 | BA | 11,006.144 | 9,789.316 | 1,216.829 | +11.06% |
| 7 | BA | 11,388.295 | 10,024.753 | 1,363.542 | +11.97% |
| 8 | AB | 11,392.044 | 9,891.368 | 1,500.676 | +13.17% |

The median paired difference was 1,186.565 ms and the median paired saving was +10.85%. The balanced difference was 1,114.351 ms against a dispersion and order threshold of 407.213 ms.

The sensitivity result was **faster**. Summed over the eight observed comparisons with one setup and one disposal, the elapsed difference was 9,155.478 ms.

## Slot record

W is stock warm-up. C is collection. D and V are instrumented eager and replay diagnostics. These four slots stay outside paired estimates. E and G are timed eager and replay requests. Slot links open raw phase clocks.

| Slot | Arm | Elapsed | Decode | Peak Torch reserved MiB |
| ---: | --- | ---: | ---: | ---: |
| [0](evidence/time-0.json) | W | 5,612.319 | — | 7134.0 |
| [1](evidence/time-1.json) | C | 11,194.577 | 10,126.877 | 7136.0 |
| [2](evidence/time-2.json) | D | 12,328.396 | 11,720.477 | 7210.0 |
| [3](evidence/time-3.json) | V | 11,132.990 | 10,507.882 | 7210.0 |
| [4](evidence/time-4.json) | E | 10,461.279 | 9,883.277 | 7210.0 |
| [5](evidence/time-5.json) | E | 10,909.563 | 10,342.464 | 7210.0 |
| [6](evidence/time-6.json) | E | 10,964.098 | 10,359.592 | 7210.0 |
| [7](evidence/time-7.json) | G | 10,037.195 | 9,441.387 | 7210.0 |
| [8](evidence/time-8.json) | G | 10,283.775 | 9,683.275 | 7210.0 |
| [9](evidence/time-9.json) | E | 11,019.683 | 10,429.446 | 7210.0 |
| [10](evidence/time-10.json) | E | 11,417.180 | 10,781.597 | 7210.0 |
| [11](evidence/time-11.json) | E | 11,564.239 | 10,962.550 | 7210.0 |
| [12](evidence/time-12.json) | E | 11,425.108 | 10,831.345 | 7210.0 |
| [13](evidence/time-13.json) | E | 10,977.958 | 10,389.261 | 7210.0 |
| [14](evidence/time-14.json) | G | 9,672.106 | 9,093.208 | 7210.0 |
| [15](evidence/time-15.json) | E | 10,862.615 | 10,252.069 | 7210.0 |
| [16](evidence/time-16.json) | E | 10,839.732 | 10,265.237 | 7210.0 |
| [17](evidence/time-17.json) | G | 9,553.005 | 8,970.405 | 7210.0 |
| [18](evidence/time-18.json) | E | 11,034.387 | 10,453.562 | 7210.0 |
| [19](evidence/time-19.json) | E | 10,836.104 | 10,264.946 | 7210.0 |
| [20](evidence/time-20.json) | E | 10,734.768 | 10,154.372 | 7210.0 |
| [21](evidence/time-21.json) | E | 10,943.626 | 10,359.236 | 7210.0 |
| [22](evidence/time-22.json) | E | 10,625.551 | 10,058.277 | 7210.0 |
| [23](evidence/time-23.json) | G | 9,759.586 | 9,160.654 | 7210.0 |
| [24](evidence/time-24.json) | G | 9,755.107 | 9,176.091 | 7210.0 |
| [25](evidence/time-25.json) | E | 11,006.144 | 10,414.107 | 7210.0 |
| [26](evidence/time-26.json) | E | 11,131.833 | 10,559.560 | 7210.0 |
| [27](evidence/time-27.json) | E | 11,809.766 | 11,224.532 | 7210.0 |
| [28](evidence/time-28.json) | E | 11,314.334 | 10,734.392 | 7210.0 |
| [29](evidence/time-29.json) | E | 11,037.841 | 10,456.993 | 7210.0 |
| [30](evidence/time-30.json) | G | 9,990.544 | 9,408.877 | 7210.0 |
| [31](evidence/time-31.json) | E | 11,388.295 | 10,800.371 | 7210.0 |
| [32](evidence/time-32.json) | E | 11,392.044 | 10,805.822 | 7210.0 |
| [33](evidence/time-33.json) | G | 9,857.159 | 9,266.610 | 7210.0 |
| [34](evidence/time-34.json) | E | 11,266.294 | 10,681.706 | 7210.0 |
| [35](evidence/time-35.json) | E | 11,308.530 | 10,700.910 | 7210.0 |
