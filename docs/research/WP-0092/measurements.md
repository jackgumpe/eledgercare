# Measurements across 48 pages

[Findings](findings.md) · [Chart](pairs.svg) · [Decision rule](README.md) · [Offline checks](reproduction.md) · [Full precision JSON](../../coordination/WP-0092/summary.json)

E is eager with summary reuse and ordered Entmax. P adds router replay. D is an excluded diagnostic. Times in seconds unless indicated. Differences are eager minus replay. Positive means time saved. In the separate eager repeat control the two eager documents take the same labels in the same order. Percentages divide by the eager time for each pair before taking the median. Decisions use the original nanoseconds.

## Eight document pairs

Each round contains four different passes over the same register. Document numbers below start at 1. Controls are shown in calculation order, minuend then subtrahend. EP puts eager first in time. PE puts replay first.

| Round | Order | E doc | P doc | E | P | Saved | Saved % | Control docs | Control Δ | Decode Δ | Pages 4–6 Δ | Other 15 Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | EP | 1 | 2 | 283.977 | 251.398 | 32.579 | 11.47% | 3 − 4 | 0.162 | 32.129 | 15.175 | 17.435 |
| 2 | PE | 6 | 5 | 282.359 | 251.283 | 31.077 | 11.01% | 8 − 7 | 0.212 | 30.954 | 14.638 | 16.443 |
| 3 | PE | 10 | 9 | 282.249 | 251.147 | 31.102 | 11.02% | 12 − 11 | 0.113 | 31.237 | 14.410 | 16.827 |
| 4 | EP | 15 | 16 | 282.036 | 251.702 | 30.333 | 10.76% | 13 − 14 | -0.680 | 30.396 | 14.328 | 15.863 |
| 5 | EP | 19 | 20 | 282.534 | 251.396 | 31.138 | 11.02% | 17 − 18 | 0.314 | 31.168 | 14.770 | 16.551 |
| 6 | PE | 24 | 23 | 299.377 | 253.268 | 46.108 | 15.40% | 22 − 21 | 0.045 | 45.575 | 24.707 | 21.343 |
| 7 | PE | 28 | 27 | 291.342 | 265.471 | 25.871 | 8.88% | 26 − 25 | 0.737 | 26.187 | 11.669 | 14.204 |
| 8 | EP | 29 | 30 | 289.796 | 258.041 | 31.754 | 10.96% | 31 − 32 | 1.189 | 31.809 | 15.236 | 16.539 |

## Prespecified decisions

The median columns describe eight individual pairs. The balanced column is the median of four opposite-order block means. Hurdle measures variation and order sensitivity. Floor is the largest block mean of absolute control differences. A reason in the last column means unresolved.

| Clock | Wins | Median Δ | Median % | Balanced | Hurdle | Floor | Veto | Net Δ | Result or failed checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Document | 8 | 31.120 | 11.01% | 31.273 | 3.693 | 0.963 | No | 259.962 | Faster |
| Summed decode | 8 | 31.203 | 11.46% | 31.179 | 3.399 | 1.039 | No | 259.456 | Faster |
| Pages 4–6 | 8 | 14.704 | 11.40% | 14.638 | 2.052 | 0.764 | No | 124.933 | Faster |
| Other 15 windows | 8 | 16.545 | 10.84% | 16.642 | 1.664 | 1.472 | No | 135.205 | Faster |

Each block puts one EP and one PE difference on equal footing. Order contrast is half their difference, EP minus PE.

| Rounds | Document mean | Order contrast | Control mean | Control absolute mean | Decode mean | Pages 4–6 mean | Other 15 mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–2 | 31.828 | 0.751 | 0.187 | 0.187 | 31.541 | 14.906 | 16.939 |
| 3–4 | 30.718 | -0.385 | -0.284 | 0.397 | 30.817 | 14.369 | 16.345 |
| 5–6 | 38.623 | -7.485 | 0.179 | 0.179 | 38.372 | 19.739 | 18.947 |
| 7–8 | 28.813 | 2.942 | 0.963 | 0.963 | 28.998 | 13.453 | 15.372 |

## Six percent threshold

