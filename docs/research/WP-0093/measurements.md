# All measurements for the main attention projection comparison

[Findings](findings.md) · [Pair chart](pairs.svg) · [Protocol](README.md) · [Offline checks](reproduction.md) · [Full precision JSON](../../coordination/WP-0093/summary.json)

Both paths replay the router. A computes the three main projections eagerly. B captures and replays them as a group. Numbers are in milliseconds unless labeled otherwise. A positive difference favors B. A/A repeat controls receive the same order labels as their matched A/B pairs. Slots are numbered from zero.

## Eight comparisons

The primary endpoints are synchronized whole-request and decode time. Each pair compares the same 210-step request. The percent is the saving divided by A for that pair. The control column gives both slot numbers in subtraction order.

| Round | Order | A slot | B slot | A | B | Saved | Saved % | Control slots | Control Δ | Decode Δ | First Δ | Other 209 Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 2 | 3 | 9,231.698 | 9,163.703 | 67.995 | 0.74% | 4 − 5 | -187.531 | 59.820 | -5.720 | 65.540 |
| 2 | BA | 7 | 6 | 9,265.161 | 9,316.691 | -51.530 | -0.56% | 9 − 8 | 36.452 | -166.266 | -6.032 | -160.234 |
| 3 | BA | 11 | 10 | 9,408.122 | 9,195.632 | 212.490 | 2.26% | 13 − 12 | 85.611 | 42.802 | -6.510 | 49.312 |
| 4 | AB | 16 | 17 | 9,199.154 | 9,211.005 | -11.851 | -0.13% | 14 − 15 | -22.531 | -11.905 | -6.909 | -4.997 |
| 5 | AB | 20 | 21 | 9,196.354 | 9,456.442 | -260.088 | -2.83% | 18 − 19 | -32.511 | -263.386 | -8.716 | -254.670 |
| 6 | BA | 25 | 24 | 9,170.624 | 9,134.339 | 36.285 | 0.40% | 23 − 22 | -52.039 | 48.035 | -7.302 | 55.337 |
| 7 | BA | 29 | 28 | 9,209.123 | 9,268.638 | -59.515 | -0.65% | 27 − 26 | 1.267 | -61.321 | -8.289 | -53.032 |
| 8 | AB | 30 | 31 | 9,212.391 | 9,201.091 | 11.300 | 0.12% | 32 − 33 | -47.017 | 11.692 | -7.169 | 18.861 |

## Direction and noise checks

Balanced is the median of the four opposite-order block means. Hurdle is twice the larger of the block median absolute deviation and the median absolute order contrast. Floor is the largest block mean of absolute repeat gaps. A reason in the result column indicates an unresolved direction. The wins column counts pairs in which B was faster. Only the first two rows determine the primary timing result.

| Clock | Wins | Median Δ | Median % | Balanced | Hurdle | Floor | Veto | Net Δ | Result or failed checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole request | 4 | -0.276 | -0.0031% | -7.938 | 171.933 | 111.992 | No | -54.915 | wins, blocks, margin, repeat floor |
| Decode | 4 | -0.106 | -0.0013% | -39.019 | 149.550 | 123.551 | No | -340.528 | wins, blocks, margin, repeat floor |
| First step | 0 | -7.039 | -15.72% | -7.219 | 1.300 | 1.295 | No | -56.646 | Slower |
| Other 209 steps | 4 | 6.932 | 0.0805% | -32.216 | 148.833 | 123.952 | No | -283.881 | wins, blocks, margin, repeat floor |
| Less recorded setup and disposal | 4 | 6.690 | 0.0726% | -0.865 | 172.217 | 111.992 | No | 1.699 | wins, blocks, margin, repeat floor |

## Opposite orders

Each row combines one AB difference and one BA difference. Order contrast is half the AB difference minus half the BA difference.

