# WP-0090 / 004 · Verification of dense first-use graph replay on Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0090/004_2026-12-25_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0090--linux-long-decode-and-first-use-router-replay) · verification · eld-coordinator · 2026-12-25T06:10:30Z
- OpenAI Codex, Ubuntu thread `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Model and effort were not separately metered this turn.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `2a618ad1b844f389e07663230d0dbe1110230a98` · assignment `4282c671d236581dbc8acf25546f65b03d500abb` · [deliverable](../../../research/WP-0090/findings.md) `2dc93f10b9d4beaffb4614e9c427b84582c9dcce`
- Previous [WP-0089 /004](../WP-0089/004_2026-12-25_verification_eld-coordinator.md) · related WP-0090 /001, /002 and /003 below
- Status accepted within the research bounds · next owner Jack for direction

## Decision

Does the previous router graph improvement survive live first-use costs and persist through a dense generation? I wrote the harness, supervised the single released run, verified the primary decision and prepared the findings. Separate reviewers assessed exact source before use and results after sealing.

The [plan](../../../coordination/WP-0090/plan.md) required clean entry, complete stock parity, successful comparisons across calls, a full valid series, resource compliance and a verified return. The [frozen rules](../../../research/WP-0090/README.md) required both faster elapsed and faster decode plus positive total saving to recover the cost, with early and late wins for persistence. All passed. Eight matched pairs saved 130.419759 s in aggregate, including setup and disposal on every replay. Median paired whole-request saving was 16.447 s or 11.58%. The signed early minus late change remained unresolved. The conclusion covers one 2,878-step synthetic request, one device and one loaded worker.

## Authorship and review

| Record | Author, revision and scope | Disposition |
| --- | --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0090/001_2026-12-25_research_eld-rd-carbon.md) `cfc12d33a7d543e369e633133d57fec3cf968dd9` | eld-rd-carbon, native Codex `01a29d68-7959-7411-94af-ce2cf24a337a`. Requested gpt-6.3-astra max. Backend, effort and usage unmetered. | Adopted live charging, diagnostic overwrite checks, matched rebuild positions, separate signed comparison and carryover inspection. |
| [Opus /002](../../eld-owner-probe/WP-0090/002_2026-12-25_review_eld-owner-probe.md) `b23cfc6bf382d1ae2918dc328c4816ff0168d232` | eld-owner-probe on `5178460e1d31d7d6cd37cad9522678163b933ada`. Claude Code 2.1.357 session `02e0d0ad-7f47-42ed-b12e-b8a7345f5cba`, metered claude-opus-5-6, requested xhigh, actual effort unexposed. | Accepted design and source without correction. The reviewer disclosed one extra read-only `git diff --stat` outside the command list. I verified a clean worktree. No extra run or changes resulted from it. |
| [Release](../../../coordination/WP-0090/release.json) `2762fcd8896cf315ae0dba126a7e777c86bcb547` | Chair, exact source, review, measured admission and single worker | 36 slots, 7,200 s suite and 420 s per call. No retry or wider graph. |
| [Evidence](../../../coordination/WP-0090/checks.json) `16ebfc07b6fc9f1639f0e81a3bf83e3e367d3c23` | Chair, all 224 sealed records with summary and device return | Input to independent review. |
| [Neon /003](../../eld-math-reviewer/WP-0090/003_2026-12-25_review_eld-math-reviewer.md) `90329a217f1b012e4758c64212733875bac81519` | eld-math-reviewer · Antigravity CLI 1.6.4 session `180d3a9f-0492-441c-9ffd-71aa70f55407`. Requested gemini-4-neon-xhigh at xhigh. Backend and effort unexposed. | Accepted the exact evidence. Rebuilt elapsed from all raw times, worked one trace pair and checked the other timing decisions against the summary. The direction of change remains unresolved. |

The initial Neon review wrapper exited 143 before returning output or a session ID. Its checkout was clean and the process had stopped. I retained that attempt's metadata and repeated only the offline review on the identical revision. The external CLI reviews were limited to this research assignment. No account or persistent settings changes. I published the three other authors' reports unchanged from their assigned worktrees, compared hashes and authorship, checked their remote branch tips and integrated them on coordination/bootstrap. The findings revision is on the remote. Publication of this report and its separate ledger receipt follow the deliverable.

## Change inventory

Recreate the full inventory with `git diff --name-status 2a618ad1b844f389e07663230d0dbe1110230a98 2dc93f10b9d4beaffb4614e9c427b84582c9dcce`.

| Changed area | Additions and purpose |
| --- | --- |
| docs/coordination/WP-0090 | assignment.md, plan.md, design-session.json, rasters.json, source-review.json, cpu-checks.json, release.json, checks.json, summary.json, outcome-review.json for authority, routing, input identity, acceptance and execution |
| docs/research/WP-0090 | README.md, check.py, experiment.py, replay.py, page_lease.py, page_worker.py, report.py for derivation, schedule, first-use binding, diagnostics, run and eligibility |
| [Archived observations](../../../research/WP-0090/evidence/) | All 224 paths and their hashes in checks.json. The original private process log is retained locally. |
| docs/research/WP-0090 | findings.md, measurements.md, reproduction.md and pairs.svg for conclusions, tables, supplementary checks and chart |
| Shared records | CURRENT.md, INDEX.md and the three exact report paths linked above. This /004 and subsequent closeout edits to the shared records are separate metadata. |

External changes are limited to the packet worktrees w090-astra, w090-claude and w090-gemini in /dev/shm/eld-wp0090-01a2949b, private files in ~/eLedgerCare-Speed/WP-0090, temporary service and lock ownership, CLI research reviews, and the four owned branches on origin. Original dispatches, scripts, caches, CPU checks, runtime and reports remain in the private area. No application code, customer input, checkpoint, installed dependencies, administrator settings or earlier records changed.

## Verification performed

| Command or operation | Observed outcome |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git diff --cached --check`, `git ls-remote origin refs/heads/coordination/bootstrap` | Clean owned branch and matching remote publications. Separate worktrees for each author. |
| `python3 -I -B docs/research/WP-0090/check.py` | CPython 3.12.3. Projection parity with WP-0089, transitions, restoration, windows, signed decisions, repeat veto, brief reader and lease checks passed. |
| [CPU checks](../../../coordination/WP-0090/cpu-checks.json), release operations.cpu_capture | CPython 3.12.10 with CUDA hidden. Optional Torch CPU, render and WP-0067 guard checks passed, including type, publication lifetime, signed zero and exceptional paths. Repeated installation, model, notices and raster checks after return using tag post90. All matched. |
| Release operations.unit and operations.observe_pids | Single user service `eld-wp0090-native-01.service` with 7,300 s watchdog, 8 s stop, control group and sleep inhibition. Verified worker, supervisor, device identity and sole lease. RTX 5070 Ti, 14,912 MiB free at admission, 14,907 MiB at opening. |
| [Terminal](../../../research/WP-0090/evidence/terminal.json), operations.return_check and [return receipt](../../../research/WP-0090/evidence/return.json) | 4,613.489 s on the monotonic clock, exit zero, 36/36 valid, no retry. 2,229 observations, peak sampled owned GPU 8,012 MiB. Free disk stayed above the packet's 10 GiB active minimum with 11 GiB required at admission. No deletion. Service inactive, observed processes absent, no remaining compute jobs, lock reacquired and returned. |
| `python3 -I -B docs/research/WP-0090/report.py --brief` and [second calculations](../../../research/WP-0090/reproduction.md) | All seals, 35 stock matches plus warm-up, 39,576 direct and 39,564 delayed query and key checks, capture and disposal placement and primary decisions verified. Both Bash blocks executed and matched the separate scripts. Exploratory prefix, per-page, memory and carryover results stay outside the primary rules. |
| `gdk-pixbuf-thumbnailer -s 1080 "$private/chair/pairs.svg" "$private/chair/preview.png"` | Rendered and inspected the summary figure. |

