# WP-0092 / 004 · Verification of persistent router replay on the 48-page register

- Report path `docs/agent-reports/eld-coordinator/WP-0092/004_2026-12-26_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0092--linux-persistent-replay-across-48-pages) · verification · eld-coordinator · 2026-12-26T06:02:40Z
- OpenAI Codex, Ubuntu session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Independent backend and effort metering unavailable in this turn.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `2577483ee08cc34e33e057444b18b72a67c825f3` · [assignment](../../../coordination/WP-0092/assignment.md) `d30770bd33920b88ca344468a1bc5a787476c1b8` · [findings](../../../research/WP-0092/findings.md) `2c9b90e0adabf53983f652d920bc079dceddbcbe`
- Previous [WP-0091 /004](../WP-0091/004_2026-12-26_verification_eld-coordinator.md) · related WP-0092 /001, /002 and /003 below
- Status accepted as a bounded Linux research observation · next owner Jack for direction

## Question and disposition

Does the gain on three dense pages survive the complete register, including changes of input, fifteen history resets, graph creation and disposal, inter-request work and the final join? I authored the [study harness and frozen protocol](../../../research/WP-0092/README.md), supervised the run and checked the records. Independent reviewers assessed the design, source and evidence. The conditions required a complete eligible series with a verified return, exact outputs and diagnostics, faster documents and summed decode, positive total and preceding-eager savings and stable reservations during reuse.

All 545 slots passed. Replay saved a median 31.120 s (11.01%) across eight document pairs, with 259.962 s saved in total. Both the 48-page and dense-only comparisons cleared the additional 6% test. The other 45 pages alone saved a median 16.545 s in summed request clocks. All sixteen positions qualified, with one losing instance among 128 paired positions. Retain the graphs for compatible serialized research work. No product or scheduling change.

## Review and source pins

| Record | Assignment and inspection | Disposition |
| --- | --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0092/001_2026-12-26_research_eld-rd-carbon.md) `527b5f5d43b5519cc029450c3698037f7df83012` | eld-rd-carbon, continuing native Codex `01a29d68-7959-7411-94af-ce2cf24a337a`, requested gpt-6.3-astra max. Actual settings and usage unexposed. | Adopted the balanced pairs, eager repeats, 6% check, alternate reference, retained-memory and two-pass diagnostics. Astra reconciled the third round with the proposed positions before publication. |
| [Opus /002](../../eld-owner-probe/WP-0092/002_2026-12-26_review_eld-owner-probe.md) `e8870b88dd6006ac8c690da462a6dc63fc994d6c` | eld-owner-probe inspected `f58668d01a113a5b343229718a8cdcb27087ecb2`. Claude Code 2.1.357 session `d04f9709-686e-41d3-ab2f-811287199093`, metered claude-opus-5-6, xhigh requested and actual effort unexposed. | Accepted the frozen design and runtime source. The chair performed CPU tensor and renderer checks, reported the first pair and verified both memory predictions and all sixteen directions separately. |
| [Release](../../../coordination/WP-0092/release.json) `65e0f5dd78b17bbf44d45913a48634b8b1e55112` | Chair, one supervised worker and one exclusive lease. | Release verified against the source, CPU receipt, exact reviewer submission and sole admission. No rerun. |
| [Evidence](../../../coordination/WP-0092/checks.json) `b10a5e8260051c52ff26689c140989e2970e6884` | Chair, 3,893 records and [primary summary](../../../coordination/WP-0092/summary.json). | Sealed before outcome review. |
| [Neon /003](../../eld-math-reviewer/WP-0092/003_2026-12-26_review_eld-math-reviewer.md) `8c71f009fc58d3dec03e955baca4522513b4427a` | eld-math-reviewer, Antigravity CLI 1.6.4 session `e034b3f4-87bb-418e-809f-8fb9575e321d`, requested gemini-4-neon-xhigh at xhigh. Actual backend and effort unexposed. | Accepted the combined result and reconstructed the first pair from raw clocks. I confirmed the two requested manual details, all 16 individual decisions and the 226 and 250 MiB increases. |

The Opus dispatch and the top-level CLI return field `session_id` agree. The local directory ID `2012813c-8417-4889-8633-81583cb5069d` cited in /002 belonged to the automatically saved search output. I used the returned session for the [receipt](../../../coordination/WP-0092/source-review.json). The cause of the different directory name is unverified. The submitted bytes, hash and reviewer identity are unchanged.

I published the three submissions unchanged with their original author IDs. Each report was the sole path on its author commit and matched its recorded return. I verified remote tips and integrated them on coordination/bootstrap. The deliverable is verified on origin. This report and the closing ledger receipts follow separately.

## Inventory and effects

Use `git diff --name-status 2577483ee08cc34e33e057444b18b72a67c825f3 2c9b90e0adabf53983f652d920bc079dceddbcbe` for every path through the findings.

| Area | Changed files |
| --- | --- |
| docs/coordination/WP-0092 | assignment.md, plan.md, design-session.json, rasters.json, source-review.json, cpu-checks.json, release.json, checks.json, summary.json and outcome-review.json for routing, inputs, runtime, author and evidence receipts |
| docs/research/WP-0092 | README.md, experiment.py, page_lease.py, page_worker.py, report.py and check.py for the protocol, schedule, document and request checks, graph lifetimes, worker, supervisor and offline decision |
| [Evidence](../../../research/WP-0092/evidence/) | Every path enumerated by SHA256 in checks.json. Six records per slot, 544 traces, 34 assembled outputs, 34 durations and eleven worker or lifecycle records. The original log stays private. |
| docs/research/WP-0092 | findings.md, measurements.md, pairs.svg and reproduction.md for interpretation, complete tables, chart and supplemental calculations |
| Routing and reports | CURRENT.md and INDEX.md, plus the three immutable author paths linked above. This /004 and the final ledger receipts are metadata after the deliverable. |

The WP-0091 replay and allocator code and the WP-0086 references and grading remained unchanged. Effects outside Git comprise owned worktrees w092-astra, w092-claude and w092-gemini under /dev/shm/eld-wp0092-01a2949b, four owned branches, assigned provider calls, private files under ~/eLedgerCare-Speed/WP-0092, the temporary unit and sole GPU lock. The local checks, logs, caches, provider receipts and working scripts persist. No installation, checkpoint, provider configuration, host tuning, application, database, customer data or deployment change.

## Verification

| Command or operation | Result |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git ls-remote origin refs/heads/coordination/bootstrap`, `git diff --cached --check` | Began at the clean published base and verified owned revisions on publication. |
| `python3 -I -B docs/research/WP-0092/check.py` | CPython 3.12.3. Passed exceptional restoration, document linkage and clocks, threshold and control fixtures, bank continuity, cross-document counts, allocator and deadline checks. |
| [CPU receipt](../../../coordination/WP-0092/cpu-checks.json) including sampler_command and release operations.cpu_capture | Offline CPython 3.12.10, Torch 2.13.0+cu130, CUDA hidden. WP-0067 guard tests, real CPU publication lifetime, type, signed zero, warm-up and 48 raster checks passed. Confirmed the installed snapshot interface and source digests. |
| Release operations.unit and operations.observe_pids | RTX 5070 Ti with 14,796 MiB free and zero compute jobs on admission. Transient unit `eld-wp0092-native-01.service`, invocation `6e5443ba99474441acb82a000873b752`, sleep inhibition, 15,700 s watchdog, control group and 8 s stop. |
| [Terminal](../../../research/WP-0092/evidence/terminal.json), operations.return_check and [return](../../../research/WP-0092/evidence/return.json) | Exit zero in 9,549.172 s, 4,569 observations, maximum sampled owned use 7,740 MiB, maximum sampled series size 25,329,233 bytes and minimum sampled free disk 11,376,762,880 bytes. Unit inactive, observed processes gone, no compute jobs, file lock reacquired and returned. CPU post92 matched pre92 on installation, model, notices and all renders. |
| `python3 -I -B docs/research/WP-0092/report.py --brief` and [all supplementary calculations](../../../research/WP-0092/reproduction.md) | Rebuilt the decision including joins, paired clocks, controls, the two 6% checks and opposite-order contrasts. Confirmed 108 distinct graph pools, all 146,520 live query/key pairs and 146,508 delayed checks. Verified snapshot totals, references, gaps and memory predictions. Executed all four Bash blocks. |
| `gdk-pixbuf-thumbnailer -s 1100 "$private/chair/pairs.svg" "$private/chair/preview2.png"` | Rendered and inspected the paired chart against the [tables](../../../research/WP-0092/measurements.md). |