| Clock | Rounds | AB Δ | BA Δ | Mean | Order contrast | Control mean | Mean absolute control |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole request | 1–2 | 67.995 | -51.530 | 8.233 | 59.762 | -75.540 | 111.992 |
| Whole request | 3–4 | -11.851 | 212.490 | 100.319 | -112.171 | 31.540 | 54.071 |
| Whole request | 5–6 | -260.088 | 36.285 | -111.902 | -148.186 | -42.275 | 42.275 |
| Whole request | 7–8 | 11.300 | -59.515 | -24.108 | 35.408 | -22.875 | 24.142 |
| Decode | 1–2 | 59.820 | -166.266 | -53.223 | 113.043 | -69.810 | 123.551 |
| Decode | 3–4 | -11.905 | 42.802 | 15.449 | -27.354 | 25.894 | 50.014 |
| Decode | 5–6 | -263.386 | 48.035 | -107.675 | -155.710 | -35.691 | 35.691 |
| Decode | 7–8 | 11.692 | -61.321 | -24.814 | 36.507 | -30.677 | 30.677 |
| First step | 1–2 | -5.720 | -6.032 | -5.876 | 0.156 | 0.911 | 0.911 |
| First step | 3–4 | -6.909 | -6.510 | -6.709 | -0.199 | -0.110 | 0.488 |
| First step | 5–6 | -8.716 | -7.302 | -8.009 | -0.707 | -0.332 | 1.295 |
| First step | 7–8 | -7.169 | -8.289 | -7.729 | 0.560 | 0.319 | 0.401 |
| Other 209 steps | 1–2 | 65.540 | -160.234 | -47.347 | 112.887 | -70.720 | 123.952 |
| Other 209 steps | 3–4 | -4.997 | 49.312 | 22.158 | -27.154 | 26.004 | 49.526 |
| Other 209 steps | 5–6 | -254.670 | 55.337 | -99.666 | -155.004 | -35.359 | 35.359 |
| Other 209 steps | 7–8 | 18.861 | -53.032 | -17.086 | 35.946 | -30.996 | 30.996 |
| Less recorded setup and disposal | 1–2 | 75.231 | -44.593 | 15.319 | 59.912 | -75.540 | 111.992 |
| Less recorded setup and disposal | 3–4 | -4.905 | 219.703 | 107.399 | -112.304 | 31.540 | 54.071 |
| Less recorded setup and disposal | 5–6 | -252.791 | 43.153 | -104.819 | -147.972 | -42.275 | 42.275 |
| Less recorded setup and disposal | 7–8 | 18.285 | -52.383 | -17.049 | 35.334 | -22.875 | 24.142 |

## Setup and local variation

Recorded main setup and disposal are included in whole-request time. Adding them back to the saving is a sensitivity calculation. The last two columns compare each B with the immediately preceding A, then the first following A with the next A.

| B slot | Setup | Disposal | Paid saving | Saving with costs removed | Preceding A − B | Following A1 − A2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 6.955 | 0.281 | 67.995 | 75.231 | 67.995 | -187.531 |
| 6 | 6.666 | 0.271 | -51.530 | -44.593 | 40.208 | 14.282 |
| 10 | 6.936 | 0.277 | 212.490 | 219.703 | 91.699 | 178.447 |
| 17 | 6.660 | 0.286 | -11.851 | -4.905 | -11.851 | -32.511 |
| 21 | 7.007 | 0.290 | -260.088 | -252.791 | -260.088 | 52.039 |
| 24 | 6.557 | 0.311 | 36.285 | 43.153 | 53.664 | -13.738 |
| 28 | 6.846 | 0.286 | -59.515 | -52.383 | -83.009 | -3.268 |
| 31 | 6.679 | 0.306 | 11.300 | 18.285 | 11.300 | -47.017 |

## All 38 slots

Slot links open raw request clocks. Projection traces are linked by path. Diagnostic clocks include extra comparisons and are excluded. MiB is 1,048,576 bytes. Δ is the exit minus entry reservation. Tagged Δ covers graph pools only. Live counts refer to tracked main and router objects remaining at scope exit.