Values below are seconds left after subtracting 6% of eager time from each saving. A pass requires the positive paired rule on that margin with the original repeat veto and floor.

| Clock | Positive margins | Balanced | Hurdle | Floor | Passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Document | 8 | 14.313 | 3.691 | 0.963 | Yes |
| Pages 4–6 | 8 | 6.887 | 2.036 | 0.764 | Yes |

## All sixteen requests

Each window is a dependent part of each document pair. Median E and P need not subtract to the median paired difference. The first window carries capture and the last carries disposal.

| Pages | IDs | Median E | Median P | Median Δ | Median % | Wins | Balanced | Hurdle | Floor | Result or failed checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–3 | 253 | 12.222 | 10.792 | 1.321 | 10.93% | 7 | 1.409 | 0.656 | 0.115 | Faster |
| 4–6 | 2878 | 129.511 | 114.545 | 14.704 | 11.40% | 8 | 14.638 | 2.052 | 0.764 | Faster |
| 7–9 | 209 | 9.854 | 8.749 | 1.057 | 10.71% | 8 | 1.067 | 0.123 | 0.069 | Faster |
| 10–12 | 209 | 9.844 | 8.759 | 1.068 | 10.86% | 8 | 1.076 | 0.132 | 0.093 | Faster |
| 13–15 | 210 | 9.963 | 8.869 | 1.039 | 10.53% | 8 | 1.052 | 0.105 | 0.314 | Faster |
| 16–18 | 209 | 9.851 | 8.788 | 1.049 | 10.62% | 8 | 1.091 | 0.084 | 0.193 | Faster |
| 19–21 | 209 | 9.836 | 8.805 | 1.035 | 10.45% | 8 | 1.048 | 0.108 | 0.101 | Faster |
| 22–24 | 209 | 9.844 | 8.765 | 1.052 | 10.72% | 8 | 1.105 | 0.111 | 0.256 | Faster |
| 25–27 | 210 | 9.926 | 8.797 | 1.120 | 11.11% | 8 | 1.105 | 0.080 | 0.086 | Faster |
| 28–30 | 209 | 9.917 | 8.787 | 1.062 | 10.72% | 8 | 1.096 | 0.122 | 0.036 | Faster |
| 31–33 | 209 | 9.966 | 8.762 | 1.032 | 10.56% | 8 | 1.067 | 0.142 | 0.191 | Faster |
| 34–36 | 209 | 9.872 | 8.785 | 1.075 | 10.94% | 8 | 1.089 | 0.316 | 0.193 | Faster |
| 37–39 | 211 | 10.050 | 8.872 | 1.078 | 10.73% | 8 | 1.133 | 0.159 | 0.146 | Faster |
| 40–42 | 209 | 9.846 | 8.752 | 1.110 | 11.26% | 8 | 1.103 | 0.067 | 0.131 | Faster |
| 43–45 | 209 | 9.907 | 8.777 | 1.084 | 10.89% | 8 | 1.063 | 0.084 | 0.148 | Faster |
| 46–48 | 253 | 12.104 | 10.783 | 1.266 | 10.44% | 8 | 1.285 | 0.080 | 0.110 | Faster |

## Sensitivity to local order

Compare each P with its nearest preceding E as an alternate reference. A positive following contrast means that the first eager run after replay was slower than the second. These contrasts reuse observations.

| P document | Paired E − P | Preceding E − P | Following E1 − E2 |
| --- | ---: | ---: | ---: |
| 2 | 32.579 | 32.579 | 0.162 |
| 5 | 31.077 | 31.173 | 0.081 |
| 9 | 31.102 | 31.344 | -0.409 |
| 16 | 30.333 | 30.333 | 0.314 |
| 20 | 31.138 | 31.138 | -0.045 |
| 23 | 46.108 | 29.803 | 2.554 |
| 27 | 25.871 | 32.089 | 1.546 |
| 30 | 31.754 | 31.754 | 1.189 |
| Total | 259.962 | 250.212 | 5.393 |

## Memory at acquisition and release

One MiB is 1,048,576 bytes. Δ compares exit with entry on the first request. Tagged Δ counts only graph pool reservations. Flat checks every subsequent request at entry and exit against the first exit. The final diagnostic set spans two documents. Object counts refer to the 72 tracked objects per set.

