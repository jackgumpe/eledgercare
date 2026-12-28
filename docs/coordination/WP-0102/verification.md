# Offline verification for synchronization choices

The [comparison](../../research/WP-0102/README.md) carries the operative arguments and counterexamples. This record distinguishes the original Linux measurements from the CPU controls and illustrative schedules. Nothing here starts inference.

## Attribution and freezes

The starting revision was `d1929b2dded6cd6acc4e303424b4123cfc6bf819`. Exact reservations and roles were published at `679caf55e1c722152939e028c9bdfd5409f8c8e0`. Continuing native Codex sessions shared only the published inputs before returning. Requested settings below follow their prior dispatch records. The individual sessions did not expose separate provider metering of their actual backend or effort.

| Role | Continuing session or receipt | Scientific contribution | Published report |
| --- | --- | --- | --- |
| Native design, requested gpt-6.3-astra max | `01a2b856-7997-7780-a6d6-5dd786a8932a` | `32da58af2e583e9fd7c620e9b5e9e79ac11376b9` | `8a4286f07257565696fbb49e3b8cc433dac8e3c2` |
| Native systems, requested gpt-6.3-astra xhigh | `01a2b856-c062-7491-9335-de649ba3919d` | `599e7dd275ca1724c4bcb1dfac24bda2c3db4c99` | `a4d600e508e5fd3299fe8f0b15e5ba6ccf152ab6` |
| Native discovery, requested gpt-6.3-astra xhigh | `01a2b856-9cc9-7900-974f-5613909de3ee` | `77913126fcdea1ed030a00486c9d176eca9837e0` | `0a79a4a16ce159e04aa945da9ce12101cc0eabf2` |
| Fable, one bounded dissent | [Usage and author](attribution.json) | Report only at the assigned base | `1ce98bcd9d2874c826912f0435d51ff6be0d6b64` |
| Independent source review | [Receipt](runtime.json) | `2750bca20bc5854e74b9ded1ee2c46ba5e18f842` | `d4b3c26a5c91f86e8337ecc02427992e12a8ffbb` |
| Independent mathematics review | [Receipt](models.json) | `2750bca20bc5854e74b9ded1ee2c46ba5e18f842` | `be9bd13b69509738eca22c9d3be581e665174e4a` |

The chair verified every native author’s branch, clean status, parent, file scope and published object. Inline reports and provider receipts were bound by the returned byte digest. The evidence review is of the frozen comparison. Its separate human-readable [brief](../../research/WP-0102/brief.pdf) at `45e6e9b446c351bff4fc4ff43e8c2288facc3f2e` is the chair’s rendering.

## Offline operations

The first clock and queue checks ran on `dc58f350bc3943dbbdf32cb4955fa5fc5b4c88c4`. Routing examples followed on `1bdea8306bd81e97ee537f782afdfa64c425fce0`. The final mutation tests and [check output](checks.txt) came from `8637207dcadfd7e055e3ee4189523bc993de8363`. At `a045325a2cb9e4f5cbb31412cc5bad0efcb46876`, isolated Python could not resolve `from check import trial`. It failed with `ModuleNotFoundError` before any clocked sweep. The only change in `6686d948d71488aa7f477fd4691b9da9c5daf681` put the script’s own directory on its import path. The [recorded search times](lookup.json) are from that revision. The protocol phrase “mean absolute gap” is ambiguous. The [comparison](../../research/WP-0102/README.md) uses the signed difference of means in milliseconds because a faster pair offsets a slower one in total time. For transparency, the mean of the absolute pair differences is 1,034.968 ms on short versus 844.804 ms signed. The two definitions put the median lookup at 0.12% and 0.15% respectively. Both definitions give 13,111.974 ms and 0.56% on dense. The scale decision is unchanged.

Rechecked from the product root at `2750bca20bc5854e74b9ded1ee2c46ba5e18f842` with CPython 3.12.3.

```sh
set -eo pipefail
rd=docs/research/WP-0102
co=docs/coordination/WP-0102
python3 -I -B docs/research/WP-0101/recount.py | diff - docs/coordination/WP-0101/summary.json
python3 -I -B "$rd/check.py" | diff - "$co/checks.txt"
python3 -I -B "$rd/lookup.py"
```

