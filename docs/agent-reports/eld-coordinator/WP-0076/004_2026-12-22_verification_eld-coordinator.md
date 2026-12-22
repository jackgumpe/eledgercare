# WP-0076 / 004 · Linux timing verification and research team update

- **Report** `docs/agent-reports/eld-coordinator/WP-0076/004_2026-12-22_verification_eld-coordinator.md` · verification · [reserved here](../../../../INDEX.md#wp-0076--linux-router-timing-with-fewer-callbacks) at `c1768405c3802f4af91487f2489f55cc87e43378`
- **Author and publisher** eld-coordinator, Ubuntu Codex `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`, recorded OpenAI gpt-6.3-astra max · 2026-12-22T11:18:36Z
- **Repository** jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- **Base** `46afa6fd674fdb9e2beeaca4809e024e2d1ab7e2` · [prior verification](../WP-0075/009_2026-12-22_verification_eld-coordinator.md)
- **Frozen candidate** `b6e361d9f6f512924fe8073b77d20ec3b943fd29` · [one launch](../../../coordination/WP-0076/release.json) `f3851465a0a70f4dc51c2aeaeab9005562331a0c`
- **Evidence** `2d175a2c724aac0ad4ad08383ca0cf1ce798379d` · [findings](../../../research/WP-0076/findings.md) `373537315e5271acaaf01e55fcee7a718e40ed80`
- **Status** accepted diagnostic with unresolved ranking · next owner Jack

## Decision and role transfer

Jack authorized the 18-request diagnostic and asked that GPT-6.3 Astra max replace Carbon. I used the existing Linux research design role, preserving its historical ID and all prior reports. The [new native session](../../../coordination/WP-0076/design-session.json) was distinct from the coordinator and dispatched explicitly with model `gpt-6.3-astra` and effort `max`. The agent returned /001. It did not review its own design. The backend did not supply independent model or billing telemetry. No global provider changes or product role changes.

I authored and ran the diagnostic. I accepted the strict gap rule in [the submitted memo](../../eld-rd-carbon/WP-0076/001_2026-12-22_research_eld-rd-carbon.md) before seeing new measurements. It handles the WP-0075 objections about whole-sample drift, accounts separately for the effect of nested clocks and retains the original screen for sensitivity. [Opus /002](../../eld-owner-probe/WP-0076/002_2026-12-22_review_eld-owner-probe.md) accepted the frozen source for this one comparison. [Neon /003](../../eld-math-reviewer/WP-0076/003_2026-12-22_review_eld-math-reviewer.md) independently reproduced the evidence and accepted the unresolved outcome. I verified and published each unchanged report on its own branch. The receipts separate authorship, requested settings, sessions and exposed usage.

## Commands and checks

1. `python3 -I -B docs/research/WP-0076/check.py` passed on Python 3.12.3 and the pinned 3.12.10 environment. It exercised the actual clock registration and toggling on surrogate line events, the decision examples and failure cases. The [exact shell operations](../../../coordination/WP-0076/release.json) include the isolated installation inventory, model and PDF checks, `inputs.py` raster preparation and `--torch-cpu` tests with CUDA hidden. All 720 constructed layer comparisons and the cutoff fixture passed. Preflight and postflight matched the pinned files with `cmp`.
2. The chair verified the device and absence of compute users, obtained the exclusive lock through the supervisor and used one systemd user service with sleep inhibition. Its [117 observations](../../../research/WP-0076/evidence/observations.json) included the owned compute process. The directory and filesystem guards were 256 MiB and 15 GiB for this smaller series. The minimum recorded free space was 16,981,749,760 bytes. No old runs were removed. The [return check](../../../research/WP-0076/evidence/return.json) confirmed that the service was inactive, the worker and supervisor gone, no compute jobs remained and the lock could be reacquired and returned.
3. All 21 slots completed. The diagnostic pair matched at 2,520 layer visits. The timed population comprised 18 cached requests in six blocks, with every request retained. `python3 -I -B docs/research/WP-0076/report.py | cmp docs/coordination/WP-0076/summary.json -` passed. I also recomputed totals by summing all exit timestamps and subtracting all entry timestamps per label. The 12 outer gaps, six nested comparisons and both thresholds agreed. Neither the B-only, joint nor original sensitivity rule established a leader.
4. Review comparisons covered the actual metadata and `git ls-remote`, report SHA-256 digests, `git merge-base --is-ancestor` and publication parents. `git diff --check` covers chair changes. The closure commit records this report's subsequent publication.

## Change inventory

| Location | Changes |
| --- | --- |
| AGENTS.md, CURRENT.md, INDEX.md | Research model routing, reservation and later closure |
| docs/coordination/WP-0076/ | assignment.md, plan.md, rasters.json, design-session.json, source-review.json, release.json, checks.json, summary.json and outcome-review.json |
| docs/research/WP-0076/ | README.md, inputs.py, series.py, clocks.py, page_lease.py, page_worker.py, report.py, check.py and findings.md |
| docs/research/WP-0076/evidence/ | 133 new files named and hashed in [the full inventory](../../../coordination/WP-0076/checks.json) |
| docs/agent-reports/ | Only the four WP-0076 reports at the exact INDEX paths. This verification follows the evidence and findings. |
| Private | ~/eLedgerCare-Speed/WP-0076/ contains the assigned scratch, run and provider records. Three dedicated w076-* checkouts remain in /home/eledgercare/dev/eledgercare-worktrees. The one service and inhibitor ended. |

## Limits and handoff

This is one synthetic sequence on one device. Timings include monitoring and waits. Exact output parity cannot establish reading accuracy. Internal tensor checks were confined to the diagnostic pair. Untagged callbacks were counted per request. The value of bypassing the second sort remains untested on the GPU. Neon also flagged possible loss of the original error if early model loading fails during the verification path. Loading succeeded on this run. Review cleanup error handling before reusing that path. No change to the stored checkpoint, production worker, installed dependencies or OCR algorithm. No second launch or optimization release.