| Slot | Role | Path | Elapsed | Decode | First | Other 209 | Entry MiB | Δ MiB | Tagged Δ MiB | Peak MiB | Main live | Router live |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [0](evidence/time-0.json) | warm | stock | 5,868.580 | — | — | — | 6506 | 628 | 0 | 7134 | 0 | 0 |
| [1](evidence/time-1.json) | bracket | [A](evidence/trace-1.json) | 9,801.493 | 8,747.689 | 79.906 | 8,667.783 | 7134 | 58 | 24 | 7192 | 0 | 72 |
| [2](evidence/time-2.json) | scored | [A](evidence/trace-2.json) | 9,231.698 | 8,660.880 | 46.774 | 8,614.106 | 7192 | 0 | 0 | 7192 | 0 | 72 |
| [3](evidence/time-3.json) | scored | [B](evidence/trace-3.json) | 9,163.703 | 8,601.060 | 52.494 | 8,548.566 | 7192 | 24 | 24 | 7216 | 0 | 72 |
| [4](evidence/time-4.json) | scored | [A](evidence/trace-4.json) | 9,169.367 | 8,601.822 | 45.338 | 8,556.484 | 7216 | 0 | 0 | 7216 | 0 | 72 |
| [5](evidence/time-5.json) | scored | [A](evidence/trace-5.json) | 9,356.899 | 8,795.183 | 44.026 | 8,751.157 | 7216 | 0 | 0 | 7216 | 0 | 72 |
| [6](evidence/time-6.json) | scored | [B](evidence/trace-6.json) | 9,316.691 | 8,748.938 | 52.377 | 8,696.562 | 7216 | 24 | 24 | 7240 | 0 | 72 |
| [7](evidence/time-7.json) | scored | [A](evidence/trace-7.json) | 9,265.161 | 8,582.673 | 46.345 | 8,536.328 | 7240 | 0 | 0 | 7240 | 0 | 72 |
| [8](evidence/time-8.json) | scored | [A](evidence/trace-8.json) | 9,250.879 | 8,607.676 | 43.972 | 8,563.704 | 7240 | 0 | 0 | 7240 | 0 | 72 |
| [9](evidence/time-9.json) | scored | [A](evidence/trace-9.json) | 9,287.331 | 8,661.418 | 44.482 | 8,616.936 | 7240 | 0 | 0 | 7240 | 0 | 72 |
| [10](evidence/time-10.json) | scored | [B](evidence/trace-10.json) | 9,195.632 | 8,630.747 | 54.016 | 8,576.731 | 7240 | 24 | 24 | 7264 | 0 | 72 |
| [11](evidence/time-11.json) | scored | [A](evidence/trace-11.json) | 9,408.122 | 8,673.549 | 47.506 | 8,626.043 | 7264 | 0 | 0 | 7264 | 0 | 72 |
| [12](evidence/time-12.json) | scored | [A](evidence/trace-12.json) | 9,229.675 | 8,664.034 | 44.056 | 8,619.978 | 7264 | 0 | 0 | 7264 | 0 | 72 |
| [13](evidence/time-13.json) | scored | [A](evidence/trace-13.json) | 9,315.286 | 8,739.942 | 44.434 | 8,695.508 | 7264 | 0 | 0 | 7264 | 0 | 72 |
| [14](evidence/time-14.json) | scored | [A](evidence/trace-14.json) | 9,267.538 | 8,700.133 | 44.826 | 8,655.307 | 7264 | 0 | 0 | 7264 | 0 | 72 |
| [15](evidence/time-15.json) | scored | [A](evidence/trace-15.json) | 9,290.069 | 8,724.253 | 45.424 | 8,678.829 | 7264 | 0 | 0 | 7264 | 0 | 72 |
| [16](evidence/time-16.json) | scored | [A](evidence/trace-16.json) | 9,199.154 | 8,631.135 | 45.083 | 8,586.052 | 7264 | 0 | 0 | 7264 | 0 | 72 |
| [17](evidence/time-17.json) | scored | [B](evidence/trace-17.json) | 9,211.005 | 8,643.040 | 51.992 | 8,591.048 | 7264 | 24 | 24 | 7288 | 0 | 72 |
| [18](evidence/time-18.json) | scored | [A](evidence/trace-18.json) | 9,264.153 | 8,691.705 | 44.782 | 8,646.923 | 7288 | 0 | 0 | 7288 | 0 | 72 |
| [19](evidence/time-19.json) | scored | [A](evidence/trace-19.json) | 9,296.664 | 8,726.762 | 43.819 | 8,682.943 | 7288 | 0 | 0 | 7288 | 0 | 72 |
| [20](evidence/time-20.json) | scored | [A](evidence/trace-20.json) | 9,196.354 | 8,627.164 | 44.139 | 8,583.024 | 7288 | 0 | 0 | 7288 | 0 | 72 |
| [21](evidence/time-21.json) | scored | [B](evidence/trace-21.json) | 9,456.442 | 8,890.550 | 52.855 | 8,837.694 | 7288 | 24 | 24 | 7312 | 0 | 72 |
| [22](evidence/time-22.json) | scored | [A](evidence/trace-22.json) | 9,240.042 | 8,656.662 | 46.542 | 8,610.119 | 7312 | 0 | 0 | 7312 | 0 | 72 |
| [23](evidence/time-23.json) | scored | [A](evidence/trace-23.json) | 9,188.003 | 8,620.337 | 44.916 | 8,575.421 | 7312 | 0 | 0 | 7312 | 0 | 72 |
| [24](evidence/time-24.json) | scored | [B](evidence/trace-24.json) | 9,134.339 | 8,553.377 | 51.212 | 8,502.165 | 7312 | 24 | 24 | 7336 | 0 | 72 |
| [25](evidence/time-25.json) | scored | [A](evidence/trace-25.json) | 9,170.624 | 8,601.412 | 43.909 | 8,557.502 | 7336 | 0 | 0 | 7336 | 0 | 72 |
| [26](evidence/time-26.json) | scored | [A](evidence/trace-26.json) | 9,184.362 | 8,617.854 | 44.052 | 8,573.802 | 7336 | 0 | 0 | 7336 | 0 | 72 |
| [27](evidence/time-27.json) | scored | [A](evidence/trace-27.json) | 9,185.629 | 8,610.072 | 44.771 | 8,565.301 | 7336 | 0 | 0 | 7336 | 0 | 72 |
| [28](evidence/time-28.json) | scored | [B](evidence/trace-28.json) | 9,268.638 | 8,695.551 | 52.337 | 8,643.214 | 7336 | 24 | 24 | 7360 | 0 | 72 |
| [29](evidence/time-29.json) | scored | [A](evidence/trace-29.json) | 9,209.123 | 8,634.230 | 44.048 | 8,590.182 | 7360 | 0 | 0 | 7360 | 0 | 72 |
| [30](evidence/time-30.json) | scored | [A](evidence/trace-30.json) | 9,212.391 | 8,645.259 | 44.480 | 8,600.779 | 7360 | 0 | 0 | 7360 | 0 | 72 |
| [31](evidence/time-31.json) | scored | [B](evidence/trace-31.json) | 9,201.091 | 8,633.567 | 51.648 | 8,581.918 | 7360 | 24 | 24 | 7384 | 0 | 72 |
| [32](evidence/time-32.json) | scored | [A](evidence/trace-32.json) | 9,205.727 | 8,631.744 | 43.775 | 8,587.969 | 7384 | 0 | 0 | 7384 | 0 | 72 |
| [33](evidence/time-33.json) | scored | [A](evidence/trace-33.json) | 9,252.744 | 8,685.316 | 43.856 | 8,641.460 | 7384 | 0 | 0 | 7384 | 0 | 72 |
| [34](evidence/time-34.json) | bracket | [A](evidence/trace-34.json) | 9,202.921 | 8,634.773 | 45.786 | 8,588.987 | 7384 | 0 | 0 | 7384 | 0 | 0 |
| [35](evidence/time-35.json) | diagnostic | [A](evidence/trace-35.json) | 11,958.203 | 11,380.407 | 88.491 | 11,291.916 | 7384 | 24 | 24 | 7408 | 0 | 72 |
| [36](evidence/time-36.json) | diagnostic | [B](evidence/trace-36.json) | 12,943.799 | 12,211.284 | 66.539 | 12,144.745 | 7408 | 24 | 24 | 7432 | 60 | 72 |
| [37](evidence/time-37.json) | diagnostic | [B](evidence/trace-37.json) | 12,709.186 | 12,132.980 | 62.367 | 12,070.613 | 7432 | 0 | 0 | 7432 | 0 | 0 |