Both diffs were empty. All original CPU guesses, abstentions and absolute match offsets agreed. In the chair’s independent repeat, median summed wall times were 1.267 and 73.493 ms versus 1.250 and 72.955 ms in the archived replay. Timings are fresh each invocation. The CPU lookups have no model or accelerator import. Constructed numerical evidence includes 75 small queue cases, three constructed limits, 144 small routing permutations plus a six-of-64 example and a lossy sum, and an integer storage challenge at all 25 redundant check sites. The [source](../../research/WP-0102/check.py) also checks each saved timed trial against its receipt and the pinned timing summary. These examples do not test GPU code.

## What the review changed

[Opus](../../agent-reports/eld-owner-probe/WP-0102/005_2026-12-28_review_eld-owner-probe.md) accepted the comparison, requested the clarification about choice synchronization and identified which sites serial injection fails to mimic. There is one entry read, twelve after the first attention row and twelve after the second. Only the middle group precedes the submission of the entire second attention path. The first routed expert count comes after both rows. A serial injection resembles the last group much more closely than the middle group. The 0.396 ms and 0.463 ms figures remain average **net savings required**, never predictions for individual sites.

The dispatch, provider JSON session field and returned report agree on `4a86e8f3-f57b-4dc7-91ba-b36a2f57a94c`, as recorded in [the receipt](runtime.json). The ID `f730afc6-eae8-4639-bfc6-e03dcbebd99d` is the local tool-output identifier mentioned in the report. It does not appear outside the report text in the provider response. It is not an independently verified session. The exact returned text and its hash match the published report.

Before proposing live work, retain the original fail-fast path when a write cannot be excluded. Require independent value snapshots at all 25 sites in untimed diagnostic calls and show the deliberately restored mutation is detected. Keep extra snapshots out of timing. Specify a resolvable effect before evaluating a live comparison. The previous dense predictive spread was 2.176 s, while the shifted-wait example saves only 0.663 s. The two short serial extremes differ by 1.945 s. Those observed ranges are warnings about small samples. They do not establish a noise distribution. A flat pilot or changes within repeat variation cannot establish zero cost.

[Neon](../../agent-reports/eld-math-reviewer/WP-0102/006_2026-12-28_review_eld-math-reviewer.md) accepted the ordered comparison and showed why the overlap bound in Fable’s memo cannot be used generally. The chair reproduced the counterexample. In 24 identical segments, let the host issue for 0.5 ms **before** 0.6 ms of device work can begin. Each of 25 reads adds 0.01 ms. With barriers the total is 24 × (0.5 + 0.6) + 0.25 = 26.65 ms. Without them, the device completion after segment $i$ is $F_i=\max(0.5i,F_{i-1})+0.6$ with $F_0=0$. Induction gives $F_i=0.5+0.6i$ for positive $i$, hence 14.90 ms and 11.75 ms saved. Each segment has longer device than host time, yet consecutive segments overlap. The contrary inference assumes different within-segment overlap. The Fable schedules illustrate possible costs. We do not use that bound or the retrospective suffix tally to rank interventions.

Neon also recommends separate per-window interpretation and a predeclared minimum fraction of the gap worth recovering. Combine this with Opus’s requirement for resolution against repeat variability. The screen in the original study is a sketch. It does not supply a sensitivity estimate. Do not infer a dense loss from a noisy short result or infer a practically useful gain from consistent tiny differences. Setting a numerical resolution, order balancing and repeat count belongs to a later experimental protocol. This packet sets no live threshold.

## Export and custody

The chair ran `python3 -I -B docs/coordination/WP-0102/brief.py` twice with the existing typst 0.14.9 Python package (Typst 0.14.2 engine). SHA-256 matched, `pdfinfo -url` reported three pinned links and both pages were inspected using `pdftoppm -png -r 88`. The Downloads copy was checked with `cmp`. The [inventory](inventory.txt) covers the entire change relative to the parent. The [manifest](SHA256SUMS) covers packet paths other than itself, excluding mutable shared routing. Use `sha256sum -c --quiet docs/coordination/WP-0102/SHA256SUMS` from the product root. No new dependency, production code, model change or GPU lease.
