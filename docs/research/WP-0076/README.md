# Does selection take longer than preparing the router inputs?

Keep the [full-refresh cache, score and masking invariant](../WP-0074/README.md#what-may-be-reused) at `2e8fb16c7afe6b18098795f01a5faf366394b68b`. The [WP-0075 replay](../WP-0075/proposal.md) showed that comparing selection with projection alone omitted setup and rotation. Including those on the same three-page sequence reduced the gap to 0.34 and 4.47 ms across 16 cache hits. Does the direction persist when the two stages receive the same number of timestamps?

The [Astra experimental design, WP-0076/001](../../agent-reports/eld-rd-carbon/WP-0076/001_2026-12-22_research_eld-rd-carbon.md) at `af8f6a4a49dff0374af9f53f2e0dd197345799a1` is part of this protocol. Adopt its Measurement and acceptance, Decision rule and limits, and arithmetic examples in full. It predicts no stable ordering. The [plan](../../coordination/WP-0076/plan.md) sets the single-run and resource bounds. Stop after that measurement.

## What a timestamp covers

In one resident worker run one excluded warm-up, the cutoff fixture and two excluded diagnostic calls. Use actual stock and WP-0071 decode under the [same parity routine](../WP-0074/comparison.py#L22-L93) and [request lifecycle](../WP-0074/reuse.py) as WP-0074. Layer by layer, check queries, append-only key history, completed summaries, presence flags, masked scores, page allowance, ordered choices, biases, validity and attention before casting. The active column stays masked. The independent allowance reconstruction must show real switches at steps 71 and 209. Require exact [prior stock output](../WP-0074/evidence/output-5.json) and live stock agreement throughout. The prior request includes a deliberately blank final page. Its OCR errors are retained. Raw intermediate tensors are transient.

All 18 timed requests start with empty tables and run the same calculations. Inspect the [clock](clocks.py), [schedule and rejection rules](series.py), [worker](page_worker.py) and [reconstruction](report.py). The ordinary witness stays active. The line 1177 event is after each token choice including stop. Set region events only for the 16 designated hits. Record all site timestamps and count untagged callbacks before returning DISABLE. Count each local on/off call, reject any unsampled dispatch and record installation, removal and switches. There are no monitoring restarts. The sampled interval includes the arming work after its opening edge. Disarming after the next edge contributes to whole-request time. No device drain is added at internal boundaries.

Each sampled layer contributes four B timestamps or eight C timestamps. B toggles three code objects. C toggles five. Disabled lines and Python work between endpoints can still differ. A carries only the common observer and token clock. Selection includes page eligibility up to entry into attention. Preparation includes positional setup, autocast entry, projection, normalization and rotation. Autocast exit and block scoring fall outside both. No result can identify the cost of an individual kernel, predict page savings or determine OCR accuracy.

## What would change the priority?

In each instrumented request sum selection minus preparation over all 192 visits. Units are integer nanoseconds before display. Positive means selection took longer. Compare the six B gaps with their own range first. The principal rule requires the smallest signed lead in all twelve B and C samples to exceed both gap ranges and the largest absolute paired gap change. Any sign reversal or equality fails. The old WP-0075 maximum total-shift screen remains a separate sensitivity result. A constant bias shared by B and C can still pass the new rule, as demonstrated in /001. No independence or confidence claim follows.

Report the individual timing differences and profiles, including all C-only weight versus projection gaps and their remainders. Require every guard and keep all attempts. A selection lead motivates looking at its components. A preparation lead motivates examining its components. A tie leaves the independent value of a one-sort contrast open. No performance treatment, repeat, cross-input claim or production change follows automatically.

## Reproduce offline

Run from the repository root with Python 3.12. The second command requires the completed evidence. It checks the inventory and reconstructs the summary. The chair may use `--torch-cpu` on check.py with CUDA hidden and the pinned WP-0066 environment to repeat 720 synthetic layer comparisons.

```sh
python3 -I -B docs/research/WP-0076/check.py
python3 -I -B docs/research/WP-0076/report.py
```
