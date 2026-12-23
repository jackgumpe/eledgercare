# WP-0081 / 001 · Does the six-ID saving repeat across page changes?

**Predict earlier completion and a positive decode contrast on pages 1–3 in one native call.** [WP-0080](../../../research/WP-0080/findings.md) won seven of eight materials-order pairs. The new prompt grows from 279 to 827 tokens while output falls from 222 to 210. Content, masks and the repetition window also change. Decide this workload separately. A pass cannot identify a context threshold.

## Preserve the contrast

Carry forward the [WP-0080 comparator and measurement rule](../../../research/WP-0080/README.md) at `c0289c565632998b6f4640795da7619a4cc2258d`, [WP-0079 schedule proof and counterexamples](../../../research/WP-0079/proposal.md#what-can-a-single-token-route-preserve) at `4a6f7a69a7344ce077a261c1c9fe7c9ad5517f26` and [qualification after review](../../../research/WP-0079/findings.md#what-would-a-miss-mean) at `4a8946b583c0ddfc208acafeddcee520badc745c`. Keep WP-0071 full refresh, ordered Entmax and matched wrappers. For one row, one expert rank and six distinct IDs in 0–63, each positive native count equals one. A scans all 64 counts. B reads the six IDs once after identical device packing and validates and sorts them on the host. Both visit experts in ascending ID order, restore gate slots and use identical arithmetic and shared work. A duplicate breaks the counting argument. Reject invalid visits.

**Bind 827 prompt rows and 210 steps explicitly.** [Schedule](../../../research/WP-0080/dispatch.py) and [probe](../../../research/WP-0080/probe.py) default to the earlier page. Require native multi-row prefill on all 12 attention layers and all 11 mixture layers. The first mixture pass per layer must bypass the single-row shortcut. Each arm has $11(1+210)=2{,}321$ mixture entries, including 2,310 decode schedules, 13,860 routed calls and 2,310 shared results during decode. In paired diagnostics compare gate IDs and weights, device permutation against host order, packed layouts, offsets, actual slices, expert identities, input and output bytes, inverse placement, combined and shared results. Require one logical schedule read per visit, 512 bytes for A or 48 for B, with no observed scalar reads. These counts exclude diagnostic snapshots and cannot price waits.

At zero-based emitted index $j$, position $p=827+j$ has $1+\lfloor p/32\rfloor$ columns. Compare all 2,520 attention visits including queries, append-only history, completed summaries, scores, masks, full ordered selection, thresholds, support, priors, validity, bias and pre-cast attention. Reconstruct the [page allowance](../../../research/WP-0077/inputs.py) independently from image blocks and emitted page markers, before distance filtering.

| Steps | Allowed blocks inclusive | First position | Most recent refresh at entry |
| --- | --- | ---: | ---: |
| 0–70 | 0–8 | 827 | 827 |
| 71–208 | 8–17 | 898 | 896 |
| 209 | 17–25 | 1,036 | 1,024 |

Rebuild at 827 and every multiple of 32 through 1,024, giving eight builds and 202 hits per layer. A mask refreshed only with summaries would miss both transitions. The last marker still triggers a forward leading to stop. Check 211 choices including stop, exact [stock bytes](../../../research/WP-0074/evidence/output-5.json), linked 300 dpi rasters, blank third page, native path, guard witness, reset and restoration on all 20 three-page calls.

## Decision and falsifier

Follow the [plan](../../../coordination/WP-0081/plan.md) once. Exclude stock A.pdf warm-up, fixtures, two diagnostics and one warm request per arm. Time AB, BA, BA, AB twice with common token clocks only. Include rendering through setup, validation, transfers, inference, restoration, durable output and final drain. For each pair record ns saving $d=A-B$, $100d/A$ and the exact additive differences before first choice, from first choice through stop and after stop.

For AB and BA savings $x,y$ per block use $q=(x+y)/2$, $r=(x-y)/2$ and midpoint median $m=\mathrm{median}(q)$. Require seven or eight strict wins, at most one nonwin per order, four positive block means and $m>2\max(\mathrm{median}|q-m|,\mathrm{median}|r|)$. Mirror signs for slowdown. Otherwise report unresolved. Constant $(10,8)$ ms passes at $9>2$. A zero median decode block saving still defeats the joint prediction. Positive decode corroborates direction only. A valid miss retains native dispatch and leaves causes and next priority open. Any missing attempt, mismatch, eligible fallback, timeout or safety failure stops without ranking or retry. Preserve every attempt. Stop after this comparison.

## After priority five, even if dropped

Plan separate, matched synthetic comparisons under [existing limits](../../../../workers/local_ocr/local_ocr/protocol.py). No larger run here.

- **Context.** Hold two text pages fixed and add a blank third page. Prompt length $5+274L$ for $L$ pages rises from 553 to 827 while the repetition window stays 1,024. Compare the common first-page output interval and full time separately. Check stock output lengths and content. The extra marker, rendering and changed generation budget remain confounders.
- **Sustained output and pixels.** At three pages and fixed raster dimensions, vary text density to target longer actual generations. Separately enlarge the canvas at fixed page count and text, checking emitted IDs and visual token count. A larger raster can raise rendering time with unchanged context. Report changes in output length rather than attributing them to raster cost.
- **Long document.** Time a repeated 30-page workload in ten three-page requests including resets. This measures sustained throughput with ten contexts. Continuous context beyond three pages needs separate qualification. Respect 6,000 pixels per axis and token, memory, disk and timeout limits. Compare unmodified stock with all retained changes and each single omission in balanced pairs. Require stock parity, full elapsed savings under the same block rule and report peak resources, failures, per-page and per-ID costs. A missed cell limits the claim. Conditional component effects need not add.

## Verification and custody

- Research · eld-rd-carbon · 2026-12-23T05:15:17Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0080/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0080 /001 design author, distinct from chair. No self-acceptance.
- jackgumpe/eledgercare · `research/wp-0081-design` · `/dev/shm/eld-wp0081-01a2949b/w081-astra`. Packet base `c0289c565632998b6f4640795da7619a4cc2258d`, clean inspected dispatch `ca9bfab81ca44c570700f6e471e1176a8a107374` per `git status --short --branch` and `git rev-parse HEAD`.
- CPython 3.12.3 · `python3 -I -B docs/research/WP-0080/check.py` passed and `python3 -I -B docs/research/WP-0080/report.py` matched the saved summary. `python3 -I -B docs/research/WP-0077/report.py` passed. `python3 -I -B -` checked all 18 historical three-page outputs, allowances and refresh positions, then WP-0080 contrast for pass, zero decode, equality and slowdown. No Torch, device or new timing.
- Sole [reserved](../../../../INDEX.md#wp-0081--linux-three-page-expert-dispatch-replication) addition `docs/agent-reports/eld-rd-carbon/WP-0081/001_2026-12-23_research_eld-rd-carbon.md`. No implementation, external effects, staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe checks frozen source and runtime, followed by eld-math-reviewer on evidence.
