# WP-0107 / 004: Source and runtime review of the isolated GPU series

- Report path: `docs/agent-reports/eld-owner-probe/WP-0107/004_2026-12-28_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: claude-opus-5-6 by session disclosure, xhigh requested, effective effort not exposed
- Environment: Claude Code CLI, session `bb66916f-3ddc-438c-91fd-c07a1645830e`
- Timestamp: 2026-12-28T10:00:56Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0107-runtime`
- Base and inspected revision: `4730d3fa9312444ff6875ccd1952cee53861c484`
- Independence: I reviewed WP-0105 and WP-0106 and wrote none of this code
- Status: accepted
- Publication: by eld-coordinator, receipt pending
- Next owner: eld-coordinator

## Disposition

**Accepted. I found no release blocker and require no source correction.** The chair may run this exact commit once, after its separate CPU and compiler checks pass on it.

## Findings

- **Addresses.** Four base-128 digits cover the largest address. Every column and output is tested, and the checksum fits int64.
- **Triples.** Outlier labels, recursive reconstruction and BF16 rounding are correct under the stated assumptions.
- **Crossed products.** All six contrasts match their names. Predictions use the native product on both down paths.
- **Copies.** One group writes each slot. Complemented destinations expose missing stores. Forced routes reach all 64 experts.
- **Lifetime.** Sources outlive their graphs, and staging is consumed in order on one stream.
- **Clocks.** Arms share fences and input copies. Adjacent passes reverse exactly.
- **Guards.** The shared lock, foreign-process check, 420-second slots, 12 GiB cap and no-retry rule are present.

## Limits to enforce in disposition

1. The address sweep uses 12 of 64 experts. Do not describe it as complete bank coverage.
2. Triples use one six-slot singleton route. The second placement moves 448 or 640 outputs, both multiples of 16, so each probe keeps its position within the grid tile. Pair predictions are extrapolations.
3. The code predicts whenever a tree survives, even if address or conversion controls fail. Withhold attribution for that shape.
4. A `depth` status is an abstention. From reading, a long forward fold would probably exceed Python's recursion limit. I did not execute that case.
5. Crossed counts are stored per round. Overlaps can be counted by round, not by output word.
6. Memory claims cover Torch allocations only. Driver memory for 24 launches is not attributed. Direct latency is measured while the bank remains resident.
7. Peak counters reset during the resource slot. Combine earlier peaks, every snapshot and later peaks.
8. Capture time includes three warm passes, and compilation on first use. Do not report it as graph construction alone.
9. A timed mismatch aborts the worker, although the plan says disqualify. This is stricter and safe. Make no timing claim if it happens.

## Verification

| Operation | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` | Expected commit, clean before and after |
| `python3 -I -B docs/research/WP-0107/triple107_test.py` | Passed, all six trees recovered, unknown and budget cases rejected |
| `python3 -I -B docs/research/WP-0105/fixtures_test.py` | 6 tests passed |

The routing files, plan and main sources were supplied in the dispatch. I separately opened the worker, supervisor, grid, gather, fixtures, WP-0106 decision and WP-0107 tests. I compared the worker's main loop and selected supervisor lines with WP-0105.

## Gaps

- I did not run the transport, address, arithmetic or `cpu.py` checks.
- `cpu.py` does not exercise the `Comparison` resource, audit or timing methods. Their first full execution will be on the GPU. A crash should end the series without retry.
- `docs/research/WP-0066` is absent from this checkout. I read its `audit.py` from the coordinator's checkout, without confirming that file's revision. Other inherited helpers were not inspected.
- No tool call was denied. I used no GPU, model data or external source and edited nothing.

## Handoff

The chair should bind the release to this commit and carry the nine limits into the disposition. Any source change needs another review. Acceptance does not cover serial integration or production use.