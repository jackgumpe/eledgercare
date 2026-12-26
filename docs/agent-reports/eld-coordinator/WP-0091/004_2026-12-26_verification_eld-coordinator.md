# WP-0091 / 004 · Verification of stream and graph lifetime on Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0091/004_2026-12-26_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0091--linux-graph-lifetime-and-allocator-growth) · verification · eld-coordinator · 2026-12-26T02:54:19Z
- OpenAI Codex, Ubuntu thread `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Backend and effort unmetered in this turn.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `15984bc9c444226edf8f6dee8cb8c3055d440dbd` · assignment `c9720268270c91c08e344fdf3951a49d9bc854a7` · [findings deliverable](../../../research/WP-0091/findings.md) `a683b5f7246d5fe6ae3cce03f1a81e5ef3ab397f`
- Previous [WP-0090 /004](../WP-0090/004_2026-12-25_verification_eld-coordinator.md) · related WP-0091 /001, /002 and /003 below
- Status accepted as a bounded research observation · next owner Jack for direction

## Question and disposition

Does the repeated 58 MiB increase require a new stream, a new graph set, or both? I authored the study code, supervised the run, checked the receipts and wrote the findings. The source and evidence reviews were separate. The [frozen design](../../../research/WP-0091/README.md) required matched work, measured handle recurrence, exact pool and byte accounting, flat controls, correct publication and history, a complete series and a verified device return.

All 138 slots passed. The 40 short replays in F added 2,048 MiB to reservation, compared with 994 MiB on one stream in S and 58 MiB on one retained set in P. The first observed use of a stream contributed 34 MiB. Each graph set contributed 24 MiB in twelve matching private pools. All 39 subsequent P calls had zero reservation delta including the final disposal. Keep the retained set as the research candidate for compatible serialized requests. The results do not establish throughput or capacity under pressure.

## Review and source pins

| Record | Assignment and inspection | Disposition |
| --- | --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0091/001_2026-12-26_research_eld-rd-carbon.md) `213a5622e77ad17346565866e6c79a5fb475682e` | eld-rd-carbon, continuing native Codex `01a29d68-7959-7411-94af-ce2cf24a337a`. Requested gpt-6.3-astra max, actual settings and usage unexposed. | Adopted the handle recurrence test, separate contributions from streams and captures, drained snapshots and dense-first checks. I used 46 calls per worker, with eager controls outside the uninterrupted 40 main requests. This omits a bypass test with graphs resident. |
| [Opus /002](../../eld-owner-probe/WP-0091/002_2026-12-26_review_eld-owner-probe.md) `3a5eed8c3ac7101c43ab467b168167d62818eb15` | eld-owner-probe inspected `ca962d9eb3293e688952b52c4ae0124b4c342772`. Claude Code 2.1.357 session `faf1fec5-be6f-468e-a5fc-747a50443cdc`, metered claude-opus-5-6, xhigh requested and effort unexposed. | Accepted the exact design and source. I verified the requested sampler interface in the pinned installation before release. |
| [Release](../../../coordination/WP-0091/release.json) `f6e0e4923a906631e086160b87527c5dd9477f63` | Chair, one exclusive lease covering all three workers | Each subsequent process required observed exit and zero compute. No overlap, retry or other model use. |
| [Evidence](../../../coordination/WP-0091/checks.json) `63ed78149d81387caa8f8f7eb4e5d544124f1388` | Chair, 988 records and primary summary | Exact evidence submitted for independent assessment. |
| [Neon /003](../../eld-math-reviewer/WP-0091/003_2026-12-26_review_eld-math-reviewer.md) `a1532c428a21c4723332c983ecc46da926548d42` | eld-math-reviewer · Antigravity CLI 1.6.4 session `cca0a4af-d9ce-4ea9-89c8-42277be06fe6`. Requested gemini-4-neon-xhigh at xhigh. Backend model and effort unexposed. | Accepted the sealed evidence. Independently reconstructed stream recurrence, the two byte contributions and final disposal. No correction requested. |

The independent returns were published unchanged under each author's name. I checked report hashes, branch tips and worktree identity and integrated the three reports on coordination/bootstrap. The deliverable revision was verified on origin. The /004 report publication and ledger receipts follow separately. No persistent changes to provider settings.

## Inventory and effects

Use `git diff --name-status 15984bc9c444226edf8f6dee8cb8c3055d440dbd a683b5f7246d5fe6ae3cce03f1a81e5ef3ab397f` to enumerate the complete deliverable.

| Area | Changed files |
| --- | --- |
| docs/coordination/WP-0091 | assignment.md, plan.md, design-session.json, rasters.json, source-review.json, cpu-checks.json, release.json, checks.json, summary.json and outcome-review.json for authority, inputs, operational commands, exact review and evidence pins |
| docs/research/WP-0091 | README.md, experiment.py, replay.py, allocator.py, page_lease.py, page_worker.py, report.py and check.py for protocol, binding, snapshots, serial supervisor, worker and offline verification |
| [Evidence](../../../research/WP-0091/evidence/) | Every file listed with SHA256 in checks.json. The original service log is private. The published allocator cells use local labels and contain no GPU addresses. |
| docs/research/WP-0091 | findings.md, measurements.md, allocator.svg, reproduction.md for interpretation, receipts, figure and secondary calculations |
| Routing and author metadata | CURRENT.md, INDEX.md and the three report paths linked above. This /004 and the closing ledger updates are separate following metadata. |

External resources comprise the owned worktrees w091-astra, w091-claude and w091-gemini under /dev/shm/eld-wp0091-01a2949b, four owned branches, the assigned provider calls, local private files under ~/eLedgerCare-Speed/WP-0091, the temporary service and the product GPU lock. Original checks, returns, log, caches, service observations and working scripts persist there. No product code, customer data, model files, installation, allocator configuration or CPU placement changed.

## Checks performed

| Command or operation | Result |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git ls-remote origin refs/heads/coordination/bootstrap`, `git diff --cached --check` | Started clean at the published base. Owned revisions verified during publication. |
| `python3 -I -B docs/research/WP-0091/check.py` | CPython 3.12.3. Passed schedule, projection source, lifecycle, exception restoration including first capture failure, recurrence and mixed effects, segment partition, reader and deadline fixtures. |
| [CPU receipt](../../../coordination/WP-0091/cpu-checks.json) · operations.cpu_capture and sampler_command | Pinned CPython 3.12.10, Torch 2.13.0+cu130 with CUDA hidden. Guard checks in WP-0067, real CPU tensor lifetime, signed zero and renderer checks passed. Confirmed memory_snapshot accepts include_traces=False and recorded installed source digests. CPU checks did not initialize CUDA. |
| Release operations.unit and operations.observe_pids | One transient user unit `eld-wp0091-native-01.service`, invocation `83fe3477a0c64dd9a13cc8d864586640`, sleep inhibition, 4,900 s watchdog, 8 s stop and control-group termination. RTX 5070 Ti with 14,880 MiB free, zero compute at admission. |
| [Terminal](../../../research/WP-0091/evidence/terminal.json), operations.return_check, [return](../../../research/WP-0091/evidence/return.json) | Exit zero in 1,736.392 s, 839 observations, largest sampled owned GPU use 9,562 MiB, peak sampled series size 11,075,297 bytes. Free disk remained above 10 GiB. The three workers, supervisor and unit leader were absent, the service was inactive and the lock was reacquired and returned with no compute jobs. Postflight tag post91 matched the installation, model, notices and rasters. |
| `python3 -I -B docs/research/WP-0091/report.py --brief` and [both supplementary calculations](../../../research/WP-0091/reproduction.md) | Verified stock records, timings, all captured file seals, references, current memory and controls. Each main set of 40 requests returned 100,800 projection pairs. The six diagnostic requests passed 111,168 direct pair checks and 111,132 rechecks. The supplementary Bash commands reproduced the separate script outputs. |
| `gdk-pixbuf-thumbnailer -s 1100 "$private/chair/allocator.svg" "$private/chair/preview.png"` | Rendered and inspected the reservation chart. |

I checked /003 against the direct measurements at slots 35 and 134. The statement about idle bytes at slot 35 concerns the additional side-stream and graph segments. Other allocations included the resident model. At slot 134, 33,622,016 allocated bytes disappeared across disposal while reservation did not change. The earlier extrapolation of 58 MiB per request would miss the change at native handle recurrence. I recommend a paired trial retaining one graph set through all sixteen requests in the 48-page synthetic register before expanding the graph boundary.

## Research boundaries

The installed stream pool header suggested the 32-handle recurrence. Actual labels verified it for these calls. [PyTorch memory documentation](https://docs.pytorch.org/docs/stable/notes/cuda.html#graph-memory-management) motivated distinguishing private reservations and object lifetime. All six diagnostic requests used sets separate from the primary 40 calls. The tracked objects were released on disposal, while unused capacity remained reserved. There is no guarantee of reclamation, permanent growth or stability on another workload. No throughput claim from three workers run in a fixed order. No deliberate memory pressure, cache flushing, concurrent inference, full 48-page document, wider capture, topology or adaptive policy trial. No subsequent lease or production release.
