# WP-0091 / 001 · Does reservation follow distinct streams or repeated graph creation?

[WP-0090](../../../research/WP-0090/findings.md#what-needs-isolating-next) recorded peak reservation of 7,192 + 58k MiB after k timed captures across all 32 timed slots, ending at 7,656. Peak allocation stayed 7,310,486,528 bytes. The [runtime](../../../../workers/local_ocr/local_ocr/worker.py#L164-L177) samples inference peaks before [disposal](../../../research/WP-0090/replay.py#L83-L97). A 100 MiB peak can mask exit allocations rising from 20 to 28 MiB. **Measure synchronized current bytes and ownership across each disposal.**

## Hold workload fixed

Use three serial fresh workers under the [plan](../../../coordination/WP-0091/plan.md), confirming retirement before readmission. Each gets one stock warm-up, two short eager calls, 20 short replays, one eager, 20 replays, one eager, final release, one eager, then a separate dense-to-short diagnostic. That gives 3×48=144 calls. Keep eager on summary reuse and ordered Entmax. Never flush caches or alter allocator settings. Timing is descriptive.

- F creates a side stream and twelve graphs each request. S recaptures on one side stream. Both synchronize, reset graphs, drop buffers and synchronize again each time.
- P keeps one stream and twelve graphs. Eager calls bypass them without advancing counts. Compare P while resident and separately across final release. Each main replay series returns 40×210×12=100,800 projection pairs. P must reach 8,400 visits per layer, excluding setup launches.

## Measure what remains

Record current allocated, active and reserved bytes at drained entry, after inference with graphs present, immediately after disposal and after request scopes unwind. Retain per-call peaks and allocation retry deltas. Reconcile exit with next entry. Distinguish changes due to request state from those across graph release. Preserve ordinary stream restoration and producer-to-capture synchronization.

Aggregate allocator snapshots locally by native stream handle and pool label, matching private IDs to graph pool receipts when exposed. Count each block once. Reserved bytes should equal allocated block bytes plus pending frees plus inactive bytes. Cross-check active bytes against allocated plus pending. Split inactive bytes into wholly idle segments and holes in partly active segments. Record unmatched categories and reconciliation residuals. Missing pool identity leaves ownership open. Avoid serializing addresses or full snapshots.

Growth confined to idle ordinary segments on newly observed side streams supports stream caching. Growth in inactive graph pools after disposal supports retained capacity. Rising allocated bytes warrant checking surviving weak references to graph inputs and outputs after scope exit. Library workspaces could also be active. Neither inactive private segments nor flat peaks establish tensor lifetime.

## Falsify the simple model

Let T be cumulative synchronized exit minus entry reservation changes over replay calls, U distinct native capture handles observed within this worker and B graph sets built. Test T = hU + bB in MiB with fixed costs h per distinct handle and b per set. Allow P a separate constant offset while resident. F varies both until recurrence. S fixes U=1, P fixes U=B=1 after first use. Compare increments on new and repeated handles, recording first occurrence and predecessor. Creating another stream wrapper need not change the handle.

If F cycles through 32 handles in 40 requests, h=58 and b=0 predicts 1,856 MiB with zero on the final eight. Yet h=34 and b=24 fits the same eight historical rises assuming distinct handles. It predicts 2,048 MiB including another 192 on repeats, 24 per S recapture and flat resident P. Thus recurrence plus S can falsify the first explanation. Without recurrence the F plateau remains untested. Require zero changes over a named repeat interval for an exact plateau. If eager controls or intervening gaps also grow, leave attribution unresolved. Report departures and mixed effects. One worker per policy cannot establish long-run bounds.

## Verify reset

After main measurements in each worker capture a fresh bank on w02, reuse on w09, then dispose. Compare Q and K against eager bytes at all 37,056 visits per worker, rechecking 37,044 prior publications after overwrite including the transition. Require fresh histories, native prefill, complete witness and exact [stock](../../../research/WP-0090/experiment.py#L47-L73) IDs, stop, source text and parsing. Preserve failures and withhold qualification on mismatch, missing slots or guard breach.

## Record

- Research · eld-rd-carbon · 2026-12-26T01:48:02Z · ready-for-review. Continuing [OpenAI native Codex](../../../coordination/WP-0090/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Actual backend, effort and usage unexposed locally. Prior WP-0090 /001 author.
- jackgumpe/eledgercare · `research/wp-0091-design` · `/dev/shm/eld-wp0091-01a2949b/w091-astra`. Base `15984bc9c444226edf8f6dee8cb8c3055d440dbd`, clean dispatch `c9720268270c91c08e344fdf3951a49d9bc854a7` via `git status --short --branch` and `git rev-parse HEAD HEAD^`.
- CPython 3.12.3 · `python3 -I -B docs/research/WP-0090/report.py --brief` reproduced 36 valid slots. `python3 -I -B -` verified all 224 [sealed records](../../../coordination/WP-0090/checks.json) at `16ebfc07b6fc9f1639f0e81a3bf83e3e367d3c23`, peak sequence, counts and predictions. No device, model or external work.
- Sole [reserved](../../../../INDEX.md#wp-0091--linux-graph-lifetime-and-allocator-growth) addition `docs/agent-reports/eld-rd-carbon/WP-0091/001_2026-12-26_research_eld-rd-carbon.md`. Unstaged. No commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
