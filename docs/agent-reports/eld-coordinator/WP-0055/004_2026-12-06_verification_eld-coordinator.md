# Four warm reads of the same dense page

**WP-0055 closed. Exact output reproduced on four of four reads. Timing attribution unresolved.** Ordinary stock took 7.5769426 seconds longer on its second read than on its first. That change within stock exceeded both stock–observer differences. We can identify work the profiler saw in two decode steps. These four calls cannot establish how much that work costs ordinary stock or how much an optimization would save.

## The four assigned calls

A was native stock at ordinary depth and batch size one. B was the same call with a fresh, bounded Kineto observer. A single resident BF16 checkpoint processed the same exposed WP-0015 page in AB then BA order. The synchronized outer clock includes arming, disarming and trace export for B. The second clock starts at the first streamer callback and ends at generation return. No call timed out, exceeded its memory ceiling, failed, or required a retry.

| Order | Read | Synchronized outer (s) | First callback to return (s) | Returned IDs | Native finish |
| --- | --- | ---: | ---: | ---: | --- |
| AB | A1, stock | 42.6572364 | 42.0442260 | 363 | stop |
| AB | B1, observed | 47.8281878 | 46.5582636 | 363 | stop |
| BA | B2, observed | 54.1485662 | 52.6920741 | 363 | stop |
| BA | A2, stock | 50.2341790 | 49.4918371 | 363 | stop |

| Outer-clock comparison | Signed change (s) | Relative change | Predeclared decision |
| --- | ---: | ---: | --- |
| B1 − A1, over A1 | +5.1709514 | +12.1221% | Exceeds 5% |
| B2 − A2, over A2 | +3.9143872 | +7.7923% | Exceeds 5% |
| A2 − A1, over smaller A | +7.5769426 | +17.7624% | Exceeds 5% |
| B2 − B1, over smaller B | +6.3203784 | +13.2148% | Report only |

Both signed B–A differences were positive. The differences include ordinary variability and, for B, measurement activity. With one pair per order there is no estimate of within-order variance. All four calls stayed below 120 seconds and peaked at 7,480,541,184 reserved bytes (6.967 GiB against an 8 GiB ceiling). The single cold load took 54.5802281 s including verification (23.267 s inside the loader). The separate short-page warm-up returned 57 IDs in 28.4634067 s. The entire supervised suite took 281.437 s. [Paired clock arithmetic](../../../research/WP-0055/evidence/paired-gates.json) · [Original nanosecond marks and per-call records](../../../research/WP-0055/evidence/observations.json).

## What matched

All 363 returned IDs, in order, matched three archived dense-page records. Each call began with page token 128827, ended its published array with 16, and stopped at native EOS (1 is excluded from that array). The compact decimal JSON array hashes to `7be2ebd2e309b91dc7b9c286c3c8bafc0a9dbb1946bd67d5fc9544e60108ef15`. Raw text, prediction, single source-linked page, 279-token prompt and fallback path agreed. Raw text SHA-256 was `ea52e164991d88e6b6ec8baa335238acd6543a939e548bc5de48641e7a540680`. Preflight reproduced the 2,550 × 3,301 RGB raster. All four windows recorded 364 forwards, 364 calls each to the n-gram and page guards, and 363 streamer puts. These counters and public decisions support the observed parity. Per-token guard masks, selected expert or block identities and internal cursor values in ordinary A were unobserved. [Archived input and output bindings](../../../coordination/WP-0055/prerequisites.json) · [Full A1 ID array and page evidence](../../../research/WP-0055/evidence/01-A1/window-001.json).

The ordinary-user Windows runtime used CPython 3.12.10, PyTorch 2.13.0+cu130 and the RTX 5070 Ti with driver 621.01. The pre-run inert checks established actual host-launch/device-kernel correlation and successful teardown in two successive windows. Before A2 the profiler was inactive, both monitoring slots were free, and parameter storage and router state matched their stock entry witnesses. The original checkpoint revision was `0480966938291445591f69f08a13b041c073a96a`. All 19 model and notice objects matched their before-run hashes after the suite. [Source and admission](../../../coordination/WP-0055/admission.json) · [Backend and two-window qualification](../../../coordination/WP-0055/qualification.json).

## What the sampled trace resolves