| Document | First slot | Windows | Entry MiB | Δ MiB | Tagged Δ MiB | Final MiB | Flat total | Flat tagged | Held until last | Released |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 17 | 16 | 7134 | 58 | 24 | 7192 | Yes | Yes | Yes | Yes |
| 5 | 65 | 16 | 7192 | 24 | 24 | 7216 | Yes | Yes | Yes | Yes |
| 9 | 129 | 16 | 7216 | 24 | 24 | 7240 | Yes | Yes | Yes | Yes |
| 16 | 241 | 16 | 7240 | 24 | 24 | 7264 | Yes | Yes | Yes | Yes |
| 20 | 305 | 16 | 7264 | 24 | 24 | 7288 | Yes | Yes | Yes | Yes |
| 23 | 353 | 16 | 7288 | 24 | 24 | 7312 | Yes | Yes | Yes | Yes |
| 27 | 417 | 16 | 7312 | 24 | 24 | 7336 | Yes | Yes | Yes | Yes |
| 30 | 465 | 16 | 7336 | 24 | 24 | 7360 | Yes | Yes | Yes | Yes |
| 33–34 | 513 | 32 | 7360 | 24 | 24 | 7384 | Yes | Yes | Yes | Yes |

Reservation changed in 0 of 384 measured eager calls and 0 of 543 inter-request gaps after warm-up. There were 0 request allocation retries.

## Every document and raw duration

Each document number links to the assembled output. Clock links to its raw timing. Other work is the total within windows outside decode. Gaps include verification and resets. Join extends from the last window stop to the document stop. Capture and disposal are subsets already included. D times include extra verification and are excluded from all speed results.