## Reconciliation

I agree with /003 on the primary outcomes. Three details in its unchanged text need precision. Each timed replay built one set of twelve graphs. The 130.420 seconds saved is the whole-request sum alone, with decode nested inside. The private log is 365,756 bytes (357.18 KiB), as sealed in the return receipt. The rounded 365.8 figure uses decimal kB.

I verified the six eager-after-replay transitions in /003 directly from the time records. Slots 9, 15, 25, 31 and 34 beat their immediate eager successor. Slot 18 did not. Five wins in this fixed sequence cannot rule out carryover. The final two pairs favored replay even during the late shift in both arms. Neon's estimate of eighty further requests to cross the reservation limit assumes exactly 58 MiB growth every time from the final observation. The measured series does not establish that premise.

## Remaining uncertainty

As /002 notes, the diagnostic graphs were captured on short inputs. Timed dense calls were checked against stock and for all visits, without a per-visit tensor readback. A failure inside the first capture before a graph is stored can leave the side stream and label set until worker exit. This path was not induced on hardware. The worker exits on failure and no such failure occurred.

Peak allocator reservations increased by 58 MiB on each of eight timed replay calls despite stable peak tensor allocation. I checked the [runtime counters](../../../../workers/local_ocr/local_ocr/worker.py#L164-L177), installed torch/cuda/memory.py and [PyTorch memory definitions](https://docs.pytorch.org/docs/stable/notes/cuda.html#memory-management). No proof of a leak, allocator mechanism or plateau. The next proposed comparison isolates stream reuse and includes dense-first checks. No further run, full 48-page campaign, cold-model timing, attention capture, topology, adaptive scheduling or production release. The GPU lease is closed.
