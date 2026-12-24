# WP-0087 / 004 · Verification of the Linux observer study

- **Verification** `docs/agent-reports/eld-coordinator/WP-0087/004_2026-12-24_verification_eld-coordinator.md` · [reservation](../../../../INDEX.md#wp-0087--linux-decode-timing-and-observer-cost) `3483bd13230ca7b43ccc055196036c80b19218bd`
- **Author and publisher** eld-coordinator · Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` · recorded OpenAI gpt-6.3-astra max, usage unmetered here · 2026-12-24T16:07:03Z
- **Checkout** jackgumpe/eledgercare · `coordination/bootstrap` · `/home/eledgercare/dev/eledgercare` · base `0214798c3fb50ead10b78a53bf38b1759d75c768` following [WP-0086 /004](../WP-0086/004_2026-12-24_verification_eld-coordinator.md)
- **Deliverable** [findings](../../../research/WP-0087/findings.md) and [timing appendix](../../../research/WP-0087/measurements.md) at `866e28f781ba55f78b89ce08764ff8ffccf814f4` · **status** accepted as a controlled measurement with attribution withheld · next owner eld-coordinator for ledger close

## Scope and disposition

Jack agreed to the [next native Linux investigation](../../../coordination/WP-0087/assignment.md) following the 48-page checkpoint. Hold the code and generated IDs fixed. Compare repeated full observation with optional input and choice clocks removed, lighter layer observation, and detailed on-host phase clocks. Characterize previous drift, quantify repeat variation and require observed cost differences and any proposed leading region to clear the [frozen rules](../../../research/WP-0087/README.md).

Keep full observation for comparisons. L was faster in 8/8 pairs and D slower in 8/8. Balanced changes of +212.0 and −318.0 ms both missed the identical-repeat floor of 347.5 ms. N changed direction with order. Attention preparation led in all eight D calls but the smallest gap was 126.9 ms against a required 719.8 ms. No individual region qualifies. The earlier 7.41% whole-document drift coincided with broad shifts in decode intervals. It remains unexplained. The additional position counts in the findings are descriptive chair arithmetic from the sealed clocks, outside the independent primary decision.

## Sources and independent checks

- [Astra /001](../../eld-rd-carbon/WP-0087/001_2026-12-24_research_eld-rd-carbon.md) `8c7948890be2a68ca888e7ab438a1be10e925906` · [native receipt](../../../coordination/WP-0087/design-session.json) · continuing session `01a29d68-7959-7411-94af-ce2cf24a337a`, requested gpt-6.3-astra max with backend and effort unmetered. I adopted the rotation, repeat requirement and minimum lead test before freezing source.
- [Opus /002](../../eld-owner-probe/WP-0087/002_2026-12-24_review_eld-owner-probe.md) `90ff033819b29173506793a825681992f2ae8512` · [source receipt](../../../coordination/WP-0087/source-review.json) · Claude Code 2.1.357, metered claude-opus-5-6, requested xhigh, session `7267fc02-30ec-4143-b60e-05093d6b4078`. Accepted source `6b809c83f58bbc13267c8c4bfbb30e53dd646f99` subject to admission. A separate synthetic check of the ordinary to detailed transition passed 16 times on the pinned interpreter. Both orders are reported because the detailed trace write could affect the next call.
- [Neon /003](../../eld-math-reviewer/WP-0087/003_2026-12-24_review_eld-math-reviewer.md) `bf49e44104592a93d499451eaa4f5ec839fdbad4` · [outcome receipt](../../../coordination/WP-0087/outcome-review.json) · Antigravity CLI 1.6.4, requested gemini-4-neon-xhigh at xhigh, session `3fc94708-58c4-417e-bf7d-173f17f70843`. Backend model was unmetered. The reviewer accepted the unresolved outcome at `5ce45d6445e99b609cb13931f2a41f3c36ddb1a7`. I added the requested callback-count sensitivity in the findings and distinguished round clock medians from the wider sample range. These data cannot exclude effects of monitoring under the older conditions.
- Effort on external routes was requested and unmetered. I preserved each submission byte for byte, checked authors and receipt hashes on the assigned branches and integrated the reviewed files. The three independent contributors owned no code in this harness. This report is author verification.

## Executed verification

1. I implemented the observations and offline replay at `7ab3a420a1e68299364a9e3b9a64f6dd9e39d455` and froze source, controls and protocol at `6b809c83f58bbc13267c8c4bfbb30e53dd646f99`. [CPU records](../../../coordination/WP-0087/cpu-checks.json) at `fb6df450f0a21d2451b14e4642ad773f0892804b` cover the negative fixtures, warm page and three raster hashes, real Torch decorators, the extra transition and prior clocks. Qualified Linux CPython 3.12.10, Torch 2.13.0+cu130, CUDA 13.0, BF16 checkpoint `0480966938291445591f69f08a13b041c073a96a`. The system CPython 3.12 offline checks and the pinned checks with GPU hidden passed.
2. [Release](../../../coordination/WP-0087/release.json) `acdbc8cd1a1b53edba8d809b77af733b000af7e8` records environment bindings, exact CPU capture, user unit, PID observation and resource return commands. Before release I checked remote tip, clean worktree, source, review, file lock, unused run path and device. One qualified RTX 5070 Ti had 14,821 MiB free, seven graphics clients and zero compute jobs. This series used a 13 GiB free disk floor plus 512 MiB admission headroom. I selected that floor for a 64 MiB run cap with 14,868,639,744 bytes free and preserved all existing files. The supervisor reacquired the lock, checked ownership, enforced 12 GiB Torch reserved, 600 s startup, 360 s per call and 1,800 s overall. I checked the control group, 1,900 s watchdog, 8 s stop and temporary sleep inhibitor via `systemctl --user show` and `systemd-inhibit --list --no-pager`.
3. The only run took 786.492 s from 15:46:09 to 15:59:16 UTC. All 69 starts completed, five warm-ups excluded and 64 calls analyzed. Longest measured endpoint 11.831 s. The 68 B calls reproduced all 14,280 emitted IDs and 204 page returns across repetitions of the same three pages. Each of the nine L calls omitted the declared six fields. No incomplete pair, missing return or retry. The [return receipt](../../../research/WP-0087/evidence/return.json) records 380 observations, peak owned GPU 7,418 MiB, minimum sampled free disk 14,856,957,952 bytes, peak sampled run size 15,404,280 bytes and log size 60,308 bytes. Worker and supervisor absent, unit inactive, file lock reacquired and released, zero compute and no packet sleep inhibitor left. Installed package, model, notice and raster checks matched again after return.
4. I compared the [422-file inventory](../../../coordination/WP-0087/checks.json) against every original capture and the separate return. [Primary summary](../../../coordination/WP-0087/summary.json) and evidence at `5ce45d6445e99b609cb13931f2a41f3c36ddb1a7` replayed byte for byte. A separate private chair checker imported no harness code. It rebuilt the physical order, output projection, clock gaps, all measured region totals, block arithmetic, repeat and leadership decisions and prior group medians. The findings show the exact additional position check.

The operations below use the release bindings and the chair's private directory. Preflight, launch and return used the operations embedded in the release. The second set here is CPU-only inside the captured environment.

```bash
python3 -I -B "$arch87/check.py"
python3 -I -B "$arch87/report.py" --brief
python3 -I -B "$arch87/report.py" | cmp - "$path87/summary.json"
python3 -I -B "$private/chair/independent.py"
python3 -I -B "$private/chair/tables.py" > "$private/chair/measurements.md"
(
 export CUDA_VISIBLE_DEVICES="" HOME="$private/chair/pre87" TMPDIR="$private/chair/pre87" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
 "$v66/bin/python" -I -B "$arch87/check.py" --torch-cpu --render
 "$v66/bin/python" -I -B "$private/chair/transition.py"
)
```

## Change inventory and handoff

- Added under `docs/research/WP-0087/` the protocol `README.md`, `study.py`, `regions.py`, `measure.py`, `page_worker.py`, `page_lease.py`, `report.py`, `check.py`, every `evidence/` file listed individually in [checks.json](../../../coordination/WP-0087/checks.json), `measurements.md` and `findings.md`.
- Added under `docs/coordination/WP-0087/` the files `assignment.md`, `plan.md`, `rasters.json`, `design-session.json`, `source-review.json`, `cpu-checks.json`, `release.json`, `checks.json`, `summary.json` and `outcome-review.json`. The three linked reports are the only contributor changes. This /004 file follows the deliverable. Updated `INDEX.md` and `CURRENT.md` for reservation and separate final receipts.
- External state includes the three linked review and design worktrees in `/dev/shm/eld-wp0087-01a2949b/`, private run, caches, review returns and chair checks in `~/eLedgerCare-Speed/WP-0087/` and owned branch publications. No package installation, CPU pinning, clock change, model training, deployment, customer data or application modification. Long-duration causal tests and live optimization remain outside this assignment. This study covers one synthetic window. The observed host spans can include waits and unequal instrumentation. No kernel or causal claim follows.

The remote contains the deliverable and integrated reviews. Record the separate /004 publication after push, close the packet and keep the GPU free. No successor is released.