| Doc | Mode | Clock | Decode | Other work | Gaps | Join ms | Capture ms | Disposal ms | Peak reserve MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [1](evidence/document-0.json) | E | [283.977](evidence/duration-0.json) | 272.513 | 10.380 | 1.073 | 10.658 | 0.000 | 0.000 | 7134 |
| [2](evidence/document-1.json) | P | [251.398](evidence/duration-1.json) | 240.385 | 9.899 | 1.104 | 10.992 | 32.204 | 0.635 | 7192 |
| [3](evidence/document-2.json) | E | [282.618](evidence/duration-2.json) | 271.598 | 9.893 | 1.114 | 12.203 | 0.000 | 0.000 | 7192 |
| [4](evidence/document-3.json) | E | [282.456](evidence/duration-3.json) | 271.620 | 9.690 | 1.134 | 11.755 | 0.000 | 0.000 | 7192 |
| [5](evidence/document-4.json) | P | [251.283](evidence/duration-4.json) | 240.395 | 9.710 | 1.165 | 12.475 | 28.315 | 0.720 | 7216 |
| [6](evidence/document-5.json) | E | [282.359](evidence/duration-5.json) | 271.348 | 9.838 | 1.160 | 12.453 | 0.000 | 0.000 | 7216 |
| [7](evidence/document-6.json) | E | [282.278](evidence/duration-6.json) | 271.233 | 9.697 | 1.336 | 11.179 | 0.000 | 0.000 | 7216 |
| [8](evidence/document-7.json) | E | [282.490](evidence/duration-7.json) | 271.435 | 9.695 | 1.349 | 11.379 | 0.000 | 0.000 | 7216 |
| [9](evidence/document-8.json) | P | [251.147](evidence/duration-8.json) | 240.090 | 9.682 | 1.363 | 11.366 | 28.140 | 0.671 | 7240 |
| [10](evidence/document-9.json) | E | [282.249](evidence/duration-9.json) | 271.327 | 9.682 | 1.228 | 11.654 | 0.000 | 0.000 | 7240 |
| [11](evidence/document-10.json) | E | [282.658](evidence/duration-10.json) | 271.700 | 9.705 | 1.241 | 11.359 | 0.000 | 0.000 | 7240 |
| [12](evidence/document-11.json) | E | [282.771](evidence/duration-11.json) | 271.808 | 9.704 | 1.247 | 11.612 | 0.000 | 0.000 | 7240 |
| [13](evidence/document-12.json) | E | [282.280](evidence/duration-12.json) | 271.143 | 9.703 | 1.423 | 11.794 | 0.000 | 0.000 | 7240 |
| [14](evidence/document-13.json) | E | [282.961](evidence/duration-13.json) | 271.784 | 9.864 | 1.300 | 12.399 | 0.000 | 0.000 | 7240 |
| [15](evidence/document-14.json) | E | [282.036](evidence/duration-14.json) | 270.883 | 9.691 | 1.450 | 12.085 | 0.000 | 0.000 | 7240 |
| [16](evidence/document-15.json) | P | [251.702](evidence/duration-15.json) | 240.487 | 9.896 | 1.308 | 11.440 | 27.993 | 0.716 | 7264 |
| [17](evidence/document-16.json) | E | [282.812](evidence/duration-16.json) | 271.563 | 9.747 | 1.491 | 11.326 | 0.000 | 0.000 | 7264 |
| [18](evidence/document-17.json) | E | [282.499](evidence/duration-17.json) | 271.253 | 9.874 | 1.358 | 12.800 | 0.000 | 0.000 | 7264 |
| [19](evidence/document-18.json) | E | [282.534](evidence/duration-18.json) | 271.311 | 9.858 | 1.354 | 11.737 | 0.000 | 0.000 | 7264 |
| [20](evidence/document-19.json) | P | [251.396](evidence/duration-19.json) | 240.142 | 9.706 | 1.537 | 11.913 | 28.086 | 0.645 | 7288 |
| [21](evidence/document-20.json) | E | [283.026](evidence/duration-20.json) | 271.729 | 9.875 | 1.409 | 12.369 | 0.000 | 0.000 | 7288 |
| [22](evidence/document-21.json) | E | [283.071](evidence/duration-21.json) | 271.748 | 9.907 | 1.405 | 11.537 | 0.000 | 0.000 | 7288 |
| [23](evidence/document-22.json) | P | [253.268](evidence/duration-22.json) | 242.051 | 9.769 | 1.435 | 12.697 | 28.692 | 0.730 | 7312 |
| [24](evidence/document-23.json) | E | [299.377](evidence/duration-23.json) | 287.626 | 10.244 | 1.493 | 13.243 | 0.000 | 0.000 | 7312 |
| [25](evidence/document-24.json) | E | [296.823](evidence/duration-24.json) | 285.158 | 10.167 | 1.485 | 12.831 | 0.000 | 0.000 | 7312 |
| [26](evidence/document-25.json) | E | [297.560](evidence/duration-25.json) | 285.928 | 10.097 | 1.522 | 12.642 | 0.000 | 0.000 | 7312 |
| [27](evidence/document-26.json) | P | [265.471](evidence/duration-26.json) | 253.608 | 10.322 | 1.528 | 12.556 | 28.695 | 0.705 | 7336 |
| [28](evidence/document-27.json) | E | [291.342](evidence/duration-27.json) | 279.795 | 10.008 | 1.525 | 13.956 | 0.000 | 0.000 | 7336 |
| [29](evidence/document-28.json) | E | [289.796](evidence/duration-28.json) | 278.346 | 9.904 | 1.533 | 12.543 | 0.000 | 0.000 | 7336 |
| [30](evidence/document-29.json) | P | [258.041](evidence/duration-29.json) | 246.537 | 9.938 | 1.554 | 12.706 | 29.081 | 0.719 | 7360 |
| [31](evidence/document-30.json) | E | [290.383](evidence/duration-30.json) | 278.884 | 9.926 | 1.560 | 13.907 | 0.000 | 0.000 | 7360 |
| [32](evidence/document-31.json) | E | [289.194](evidence/duration-31.json) | 277.576 | 10.026 | 1.579 | 13.460 | 0.000 | 0.000 | 7360 |
| [33](evidence/document-32.json) | D | [309.224](evidence/duration-32.json) | 297.514 | 10.091 | 1.607 | 12.490 | 28.333 | 0.000 | 7384 |
| [34](evidence/document-33.json) | D | [316.003](evidence/duration-33.json) | 304.176 | 10.173 | 1.639 | 14.639 | 0.000 | 0.746 | 7384 |
