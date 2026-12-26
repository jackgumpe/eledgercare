# WP-0093 / 004 · Verification of the incremental main attention replay comparison

- Report path `docs/agent-reports/eld-coordinator/WP-0093/004_2026-12-26_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0093--linux-main-attention-projection-replay) · verification · eld-coordinator · 2026-12-26T06:51:50Z
- OpenAI Codex, Ubuntu session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Backend and effort unmetered here.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `7bc69210b18d3ae37ef0f3d1391c6787e52b88fb` · [assignment](../../../coordination/WP-0093/assignment.md) `3cc49ec1a73732ace543ce769df4315933f74a9c` · [findings deliverable](../../../research/WP-0093/findings.md) `18934b3bc96199e0d90fee3de6c907609b38589a`
- Previous [WP-0092 /004](../WP-0092/004_2026-12-26_verification_eld-coordinator.md) · related WP-0093 /001, /002 and /003 below
- Status accepted as a bounded inconclusive timing result · next owner Jack for direction

## Objective and disposition

Does replaying the three main attention projections improve the retained Linux router path on pages 25–27? I wrote the [research harness and protocol](../../../research/WP-0093/README.md), supervised the one finite run, checked its receipts and wrote the findings. Independent source and outcome reviewers participated separately. A positive decision required all calls to pass, exact stock and diagnostic evidence, stable reservations during reuse, faster whole-request and decode timings, positive aggregate and preceding-control savings and a verified return.

**Withhold the main projection change.** All 38 slots passed, but only four of eight whole requests and four of eight decode clocks favored the new graphs. The median paired elapsed difference was −0.276 ms, where positive favors replay. The first step was slower by 7.039 ms at the median and lost in every pair. Neither the other 209 steps nor the arithmetic removal of measured acquisition and disposal yielded a direction. Keep the router path and current CPU policy.

## Review and revision map

| Source or report | Inspection | Disposition |
| --- | --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0093/001_2026-12-26_research_eld-rd-carbon.md) `80ea67328332ddb6b78ac00960fda7f135831fbc` | eld-rd-carbon, continuing native Codex `01a29d68-7959-7411-94af-ce2cf24a337a`, requested gpt-6.3-astra max. Actual backend, effort and usage unexposed. | Adopted the native A path, structural substitution check, page and cache invariants, paid first use and matched repeats. Moved diagnostics after measurement to avoid disturbing the timed allocator and queue. Two additional unscored calls bracket the measured router set. This increases the prediction from 274 to 298 MiB with a second router set. |
| [Opus /002](../../eld-owner-probe/WP-0093/002_2026-12-26_review_eld-owner-probe.md) `1c387cab268a395a84cd5272cfb77c1b5a602da5` | eld-owner-probe inspected `401e2f167aee9ecf529f8e5fbb4a9d5674220e93`. Claude Code 2.1.357 session `88a25fd4-aa8a-4d52-bf32-fd8cd304bc9a`, metered claude-opus-5-6, xhigh requested, effort unexposed. | Accepted without corrections. The chair ran the optional real CPU checks and a separate successful binding rehearsal with stand-ins after review, leaving the candidate unchanged. The installed model passed the live type, capture, cache and position guards. |
| [Release](../../../coordination/WP-0093/release.json) `ef86eceea3d3f13618b9ea0f03068e13a50837db` | Chair, one exclusive series on the qualified Linux GPU. | Release verified against the accepted candidate and frozen schedule. No retries. |
| [Evidence](../../../coordination/WP-0093/checks.json) `6509e3c71f08fd8db339d6a150794281281a60e6` | Chair, 276 records and [primary decision](../../../coordination/WP-0093/summary.json). | Archived identical to the private records and published before outcome review. |
| [Neon /003](../../eld-math-reviewer/WP-0093/003_2026-12-26_review_eld-math-reviewer.md) `2649d87cd9eb91aff93a2ac82aba12bed3734e94` | eld-math-reviewer, Antigravity CLI 1.6.4 session `b9178aa0-4591-477b-ba7c-0d35c4cf4332`, requested gemini-4-neon-xhigh at xhigh. Backend and effort unexposed. | Accepted the inconclusive timing result and decision to withhold the change. Reconstructed the first treatment and control pairs, all timing directions and storage. Recommended CPU affinity testing before broader capture. |

Each author return was published unchanged as the sole file of its commit, verified against the author's submission and integrated on coordination/bootstrap. During the first design integration a shell quoting error interrupted the publication wrapper after the author branch and local merge. I verified the merge, pushed it and completed the receipt before the source freeze. No duplicate report or model call. The findings revision is verified on origin. This /004 report and final ledger receipts follow separately.

## Inventory and effects

Use `git diff --name-status 7bc69210b18d3ae37ef0f3d1391c6787e52b88fb 18934b3bc96199e0d90fee3de6c907609b38589a` for every path through the findings deliverable.

| Scope | Additions and changes |
| --- | --- |
| docs/coordination/WP-0093 | assignment.md, plan.md, design-session.json, rasters.json, source-review.json, cpu-checks.json, release.json, checks.json, summary.json and outcome-review.json for authority, design, inputs, runtime, report receipts and evidence |
| docs/research/WP-0093 | README.md, attention.py, experiment.py, page_lease.py, page_worker.py, report.py and check.py for protocol, private graphs, transitions, serial supervision, worker, offline decision and tests |
| [Evidence](../../../research/WP-0093/evidence/) | Every file in checks.json. Six records per slot, 37 traces and eleven worker or lifecycle records. No GPU pointers. Original logs remain private. |
| docs/research/WP-0093 | findings.md, measurements.md, pairs.svg and reproduction.md for results, all clocks, chart and supplemental checks |
| Routing and reports | CURRENT.md and INDEX.md plus the three submissions linked above. This /004 and closing ledger updates follow the deliverable. |

External resources comprise the four owned branches, three worktrees w093-astra, w093-claude and w093-gemini under /dev/shm/eld-wp0093-01a2949b, provider sessions, transient service, sleep inhibition and product GPU lock. Logs, caches, original receipts and scripts persist privately under ~/eLedgerCare-Speed/WP-0093. The router and allocator source, model, installation, provider settings, product and CPU placement remain unchanged. Only synthetic inputs were used.

## Checks performed

| Command or operation | Observed result |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git ls-remote origin refs/heads/coordination/bootstrap`, `git diff --cached --check` | Clean published base. Verified owned remote revisions as published. |
| `python3 -I -B docs/research/WP-0093/check.py` | CPython 3.12.3. Passed syntax-tree reversal, binding and fault restoration, schedule, state, paired decision, negative records, pool accounting and deadline fixtures. |
| [CPU receipt](../../../coordination/WP-0093/cpu-checks.json), release operations.cpu_capture and sampler_command | Offline CPython 3.12.10 and Torch 2.13.0+cu130, CUDA hidden. Guard tests, signed zero, tensor publication lifetime, all 210 native page transitions, warm raster and pages 25–27 passed. No CUDA initialization. |
| `python3 -I -B "$private/chair/success.py"` | External CPU-only stand-ins exercised the 37 non-warm binding scopes, all 108 main graph lifetimes and the 60-to-zero tracked object transition. No inference. |
| Release operations.unit and operations.observe_pids | One RTX 5070 Ti, 14,988 MiB free and no compute jobs on admission. Unit `eld-wp0093-native-01.service` invocation `6adf84f6c63d4c5e9a5768cb04e27d86`, 1,900 s watchdog, 8 s stop, control-group scope. The short series used a 64 MiB run cap and 128 MiB admission headroom above the 10 GiB disk floor. |
| [Terminal](../../../research/WP-0093/evidence/terminal.json), operations.return_check and [return](../../../research/WP-0093/evidence/return.json) | Exit zero in 384.795 s. 186 observations, maximum sampled owned GPU use 7,790 MiB, maximum sampled series size 2,943,030 bytes and minimum sampled free disk 11,279,372,288 bytes. Unit inactive, observed processes gone, no compute jobs, lock reacquired and returned. CPU post93 matched pre93 on installation, model, notices and all rasters. |
| `python3 -I -B docs/research/WP-0093/report.py --brief` and [all five offline Bash blocks](../../../research/WP-0093/reproduction.md) | Verified seals, output, timing and decision using the primary reader and separate raw arithmetic. Checked request order, coordinate sequence, 132 pools, both graph lifetimes, diagnostics, controls and timing variation. |
| `gdk-pixbuf-thumbnailer -s 1100 "$private/chair/pairs.svg" "$private/chair/preview2.png"` | Rendered and inspected the [chart](../../../research/WP-0093/pairs.svg) against the [tables](../../../research/WP-0093/measurements.md). |

## Limits and next owner

The 5,040 direct and 5,028 delayed triple comparisons and 7,560 position and append checks belong to the three excluded diagnostics. Intermediate values in the timed path rely on the reviewed operations and end-to-end evidence. The 298 MiB increase included 216 MiB across nine main sets. The single reuse showed no reservation change. Long-term stability and resident-set speed remain open.

A large post-stop variation affected one apparent win. A different pair lost across many later intervals. Neither the timings nor sparse process observations can isolate a cause. No filtering, additional runs, wider graph, host tuning or production change. I recommend separately comparing native and replayed projections including publication on the same saved inputs before spending another full-document run on this boundary. I also support testing CPU affinity before widening capture. [Prior placement evidence](../../../research/WP-0088/findings.md#what-happened-when-the-cpu-mask-changed) warrants comparing all six physical cores with the default policy because a single pin coincided with worse timing variation. The next decision belongs to Jack.