## Limits and handoff

One loaded worker repeatedly processed one synthetic register as sixteen three-page requests. The [first pair](../../../research/WP-0092/measurements.md#eight-document-pairs) saved 32.579 s. Excluding it descriptively leaves 31.102 s and 11.006% median reductions. Savings in rounds six and seven differed by 20.238 s. Comparing each P with its immediately preceding E still saved 250.212 s in total. No exclusions entered the primary result. The observations cannot identify a cause for the local variation. Exact byte comparisons at intermediate projections were confined to the two separate diagnostics.

The reviewer numbers documents and pairs from zero. Our tables start at one. I verified the raw first-pair components and the control margin reported by /003. The units in the 6% test warrant clarification. Dividing the scaled balanced margins of 1,431,342,328,169.5 and 688,698,591,507 by 100 and then by 10⁹ gives 14.313 and 6.887 seconds respectively. The first eager opening was 0.716 s slower than the median of the remaining 23 eager openings, consistent with the reviewer's approximate observation. The cause is unmeasured.

Torch reservation rose by 226 MiB through eight measured sets and by 250 MiB through the ninth diagnostic set. There was no net growth at the sampled boundaries during reuse. Unused pool storage remained reserved after graph retirement. No indefinite memory or latency guarantee. There was no cold startup comparison, deep single context, mixed corpus, memory pressure, concurrent service or wider graph test. I recommend isolating the main attention projections next with router replay held constant and all mutable position and cache operations outside the graph. No successor, CPU policy or production release.