Kineto/CUPTI recorded CPU issue, CUDA runtime calls and device events on a common timeline. Each B sampled singleton decode forwards 201 and 202, out of 363 decode steps. The table clips devices to the named host interval and takes the **union** of their time intervals. The displayed resolution is 0.001 ms. Whole-window host spans were 456.119 ms and 496.872 ms. Each contained 6,972 unique launch correlations for captured device work. The sampled process had no captured device interval in 439.266 ms and 469.938 ms of those spans. Desktop contexts, CPU issue, queues and profiler activity prevent assigning that remainder to ordinary-path starvation.

| B read | Decode step | Active length | Host span (ms) | Kernel union (ms) | Device union incl. copies (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| B1 | 201 | 480 | 233.684 | 8.358 | 8.461 |
| B1 | 202 | 481 | 222.436 | 8.271 | 8.393 |
| B2 | 201 | 480 | 268.992 | 8.613 | 8.715 |
| B2 | 202 | 481 | 227.880 | 18.099 | 18.219 |

The repeated work is real. Each two-step B window called the 2D rotary routine 48 times. Of 72 concatenations previously pooled under an enclosing scope, tensor shapes identify 24 index-history appends and 48 rotary half-vector concatenations. Of 120 attributed conversion/copy events, 48 widened full main K/V history from BF16 to FP32. Per sampled forward, index-history appends occupied 0.021–0.027 ms of captured device time, main K/V widening about 0.082 ms, BF16 cache update roughly 0.10–0.15 ms, and the 24 rotary calls about 0.39 ms. Device intervals under overlapping scopes cannot be added to infer critical-path savings. A had no corresponding per-position trace. [Shape-qualified counts and times](../../../research/WP-0055/evidence/source-attribution.json).

At length 480, the trace had zero index-padding and zero mask-padding operators. At 481, each B had 12 index-padding and 12 mask-padding operators, identifiable by input shapes. The dedicated `index_pad` label required by the independent checker was absent from both B traces. The shape evidence identifies the operations but leaves that coverage check unresolved. Block scoring combines padding, summary formation, reduction and query work. The trace cannot isolate reusable completed-block summaries. The author’s statement of complete tag coverage in /002 describes the configured observer tags. The independent checker tested a broader required label set. The coordinator accepts the descriptive counts and withholds both the timing attribution and any claim of negligible ordinary-path cost.

## Reconciliation of the two reports

The author withdrew an estimate formed by adding overlapping observer phases. The independent review estimated roughly 1.6 seconds of observer overhead using an inferred inflation of steps 201 and 202. A1 and A2 have whole-page averages but no per-position clock for either step. The counterfactual duration of those two steps is therefore unknown. Arming, stopping and export have recorded durations. Neither their sum with an inferred step penalty nor the paired B–A differences bound the causal overhead. The stronger interpretation in /003 is withheld.

Gemini also found a reporting defect. The original per-step `events_by_category` fields repeat whole-window totals. Within the clipped intervals, both B reads had 3,331 kernels and 132 copies at step 201, then 3,355 kernels and 154 copies at step 202. Two further copies fell outside the named interval. Gemini's integer-nanosecond replay and the original floating-timestamp calculation differed by up to 0.000030 ms for B1 and 0.000046 ms for B2 in whole-window timing. Both give the table above at its stated resolution. The marked increase at B2 step 202 included a 7.022 ms output-head matrix multiply. Its cause is unknown. The immutable original projections and the independent readout preserve these distinctions. [Per-step replay and rounding differences](../../../research/WP-0055/review/replay_results.json).

## Independent replay and custody

Gemini froze its independent checker at `532b87c65b35ed577d8b9b210190f55fae628ede` before receiving the harness. It admitted candidate `d6e80a9bb6b10d7e3c28ae65c96117d491c3357d` before the device release and subsequently replayed saved evidence `48f36fa763681f029bc1c3c2f08bb1ede9b558de`. After the replay program and results were on disk, the CLI exited 3 during a TLS interruption. The same reviewer conversation completed the written return. The chair reran the reviewer's unchanged standard-library entry point in a private CPU-only directory from the frozen public Git objects. The entire parsed result matched, including all five reasons for withholding attribution and the report-only B/B warning. [Pre-run independent review](../../eld-math-reviewer/WP-0055/001_2026-12-06_review_eld-math-reviewer.md) · [Independent final review](../../eld-math-reviewer/WP-0055/003_2026-12-06_review_eld-math-reviewer.md) · [Replay source](../../../research/WP-0055/review/replay_wp0055.py) · [Preserved replay result](../../../research/WP-0055/review/replay_results.json).

The independent check correctly reported 20/24 file hashes equal to the original native bytes. Every window, raw output, page and prediction file matched, including the warm-up. Four differently formatted observer/tag JSON files accounted for all four differences. The chair compared the retained native bytes directly to the Git blobs, found 24/24 equal parsed values, and reproduced each original digest with compact UTF-8 JSON in stored key order followed by LF. The original byte-comparison result remains in the review. The reviewer’s own result JSON also has a transport distinction. The Windows return used CRLF (199794 bytes, SHA-256 `9841d5a12133051e233218ac636beea4ce37901a49916257d85a00fdc6387184`), and the public Git blob uses LF (193855 bytes, SHA-256 `09efb8c931d5ea81adaf4f2c12a491d231cf13751a0592cc4bb2495450de9943`). Replacing CRLF with LF reproduces the Git bytes exactly. Public trace projections preserve events, dimensions and correlations within their stated coverage. [24-file byte comparison and reconstruction](../../../coordination/WP-0055/saved-file-comparison.json).

The three resource claims (backend, window qualification and suite) each have a recorded return. The suite lease returned at 03:12:23 UTC on 2026-12-06. Its 130 system-level samples recorded 1–31% utilization and a peak of 9,153 MiB used across the device. The start included 25 desktop contexts alongside the exclusive research allocation. At return, free memory was 14,755 MiB and the research process had exited. These samples do not measure per-kernel occupancy. [Exact supervised command and lease](../../../coordination/WP-0055/leases/suite-01.json) · [Return and census](../../../coordination/WP-0055/returns/suite-01.json).

## Decision for Jack

Measure **ordinary-stock warm-page repeatability first**, using the same page, resident runtime, output contract and synchronized endpoints with the profiler off. Preserve the ordering, complete raw output and ordinary resource context for every read. A stock baseline repeatable within the declared 5% bound would make a lower-perturbation paired trace worth considering. The ordinary results here do not reach that bound. This packet ends with exact output reproduced on one exposed page and mechanism selection unresolved. It yields no speedup estimate for the page, a 60-page packet, or a new document family.

## Publication record

- **Author and publisher** — eld-coordinator, existing Astra/xhigh session `01a20a53-eec1-72c1-864c-9f8be8f4aff5`. Verification /004 on `coordination/bootstrap`. Historical base `e329aaed3da8fa12c48d69738667bd0a326b39ab`. Next decision owner is Jack with eld-coordinator.
- **Harness and systems report** — eld-owner-probe, Claude Opus 5.5, high requested, session `14415f78-b0ca-41fd-9bb9-a1058309ed30`. Original harness `520eeaf9558d1f689eb6c30ae4a6cd514080be8f`. The chair authored the narrow pre-run corrections. Claude corrected its own unpublished interpretation of overhead and operation categories. [Author’s report /002](../../eld-owner-probe/WP-0055/002_2026-12-06_research_eld-owner-probe.md).
- **Independent reviewer** — eld-math-reviewer, Gemini 4 Neon, xhigh requested, session `9332267c-0e28-494d-9f19-1d4c96684bc3`. Model names were exposed by the provider clients. Neither client supplied independent backend-effort telemetry. [Provider returns and revisions](../../../coordination/WP-0055/peer-receipt.json).
- **Verification boundary** — the pre-run admission, release, return, saved evidence and post-run shape refinement remain separate immutable records. All OCR and device use ended with the recorded suite. The resumed review used saved records only. [Evidence freeze](../../../coordination/WP-0055/evidence-freeze.json) · [Scope and reservations](../../../../INDEX.md#wp-0055--four-warm-ordinary-stock-reads-on-the-exposed-dense-page).

Recorded 2026-12-06T04:26:12.288223+00:00 UTC. Integrated deliverable before /004: `2cafb1ff988816f58dbca7cbb5e836c6f3879b47`. The independent final review was published at `2b50ca1d6a169374c5871fd02d2a9dad6247fb95`.
