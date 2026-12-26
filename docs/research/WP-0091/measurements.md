# Synchronized memory measurements

[Findings](findings.md) · [Design](README.md) · [Primary summary](../../coordination/WP-0091/summary.json) · [Reproduction](reproduction.md)

MiB are bytes divided by 1,048,576. A slot links to observations and a stream label to its trace. Stream labels are local to each process. Live is after inference inside the binding. Release is after any graph disposal, before leaving the request scope. Exit is after that scope unwinds. Idle is the total size of wholly inactive segments at exit. Tagged idle is the subset in nonzero pools. The last column includes synchronized observations inside the elapsed clock.

## F · Request a stream and capture each time

| Call | Slot | Stream | Entry | Live | Release | Exit | Change | Allocated at exit | Idle | Tagged idle | Elapsed s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Warm | [0](evidence/memory-0.json) | — | 6,506 | — | — | 7,134 | +628 | 6,503.764 | 594 | 0 | [6.145](evidence/time-0.json) |
| Eager 1 | [1](evidence/memory-1.json) | [E](evidence/trace-1.json) | 7,134 | 7,134 | 7,134 | 7,134 | +0 | 6,503.772 | 594 | 0 | [11.414](evidence/time-1.json) |
| Eager 2 | [2](evidence/memory-2.json) | [E](evidence/trace-2.json) | 7,134 | 7,134 | 7,134 | 7,134 | +0 | 6,503.772 | 594 | 0 | [19.272](evidence/time-2.json) |
| 1 | [3](evidence/memory-3.json) | [1](evidence/trace-3.json) | 7,134 | 7,192 | 7,192 | 7,192 | +58 | 6,503.772 | 652 | 24 | [9.126](evidence/time-3.json) |
| 2 | [4](evidence/memory-4.json) | [2](evidence/trace-4.json) | 7,192 | 7,250 | 7,250 | 7,250 | +58 | 6,503.772 | 710 | 48 | [9.105](evidence/time-4.json) |
| 3 | [5](evidence/memory-5.json) | [3](evidence/trace-5.json) | 7,250 | 7,308 | 7,308 | 7,308 | +58 | 6,503.772 | 770 | 72 | [9.134](evidence/time-5.json) |
| 4 | [6](evidence/memory-6.json) | [4](evidence/trace-6.json) | 7,308 | 7,366 | 7,366 | 7,366 | +58 | 6,503.772 | 826 | 96 | [9.335](evidence/time-6.json) |
| 5 | [7](evidence/memory-7.json) | [5](evidence/trace-7.json) | 7,366 | 7,424 | 7,424 | 7,424 | +58 | 6,503.772 | 884 | 120 | [9.128](evidence/time-7.json) |
| 6 | [8](evidence/memory-8.json) | [6](evidence/trace-8.json) | 7,424 | 7,482 | 7,482 | 7,482 | +58 | 6,503.772 | 944 | 144 | [9.116](evidence/time-8.json) |
| 7 | [9](evidence/memory-9.json) | [7](evidence/trace-9.json) | 7,482 | 7,540 | 7,540 | 7,540 | +58 | 6,503.772 | 1,000 | 168 | [9.262](evidence/time-9.json) |
| 8 | [10](evidence/memory-10.json) | [8](evidence/trace-10.json) | 7,540 | 7,598 | 7,598 | 7,598 | +58 | 6,503.772 | 1,058 | 192 | [9.276](evidence/time-10.json) |
| 9 | [11](evidence/memory-11.json) | [9](evidence/trace-11.json) | 7,598 | 7,656 | 7,656 | 7,656 | +58 | 6,503.772 | 1,116 | 216 | [9.119](evidence/time-11.json) |
| 10 | [12](evidence/memory-12.json) | [10](evidence/trace-12.json) | 7,656 | 7,714 | 7,714 | 7,714 | +58 | 6,503.772 | 1,174 | 240 | [9.229](evidence/time-12.json) |
| 11 | [13](evidence/memory-13.json) | [11](evidence/trace-13.json) | 7,714 | 7,772 | 7,772 | 7,772 | +58 | 6,503.772 | 1,232 | 264 | [9.093](evidence/time-13.json) |
| 12 | [14](evidence/memory-14.json) | [12](evidence/trace-14.json) | 7,772 | 7,830 | 7,830 | 7,830 | +58 | 6,503.772 | 1,290 | 288 | [9.203](evidence/time-14.json) |
| 13 | [15](evidence/memory-15.json) | [13](evidence/trace-15.json) | 7,830 | 7,888 | 7,888 | 7,888 | +58 | 6,503.772 | 1,348 | 312 | [9.147](evidence/time-15.json) |
| 14 | [16](evidence/memory-16.json) | [14](evidence/trace-16.json) | 7,888 | 7,946 | 7,946 | 7,946 | +58 | 6,503.772 | 1,404 | 336 | [9.106](evidence/time-16.json) |
| 15 | [17](evidence/memory-17.json) | [15](evidence/trace-17.json) | 7,946 | 8,004 | 8,004 | 8,004 | +58 | 6,503.772 | 1,466 | 360 | [9.203](evidence/time-17.json) |
| 16 | [18](evidence/memory-18.json) | [16](evidence/trace-18.json) | 8,004 | 8,062 | 8,062 | 8,062 | +58 | 6,503.772 | 1,522 | 384 | [9.136](evidence/time-18.json) |
| 17 | [19](evidence/memory-19.json) | [17](evidence/trace-19.json) | 8,062 | 8,120 | 8,120 | 8,120 | +58 | 6,503.772 | 1,580 | 408 | [9.121](evidence/time-19.json) |
| 18 | [20](evidence/memory-20.json) | [18](evidence/trace-20.json) | 8,120 | 8,178 | 8,178 | 8,178 | +58 | 6,503.772 | 1,638 | 432 | [9.260](evidence/time-20.json) |
| 19 | [21](evidence/memory-21.json) | [19](evidence/trace-21.json) | 8,178 | 8,236 | 8,236 | 8,236 | +58 | 6,503.772 | 1,696 | 456 | [9.204](evidence/time-21.json) |
| 20 | [22](evidence/memory-22.json) | [20](evidence/trace-22.json) | 8,236 | 8,294 | 8,294 | 8,294 | +58 | 6,503.772 | 1,754 | 480 | [9.123](evidence/time-22.json) |
| 21 | [23](evidence/memory-23.json) | [21](evidence/trace-23.json) | 8,294 | 8,352 | 8,352 | 8,352 | +58 | 6,503.772 | 1,812 | 504 | [9.230](evidence/time-23.json) |
| 22 | [24](evidence/memory-24.json) | [22](evidence/trace-24.json) | 8,352 | 8,410 | 8,410 | 8,410 | +58 | 6,503.772 | 1,870 | 528 | [9.211](evidence/time-24.json) |
| 23 | [25](evidence/memory-25.json) | [23](evidence/trace-25.json) | 8,410 | 8,468 | 8,468 | 8,468 | +58 | 6,503.772 | 1,926 | 552 | [9.096](evidence/time-25.json) |
| 24 | [26](evidence/memory-26.json) | [24](evidence/trace-26.json) | 8,468 | 8,526 | 8,526 | 8,526 | +58 | 6,503.772 | 1,986 | 576 | [9.269](evidence/time-26.json) |
| 25 | [27](evidence/memory-27.json) | [25](evidence/trace-27.json) | 8,526 | 8,584 | 8,584 | 8,584 | +58 | 6,503.772 | 2,042 | 600 | [9.276](evidence/time-27.json) |
| 26 | [28](evidence/memory-28.json) | [26](evidence/trace-28.json) | 8,584 | 8,642 | 8,642 | 8,642 | +58 | 6,503.772 | 2,102 | 624 | [9.161](evidence/time-28.json) |
| 27 | [29](evidence/memory-29.json) | [27](evidence/trace-29.json) | 8,642 | 8,700 | 8,700 | 8,700 | +58 | 6,503.772 | 2,160 | 648 | [9.098](evidence/time-29.json) |
| 28 | [30](evidence/memory-30.json) | [28](evidence/trace-30.json) | 8,700 | 8,758 | 8,758 | 8,758 | +58 | 6,503.772 | 2,220 | 672 | [9.308](evidence/time-30.json) |
| 29 | [31](evidence/memory-31.json) | [29](evidence/trace-31.json) | 8,758 | 8,816 | 8,816 | 8,816 | +58 | 6,503.772 | 2,276 | 696 | [8.935](evidence/time-31.json) |
| 30 | [32](evidence/memory-32.json) | [30](evidence/trace-32.json) | 8,816 | 8,874 | 8,874 | 8,874 | +58 | 6,503.772 | 2,336 | 720 | [8.924](evidence/time-32.json) |
| 31 | [33](evidence/memory-33.json) | [31](evidence/trace-33.json) | 8,874 | 8,932 | 8,932 | 8,932 | +58 | 6,503.772 | 2,392 | 744 | [8.963](evidence/time-33.json) |
| 32 | [34](evidence/memory-34.json) | [32](evidence/trace-34.json) | 8,932 | 8,990 | 8,990 | 8,990 | +58 | 6,503.772 | 2,450 | 768 | [9.026](evidence/time-34.json) |
| 33 | [35](evidence/memory-35.json) | [1](evidence/trace-35.json) | 8,990 | 9,014 | 9,014 | 9,014 | +24 | 6,503.772 | 2,474 | 792 | [8.884](evidence/time-35.json) |
| 34 | [36](evidence/memory-36.json) | [2](evidence/trace-36.json) | 9,014 | 9,038 | 9,038 | 9,038 | +24 | 6,503.772 | 2,498 | 816 | [8.937](evidence/time-36.json) |
| 35 | [37](evidence/memory-37.json) | [3](evidence/trace-37.json) | 9,038 | 9,062 | 9,062 | 9,062 | +24 | 6,503.772 | 2,522 | 840 | [9.189](evidence/time-37.json) |
| 36 | [38](evidence/memory-38.json) | [4](evidence/trace-38.json) | 9,062 | 9,086 | 9,086 | 9,086 | +24 | 6,503.772 | 2,548 | 864 | [8.996](evidence/time-38.json) |
| 37 | [39](evidence/memory-39.json) | [5](evidence/trace-39.json) | 9,086 | 9,110 | 9,110 | 9,110 | +24 | 6,503.772 | 2,570 | 888 | [8.865](evidence/time-39.json) |
| 38 | [40](evidence/memory-40.json) | [6](evidence/trace-40.json) | 9,110 | 9,134 | 9,134 | 9,134 | +24 | 6,503.772 | 2,594 | 912 | [8.905](evidence/time-40.json) |
| 39 | [41](evidence/memory-41.json) | [7](evidence/trace-41.json) | 9,134 | 9,158 | 9,158 | 9,158 | +24 | 6,503.772 | 2,616 | 936 | [9.096](evidence/time-41.json) |
| 40 | [42](evidence/memory-42.json) | [8](evidence/trace-42.json) | 9,158 | 9,182 | 9,182 | 9,182 | +24 | 6,503.772 | 2,642 | 960 | [8.893](evidence/time-42.json) |
| Eager 3 | [43](evidence/memory-43.json) | [E](evidence/trace-43.json) | 9,182 | 9,182 | 9,182 | 9,182 | +0 | 6,503.772 | 2,642 | 960 | [10.042](evidence/time-43.json) |
| Dense check | [44](evidence/memory-44.json) | [9](evidence/trace-44.json) | 9,182 | 9,206 | 9,206 | 9,206 | +24 | 6,535.860 | 2,604 | 960 | [144.136](evidence/time-44.json) |
| Short check | [45](evidence/memory-45.json) | [9](evidence/trace-45.json) | 9,206 | 9,206 | 9,206 | 9,206 | +0 | 6,503.772 | 2,664 | 984 | [11.252](evidence/time-45.json) |

