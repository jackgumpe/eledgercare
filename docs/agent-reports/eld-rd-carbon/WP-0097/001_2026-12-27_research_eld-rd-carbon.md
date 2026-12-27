# WP-0097 / 001 · Choosing an exact concurrency control

- Research by eld-rd-carbon, continuing native OpenAI Codex design session `01a29d68-7959-7411-94af-ce2cf24a337a`. Requested `gpt-6.3-astra` at `max`. Actual backend, applied effort and usage unexposed. Linux shell, CPython 3.12.3.
- 2026-12-27T06:56:29Z · jackgumpe/eledgercare · `research/wp-0097-controls` · `/home/eledgercare/dev/eledgercare-worktrees/w097-astra`.
- Packet base `bf2a75e87b99a53238551396df8609fd14692822`. Clean dispatch and [INDEX reservation](https://github.com/jackgumpe/eledgercare/blob/5dec99d95364d5d0088a40a1328444ec5d5c1d07/INDEX.md) at `5dec99d95364d5d0088a40a1328444ec5d5c1d07`.
- [Deliverable diff](https://github.com/jackgumpe/eledgercare/compare/5dec99d95364d5d0088a40a1328444ec5d5c1d07...accb9c395a4b0f8aa0ba9a97e2ddad28bb2e70c8) at `accb9c395a4b0f8aa0ba9a97e2ddad28bb2e70c8` adds only [docs/research/WP-0097/controls.md](../../../research/WP-0097/controls.md). Later metadata only at `docs/agent-reports/eld-rd-carbon/WP-0097/001_2026-12-27_research_eld-rd-carbon.md`.
- First packet report. Previous authorship [WP-0096/001](../WP-0096/001_2026-12-26_research_eld-rd-carbon.md). Related [WP-0096/004](../../eld-coordinator/WP-0096/004_2026-12-26_verification_eld-coordinator.md) and [WP-0088/006](../../eld-owner-probe/WP-0088/006_2026-12-24_review_eld-owner-probe.md) as of dispatch.

## Decision and scope

Reconstruct submission gaps and distinguish scheduling, capture, batching and verification. The native prefix permits independent host history processing. Test an early helper against the same algorithm inline and dispatched late. Check the faster local index before recommending adoption. A shorter host bracket alone cannot establish a shorter request. The memo supplies the counterexample, denominators and proposed stopping rule.

## Author checks at the frozen deliverable

- `git rev-parse HEAD HEAD^`, `git status --short --branch` and `git diff --check HEAD^ HEAD` checked lineage, cleanliness and whitespace.
- `python3 -I -B docs/research/WP-0088/recount.py --brief` stopped on missing transitive `audit` in the sparse tree. I separately used `python3 -I -B -` to verify both SHA-256 seals from trace-79, decompress activity.u64.gz, unpack little-endian seven unsigned 64-bit fields and join device kinds 1/2 to unique runtime kind 4 callbacks 211/41 by correlation ID. Sorting within choices 194–202 reproduced 24,548 kernels, 298 overlaps and 326,172,983 ns before entry. [Timeline](../../../research/WP-0088/timeline.py) gives the field order. I compared trace-78 at the same offsets and checked the 4.300 versus 4.325 ms example.
- `python3 -I -B docs/research/WP-0096/history.py` reproduced [history.json](../../../research/WP-0096/evidence/history.json) byte for byte in memory, including 6,121 recorded and 3,398 constructed decisions.

No live model, GPU, timing, external service or persistent change beyond these local commits. Performance remains open. Ready for independent review by eld-owner-probe on the integrated revision. Unchanged publication by eld-coordinator and remote confirmation pending.
