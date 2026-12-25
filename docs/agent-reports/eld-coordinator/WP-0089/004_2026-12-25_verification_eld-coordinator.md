# WP-0089 / 004 · Verification of native GPU graph replay

- Report path `docs/agent-reports/eld-coordinator/WP-0089/004_2026-12-25_verification_eld-coordinator.md`
- [Reservation](../../../../INDEX.md#wp-0089--linux-cuda-graph-replay-for-router-projections) · verification · eld-coordinator · 2026-12-25T03:46:50Z
- OpenAI Codex, Ubuntu session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, registered as gpt-6.3-astra max. Backend and effort were not independently metered in this turn.
- Repository jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- Base `56097eb2442dcec4d2858a9e3930498704737c8f` · assignment `d5a6d9012b4a407676cb2170d4dbbc8042ce5773` · deliverable [findings](../../../research/WP-0089/findings.md) `85fce9bc0e959e9d4b77b63c6f1bd2c5e79e9271`
- Previous [WP-0088 /004](../WP-0088/004_2026-12-24_verification_eld-coordinator.md) · related WP-0089 /001, /002, /005, /003 below
- Status accepted as a bounded research result · next owner Jack for research direction

## Question and disposition

Does a fixed projection graph shorten the full OCR request once publication costs, real history and synchronization are included? I authored the harness and performed its verification. Source review and outcome assessment came from separate reviewers. This report records the chair's disposition.

All 36 calls completed in a 436.804 s supervised series. One warm-up matched the historical control. Thirty-five calls matched the stock three-page record exactly, including all emitted IDs, parsed output and witness. Both isolated endpoints and both complete request endpoints passed. Within the eight ordinary versus graph pairs the median elapsed saving was 11.16%. The net saving was 9.155478 s after one setup and disposal. Charging the entire cost to each request still passed with a 10.85% median saving. Keep the graph as a Linux research candidate. The scientific conclusion is limited to this machine, resident worker, prepared inputs and repeated 210-step case. No production release.

## Revisions and review

| Evidence | Author and scope | Disposition |
| --- | --- | --- |
| [Astra /001](../../eld-rd-carbon/WP-0089/001_2026-12-25_research_eld-rd-carbon.md) `205638340bda7b6fddfa0ef39c7cdedfdde39d25` | eld-rd-carbon, continuing native Codex `01a29d68-7959-7411-94af-ce2cf24a337a`, gpt-6.3-astra max requested, actual usage and effort unexposed | Adopted the two endpoints, output lifetime check, live diagnostics and balanced pairs. |
| [Opus /002](../../eld-owner-probe/WP-0089/002_2026-12-25_review_eld-owner-probe.md) `e78399a14046fb454c9f25f8f88460db5411ad2e` | eld-owner-probe reviewed `81692851b7989d9ae6e9ab0736f522569aab0efb`, CLI session `431992a9-8d62-411b-bfeb-33530cb1f5e3` | Held before GPU use. I had carried over the preceding brief reader's decision lookup. It would fail only after local eligibility. |
| [Opus /005](../../eld-owner-probe/WP-0089/005_2026-12-25_review_eld-owner-probe.md) `84ff89f9d37cedbadbad3c53e4a58d79e24eebc9` | Fresh recheck `cb7240a8-bf16-45f9-8bff-16a055602011` on `735b947e0612ff4e6e2bf23e4df2323d465303b4` | Corrected only report.py and check.py. Moved the decision to the contrast and exercised both outcomes. Hold lifted. Both Claude Code 2.1.357 sessions metered claude-opus-5-6, xhigh requested, actual effort unexposed. |
| [Release](../../../coordination/WP-0089/release.json) `71769616a25cfb73661e61f6261f073b1c535c43` | Coordinator admission and exact service definition | One run. Worktree clean, no foreign compute, matching GPU identity, disk above bound. |
| [Evidence](../../../coordination/WP-0089/checks.json) `d6caed5d56067fbec13b97e061e976fd62c1a803` | Coordinator, 230 archived records and frozen primary decision | Reviewed independently on this revision. |
| [Neon /003](../../eld-math-reviewer/WP-0089/003_2026-12-25_review_eld-math-reviewer.md) `75cb03ac269e35d6a92bc6b04c93399db8526cca` | eld-math-reviewer · Antigravity CLI 1.6.4, `e7072e47-884a-4d04-9521-a8160067feff`, Gemini 4 Neon xhigh requested, backend and effort unmetered | Accepted on the evidence revision with no blockers. Reproduced both gates, paired arithmetic, overhead and return. Consider main attention projections after a longer-input check. |

Each report was returned on its own branch or inline from the assigned isolated checkout. I verified the recorded hashes against the reports' exact bytes, published unchanged with distinct authorship, verified the branch tips on origin and integrated. The CLI settings were scoped to the calls. No account or persistent provider settings changed.

## Inventory

All additions are relative to the two folders in this table except where identified. The exact inventory is reproducible with `git diff --name-status 56097eb2442dcec4d2858a9e3930498704737c8f 85fce9bc0e959e9d4b77b63c6f1bd2c5e79e9271`.

| Path | Content |
| --- | --- |
| docs/coordination/WP-0089 | assignment.md, plan.md, recheck.md, rasters.json, design-session.json, initial-review.json, source-review.json, cpu-checks.json, release.json, checks.json, summary.json, outcome-review.json |
| docs/research/WP-0089 | README.md, experiment.py, replay.py, page_worker.py, page_lease.py, report.py, check.py. The worker uses the scoped WP-0087 harness with new projection and eligibility controls. |
| [evidence directory](../../../research/WP-0089/evidence/) | Exact list and hashes of all 230 files in checks.json. Original private log retained locally. |
| [Findings](../../../research/WP-0089/findings.md) | findings.md, measurements.md, pairs.svg, reproduction.md. Secondary checks are outside the frozen decision. |
| Shared routing and author records | CURRENT.md, INDEX.md, and the four new reports linked above. This /004 and final ledger updates are separate subsequent metadata. |

Private resources under ~/eLedgerCare-Speed/WP-0089 hold service data, runtime caches, original reports, review metadata, preflight checks and working scripts. Worktrees w089-astra, w089-claude and w089-gemini under /dev/shm/eld-wp0089-01a2949b. No change to host scheduling, checkpoint, environment dependencies, application code, production data or earlier research. No customer inputs.

## Verification performed

| Command or recorded operation | Actual result |
| --- | --- |
| `git status -sb`, `git rev-parse HEAD`, `git ls-remote origin refs/heads/coordination/bootstrap`, `git diff --cached --check` | Clean base and verified owned publications. All worktrees on their own branches. |
| `python3 -I -B docs/research/WP-0089/check.py` | CPython 3.12.3. Passed offline checks, including regression after /002. |
| [CPU receipt](../../../coordination/WP-0089/cpu-checks.json) and release operations.cpu_capture | CPython 3.12.10 with CUDA hidden. Matched installation, checkpoint, notices and rasters before and after. Ran the WP-0067 guard tests and WP-0089 optional Torch CPU and render checks again at the corrected revision. Signed-zero change, stale publication, incompatible type, missing or wrong-layer dispatch and exceptional restoration tested with CPU fixtures. |
| Release operations.unit and operations.observe_pids | User unit `eld-wp0089-native-01.service`. Observed 1,900 s maximum, 8 s stop, control group, inhibitor, supervisor and worker. NVIDIA RTX 5070 Ti, 14,887 MiB free at initial check. One lock and one series. |
| [Terminal](../../../research/WP-0089/evidence/terminal.json) and release operations.return_check | Exit zero. All 36 planned slots valid, no retries. 211 samples. Peak sampled owned GPU 7,566 MiB. Worker group absent, service inactive, no remaining compute, lock reacquired and returned. [Receipt](../../../research/WP-0089/evidence/return.json). |
| `python3 -I -B docs/research/WP-0089/report.py --brief`, both [independent recalculations](../../../research/WP-0089/reproduction.md) | Verified all file seals, slot clocks, eligibility, comparisons, charge and net benefit. Recomputed group means for page offsets and cache refreshes. |
| `gdk-pixbuf-thumbnailer -s 940 "$private/chair/pairs.svg" "$private/chair/preview.png"` | Rendered and inspected the paired timing plot. |

The [PyTorch CUDA documentation](https://docs.pytorch.org/docs/stable/notes/cuda#cuda-graphs) informed stream and buffer lifetime checks. I inspected the installed graphs.py and verified its pinned digest before release. No external checkpoint, service deployment or installation. The service released the device on completion. Postflight used the same CPU capture with tag post89.

## Boundaries

No timing claim for unseen documents, a cold model, alternate hardware or longer generation. No claim to have recovered the previous trace's entire gap fraction. No graph around mutable state. No timing instrumentation inside the graph. No topology or adaptive policy trial. Further testing should distinguish shape reuse across different pages from success on a single repeated input. No active GPU lease or new run is created by this report.