## S · Reuse one stream and capture each time

| Call | Slot | Stream | Entry | Live | Release | Exit | Change | Allocated at exit | Idle | Tagged idle | Elapsed s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Warm | [46](evidence/memory-46.json) | — | 6,506 | — | — | 7,134 | +628 | 6,503.764 | 594 | 0 | [5.289](evidence/time-46.json) |
| Eager 1 | [47](evidence/memory-47.json) | [E](evidence/trace-47.json) | 7,134 | 7,134 | 7,134 | 7,134 | +0 | 6,503.772 | 594 | 0 | [10.568](evidence/time-47.json) |
| Eager 2 | [48](evidence/memory-48.json) | [E](evidence/trace-48.json) | 7,134 | 7,134 | 7,134 | 7,134 | +0 | 6,503.772 | 594 | 0 | [10.085](evidence/time-48.json) |
| 1 | [49](evidence/memory-49.json) | [1](evidence/trace-49.json) | 7,134 | 7,192 | 7,192 | 7,192 | +58 | 6,503.772 | 652 | 24 | [9.019](evidence/time-49.json) |
| 2 | [50](evidence/memory-50.json) | [1](evidence/trace-50.json) | 7,192 | 7,216 | 7,216 | 7,216 | +24 | 6,503.772 | 676 | 48 | [9.067](evidence/time-50.json) |
| 3 | [51](evidence/memory-51.json) | [1](evidence/trace-51.json) | 7,216 | 7,240 | 7,240 | 7,240 | +24 | 6,503.772 | 702 | 72 | [9.031](evidence/time-51.json) |
| 4 | [52](evidence/memory-52.json) | [1](evidence/trace-52.json) | 7,240 | 7,264 | 7,264 | 7,264 | +24 | 6,503.772 | 724 | 96 | [8.976](evidence/time-52.json) |
| 5 | [53](evidence/memory-53.json) | [1](evidence/trace-53.json) | 7,264 | 7,288 | 7,288 | 7,288 | +24 | 6,503.772 | 748 | 120 | [8.964](evidence/time-53.json) |
| 6 | [54](evidence/memory-54.json) | [1](evidence/trace-54.json) | 7,288 | 7,312 | 7,312 | 7,312 | +24 | 6,503.772 | 774 | 144 | [8.979](evidence/time-54.json) |
| 7 | [55](evidence/memory-55.json) | [1](evidence/trace-55.json) | 7,312 | 7,336 | 7,336 | 7,336 | +24 | 6,503.772 | 796 | 168 | [8.954](evidence/time-55.json) |
| 8 | [56](evidence/memory-56.json) | [1](evidence/trace-56.json) | 7,336 | 7,360 | 7,360 | 7,360 | +24 | 6,503.772 | 820 | 192 | [8.934](evidence/time-56.json) |
| 9 | [57](evidence/memory-57.json) | [1](evidence/trace-57.json) | 7,360 | 7,384 | 7,384 | 7,384 | +24 | 6,503.772 | 844 | 216 | [8.998](evidence/time-57.json) |
| 10 | [58](evidence/memory-58.json) | [1](evidence/trace-58.json) | 7,384 | 7,408 | 7,408 | 7,408 | +24 | 6,503.772 | 868 | 240 | [8.995](evidence/time-58.json) |
| 11 | [59](evidence/memory-59.json) | [1](evidence/trace-59.json) | 7,408 | 7,432 | 7,432 | 7,432 | +24 | 6,503.772 | 892 | 264 | [9.032](evidence/time-59.json) |
| 12 | [60](evidence/memory-60.json) | [1](evidence/trace-60.json) | 7,432 | 7,456 | 7,456 | 7,456 | +24 | 6,503.772 | 916 | 288 | [9.125](evidence/time-60.json) |
| 13 | [61](evidence/memory-61.json) | [1](evidence/trace-61.json) | 7,456 | 7,480 | 7,480 | 7,480 | +24 | 6,503.772 | 940 | 312 | [8.962](evidence/time-61.json) |
| 14 | [62](evidence/memory-62.json) | [1](evidence/trace-62.json) | 7,480 | 7,504 | 7,504 | 7,504 | +24 | 6,503.772 | 962 | 336 | [8.982](evidence/time-62.json) |
| 15 | [63](evidence/memory-63.json) | [1](evidence/trace-63.json) | 7,504 | 7,528 | 7,528 | 7,528 | +24 | 6,503.772 | 990 | 360 | [9.016](evidence/time-63.json) |
| 16 | [64](evidence/memory-64.json) | [1](evidence/trace-64.json) | 7,528 | 7,552 | 7,552 | 7,552 | +24 | 6,503.772 | 1,012 | 384 | [8.891](evidence/time-64.json) |
| 17 | [65](evidence/memory-65.json) | [1](evidence/trace-65.json) | 7,552 | 7,576 | 7,576 | 7,576 | +24 | 6,503.772 | 1,036 | 408 | [8.940](evidence/time-65.json) |
| 18 | [66](evidence/memory-66.json) | [1](evidence/trace-66.json) | 7,576 | 7,600 | 7,600 | 7,600 | +24 | 6,503.772 | 1,060 | 432 | [8.912](evidence/time-66.json) |
| 19 | [67](evidence/memory-67.json) | [1](evidence/trace-67.json) | 7,600 | 7,624 | 7,624 | 7,624 | +24 | 6,503.772 | 1,084 | 456 | [8.884](evidence/time-67.json) |
| 20 | [68](evidence/memory-68.json) | [1](evidence/trace-68.json) | 7,624 | 7,648 | 7,648 | 7,648 | +24 | 6,503.772 | 1,108 | 480 | [8.946](evidence/time-68.json) |
| 21 | [69](evidence/memory-69.json) | [1](evidence/trace-69.json) | 7,648 | 7,672 | 7,672 | 7,672 | +24 | 6,503.772 | 1,132 | 504 | [8.998](evidence/time-69.json) |
| 22 | [70](evidence/memory-70.json) | [1](evidence/trace-70.json) | 7,672 | 7,696 | 7,696 | 7,696 | +24 | 6,503.772 | 1,156 | 528 | [8.957](evidence/time-70.json) |
| 23 | [71](evidence/memory-71.json) | [1](evidence/trace-71.json) | 7,696 | 7,720 | 7,720 | 7,720 | +24 | 6,503.772 | 1,178 | 552 | [9.054](evidence/time-71.json) |
| 24 | [72](evidence/memory-72.json) | [1](evidence/trace-72.json) | 7,720 | 7,744 | 7,744 | 7,744 | +24 | 6,503.772 | 1,204 | 576 | [9.022](evidence/time-72.json) |
| 25 | [73](evidence/memory-73.json) | [1](evidence/trace-73.json) | 7,744 | 7,768 | 7,768 | 7,768 | +24 | 6,503.772 | 1,226 | 600 | [9.044](evidence/time-73.json) |
| 26 | [74](evidence/memory-74.json) | [1](evidence/trace-74.json) | 7,768 | 7,792 | 7,792 | 7,792 | +24 | 6,503.772 | 1,252 | 624 | [9.004](evidence/time-74.json) |
| 27 | [75](evidence/memory-75.json) | [1](evidence/trace-75.json) | 7,792 | 7,816 | 7,816 | 7,816 | +24 | 6,503.772 | 1,276 | 648 | [9.144](evidence/time-75.json) |
| 28 | [76](evidence/memory-76.json) | [1](evidence/trace-76.json) | 7,816 | 7,840 | 7,840 | 7,840 | +24 | 6,503.772 | 1,302 | 672 | [8.960](evidence/time-76.json) |
| 29 | [77](evidence/memory-77.json) | [1](evidence/trace-77.json) | 7,840 | 7,864 | 7,864 | 7,864 | +24 | 6,503.772 | 1,324 | 696 | [8.926](evidence/time-77.json) |
| 30 | [78](evidence/memory-78.json) | [1](evidence/trace-78.json) | 7,864 | 7,888 | 7,888 | 7,888 | +24 | 6,503.772 | 1,350 | 720 | [8.780](evidence/time-78.json) |
| 31 | [79](evidence/memory-79.json) | [1](evidence/trace-79.json) | 7,888 | 7,912 | 7,912 | 7,912 | +24 | 6,503.772 | 1,372 | 744 | [8.761](evidence/time-79.json) |
| 32 | [80](evidence/memory-80.json) | [1](evidence/trace-80.json) | 7,912 | 7,936 | 7,936 | 7,936 | +24 | 6,503.772 | 1,396 | 768 | [8.815](evidence/time-80.json) |
| 33 | [81](evidence/memory-81.json) | [1](evidence/trace-81.json) | 7,936 | 7,960 | 7,960 | 7,960 | +24 | 6,503.772 | 1,420 | 792 | [8.745](evidence/time-81.json) |
| 34 | [82](evidence/memory-82.json) | [1](evidence/trace-82.json) | 7,960 | 7,984 | 7,984 | 7,984 | +24 | 6,503.772 | 1,444 | 816 | [8.757](evidence/time-82.json) |
| 35 | [83](evidence/memory-83.json) | [1](evidence/trace-83.json) | 7,984 | 8,008 | 8,008 | 8,008 | +24 | 6,503.772 | 1,468 | 840 | [8.791](evidence/time-83.json) |
| 36 | [84](evidence/memory-84.json) | [1](evidence/trace-84.json) | 8,008 | 8,032 | 8,032 | 8,032 | +24 | 6,503.772 | 1,494 | 864 | [8.766](evidence/time-84.json) |
| 37 | [85](evidence/memory-85.json) | [1](evidence/trace-85.json) | 8,032 | 8,056 | 8,056 | 8,056 | +24 | 6,503.772 | 1,516 | 888 | [8.763](evidence/time-85.json) |
| 38 | [86](evidence/memory-86.json) | [1](evidence/trace-86.json) | 8,056 | 8,080 | 8,080 | 8,080 | +24 | 6,503.772 | 1,540 | 912 | [8.793](evidence/time-86.json) |
| 39 | [87](evidence/memory-87.json) | [1](evidence/trace-87.json) | 8,080 | 8,104 | 8,104 | 8,104 | +24 | 6,503.772 | 1,562 | 936 | [8.753](evidence/time-87.json) |
| 40 | [88](evidence/memory-88.json) | [1](evidence/trace-88.json) | 8,104 | 8,128 | 8,128 | 8,128 | +24 | 6,503.772 | 1,588 | 960 | [8.930](evidence/time-88.json) |
| Eager 3 | [89](evidence/memory-89.json) | [E](evidence/trace-89.json) | 8,128 | 8,128 | 8,128 | 8,128 | +0 | 6,503.772 | 1,588 | 960 | [9.842](evidence/time-89.json) |
| Dense check | [90](evidence/memory-90.json) | [1](evidence/trace-90.json) | 8,128 | 8,152 | 8,152 | 8,152 | +24 | 6,535.860 | 1,550 | 960 | [142.208](evidence/time-90.json) |
| Short check | [91](evidence/memory-91.json) | [1](evidence/trace-91.json) | 8,152 | 8,152 | 8,152 | 8,152 | +0 | 6,503.772 | 1,610 | 984 | [10.880](evidence/time-91.json) |

## P · Keep one graph set through call 40

| Call | Slot | Stream | Entry | Live | Release | Exit | Change | Allocated at exit | Idle | Tagged idle | Elapsed s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Warm | [92](evidence/memory-92.json) | — | 6,506 | — | — | 7,134 | +628 | 6,503.764 | 594 | 0 | [5.252](evidence/time-92.json) |
| Eager 1 | [93](evidence/memory-93.json) | [E](evidence/trace-93.json) | 7,134 | 7,134 | 7,134 | 7,134 | +0 | 6,503.772 | 594 | 0 | [10.543](evidence/time-93.json) |
| Eager 2 | [94](evidence/memory-94.json) | [E](evidence/trace-94.json) | 7,134 | 7,134 | 7,134 | 7,134 | +0 | 6,503.772 | 594 | 0 | [9.967](evidence/time-94.json) |
| 1 | [95](evidence/memory-95.json) | [1](evidence/trace-95.json) | 7,134 | 7,192 | 7,192 | 7,192 | +58 | 6,535.836 | 594 | 0 | [8.887](evidence/time-95.json) |
| 2 | [96](evidence/memory-96.json) | [1](evidence/trace-96.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.860](evidence/time-96.json) |
| 3 | [97](evidence/memory-97.json) | [1](evidence/trace-97.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.846](evidence/time-97.json) |
| 4 | [98](evidence/memory-98.json) | [1](evidence/trace-98.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.930](evidence/time-98.json) |
| 5 | [99](evidence/memory-99.json) | [1](evidence/trace-99.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.930](evidence/time-99.json) |
| 6 | [100](evidence/memory-100.json) | [1](evidence/trace-100.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.878](evidence/time-100.json) |
| 7 | [101](evidence/memory-101.json) | [1](evidence/trace-101.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.957](evidence/time-101.json) |
| 8 | [102](evidence/memory-102.json) | [1](evidence/trace-102.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.922](evidence/time-102.json) |
| 9 | [103](evidence/memory-103.json) | [1](evidence/trace-103.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.856](evidence/time-103.json) |
| 10 | [104](evidence/memory-104.json) | [1](evidence/trace-104.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.837](evidence/time-104.json) |
| 11 | [105](evidence/memory-105.json) | [1](evidence/trace-105.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.865](evidence/time-105.json) |
| 12 | [106](evidence/memory-106.json) | [1](evidence/trace-106.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.926](evidence/time-106.json) |
| 13 | [107](evidence/memory-107.json) | [1](evidence/trace-107.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.912](evidence/time-107.json) |
| 14 | [108](evidence/memory-108.json) | [1](evidence/trace-108.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.907](evidence/time-108.json) |
| 15 | [109](evidence/memory-109.json) | [1](evidence/trace-109.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.949](evidence/time-109.json) |
| 16 | [110](evidence/memory-110.json) | [1](evidence/trace-110.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.871](evidence/time-110.json) |
| 17 | [111](evidence/memory-111.json) | [1](evidence/trace-111.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.939](evidence/time-111.json) |
| 18 | [112](evidence/memory-112.json) | [1](evidence/trace-112.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.927](evidence/time-112.json) |
| 19 | [113](evidence/memory-113.json) | [1](evidence/trace-113.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.911](evidence/time-113.json) |
| 20 | [114](evidence/memory-114.json) | [1](evidence/trace-114.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.853](evidence/time-114.json) |
| 21 | [115](evidence/memory-115.json) | [1](evidence/trace-115.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.897](evidence/time-115.json) |
| 22 | [116](evidence/memory-116.json) | [1](evidence/trace-116.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.887](evidence/time-116.json) |
| 23 | [117](evidence/memory-117.json) | [1](evidence/trace-117.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.907](evidence/time-117.json) |
| 24 | [118](evidence/memory-118.json) | [1](evidence/trace-118.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.857](evidence/time-118.json) |
| 25 | [119](evidence/memory-119.json) | [1](evidence/trace-119.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.907](evidence/time-119.json) |
| 26 | [120](evidence/memory-120.json) | [1](evidence/trace-120.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.917](evidence/time-120.json) |
| 27 | [121](evidence/memory-121.json) | [1](evidence/trace-121.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.892](evidence/time-121.json) |
| 28 | [122](evidence/memory-122.json) | [1](evidence/trace-122.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.899](evidence/time-122.json) |
| 29 | [123](evidence/memory-123.json) | [1](evidence/trace-123.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.870](evidence/time-123.json) |
| 30 | [124](evidence/memory-124.json) | [1](evidence/trace-124.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.862](evidence/time-124.json) |
| 31 | [125](evidence/memory-125.json) | [1](evidence/trace-125.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.856](evidence/time-125.json) |
| 32 | [126](evidence/memory-126.json) | [1](evidence/trace-126.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.889](evidence/time-126.json) |
| 33 | [127](evidence/memory-127.json) | [1](evidence/trace-127.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.850](evidence/time-127.json) |
| 34 | [128](evidence/memory-128.json) | [1](evidence/trace-128.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.857](evidence/time-128.json) |
| 35 | [129](evidence/memory-129.json) | [1](evidence/trace-129.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.903](evidence/time-129.json) |
| 36 | [130](evidence/memory-130.json) | [1](evidence/trace-130.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [9.011](evidence/time-130.json) |
| 37 | [131](evidence/memory-131.json) | [1](evidence/trace-131.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.899](evidence/time-131.json) |
| 38 | [132](evidence/memory-132.json) | [1](evidence/trace-132.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.883](evidence/time-132.json) |
| 39 | [133](evidence/memory-133.json) | [1](evidence/trace-133.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,535.836 | 594 | 0 | [8.914](evidence/time-133.json) |
| 40 | [134](evidence/memory-134.json) | [1](evidence/trace-134.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,503.772 | 652 | 24 | [8.921](evidence/time-134.json) |
| Eager 3 | [135](evidence/memory-135.json) | [E](evidence/trace-135.json) | 7,192 | 7,192 | 7,192 | 7,192 | +0 | 6,503.772 | 652 | 24 | [10.041](evidence/time-135.json) |
| Dense check | [136](evidence/memory-136.json) | [2](evidence/trace-136.json) | 7,192 | 7,250 | 7,250 | 7,250 | +58 | 6,535.860 | 652 | 24 | [141.433](evidence/time-136.json) |
| Short check | [137](evidence/memory-137.json) | [2](evidence/trace-137.json) | 7,250 | 7,250 | 7,250 | 7,250 | +0 | 6,503.772 | 710 | 48 | [10.796](evidence/time-137.json) |
