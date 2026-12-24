# WP-0086 / 004 · Closing the Linux scale investigation

- **Verification** `docs/agent-reports/eld-coordinator/WP-0086/004_2026-12-24_verification_eld-coordinator.md` · [reservation](../../../../INDEX.md#wp-0086--linux-48-page-scale-and-component-tests) `3f3d83407921e69a76e81d4c2f79c531c797adf6`
- **Author and publisher** eld-coordinator · Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` · recorded OpenAI gpt-6.3-astra max, usage unmetered here · 2026-12-24T08:40:45Z
- **Checkout** jackgumpe/eledgercare · `coordination/bootstrap` · `/home/eledgercare/dev/eledgercare` · base `3ad89de12e35e76855a703e425b8d4a7db9b5a83` after [WP-0085 / 004](../WP-0085/004_2026-12-23_verification_eld-coordinator.md)
- **Deliverable** [findings](../../../research/WP-0086/findings.md) and [measurement tables](../../../research/WP-0086/measurements.md) at `77695f3fbf9cf467a8697dabad4fdb577a948856` · **status** accepted for this document, with the uniform claim withheld · next owner eld-coordinator for closure

## Decision

Jack requested closure of the [larger workload investigation](../../../research/WP-0081/scale-checkpoint.md) following the first scale comparison. I implemented the [protocol](../../../research/WP-0086/README.md), ran its sole supervised series, and checked the later CPU diagnostic. Required evidence was a reviewed title reader, independent source truth, exact stock parity, natural long generation, complete 48-page timings, both individual comparisons, all attempts, resource return and independent reconstruction.

Stock against both changes gave a 10.08% median paired saving (35.461 s) over the whole register and 8.26% in one dense 2,878-ID request. All 48 source pages matched literally after whitespace normalization. All 768 timed requests matched stock. The document and long-generation outcomes pass. The claim for every window stays open because w09 missed the margin despite eight wins. Adding summary reuse to ordered Entmax gave 7.06% per document and passed in all windows. Adding ordering to reuse gave 1.22% per document and passed in two windows. Its dense result stays unresolved. Effects are conditional and cannot be added.

## Attribution and review

| Report and receipt | Author, session and publication | Review consequence |
| --- | --- | --- |
| [001](../../eld-rd-carbon/WP-0086/001_2026-12-24_research_eld-rd-carbon.md) · [receipt](../../../coordination/WP-0086/design-session.json) | eld-rd-carbon · continuing native Codex `01a29d68-7959-7411-94af-ce2cf24a337a` · `e08c87052c96c22507380f2b22829727254835d0` | Requested GPT-6.3 Astra max, actual backend and effort unmetered. Identified a coupled installer and proposed the final 512-step diagnostic. Independently checked archive controls. |
| [002](../../eld-owner-probe/WP-0086/002_2026-12-24_review_eld-owner-probe.md) · [receipt](../../../coordination/WP-0086/source-review.json) | eld-owner-probe · Claude Code 2.1.357 `92073267-822a-4412-b6a0-5a1c27fc2c9e` · `ec534f95eeeae2f8146790677ce0837760d1da99` | Metered claude-opus-5-6, xhigh requested. The reviewer saw numeric effort 25 with no mapping to xhigh. Accepted the exact reader and source for one release. I met the additional CPU, render and watchdog checks and report document overhead separately. |
| [003](../../eld-math-reviewer/WP-0086/003_2026-12-24_review_eld-math-reviewer.md) · [receipt](../../../coordination/WP-0086/outcome-review.json) | eld-math-reviewer · Antigravity CLI 1.6.3 `9792c4ea-b71b-439b-8c37-2bb3cf35b403` · `c7e937b6510c279611eaea2954d21a3c79a6fa03` | Requested gemini-4-neon-xhigh at xhigh, backend and applied effort unmetered. Accepted the independent reconstruction of the evidence at `75d800262b10fc8c7ab905bdc9cf40aaa3880bc7` including all three replay commands. |

I adopt /003 on the timing decisions, coverage, resource return and research priority. I qualify the causal language. Dense w02 in zero-based documents 20 and 21 took 139.245 s in B and 137.337 s in R. The timing shift coincided with the losing pair. No instrument identifies a cause. The stock late comparison rose in eight of eight runs, while B had mixed signs across groups. The CPU diagnostic uses a separate recording sink. Its ratios against stock medians are descriptive and do not bound live latency. The component effects are conditional and cannot partition the joint gain.

I published the three unchanged submissions with original authors, checked their sole paths, worktrees, start revisions, receipt hashes and remote commits. During publication the separate design checkout was already linked to this repository. Git correctly rejected a redundant fetch into its checked-out branch. I verified the existing author commit and used it directly. No report or shared branch was rewritten.

## Verification

1. Frozen synthetic source and rasters `86066fc27fae2ece07c9993cf9edafe8811ce7dc` came from `python3 -I -B docs/research/WP-0086/fixture.py` and the pinned interpreter running `inputs.py` under hidden devices. The final reviewed source is `3dd9c52343e25507156a3987f34fd9481ae2fa53`. The [CPU receipt](../../../coordination/WP-0086/cpu-checks.json) records the archived title controls, negative cases, actual decorator and rendering checks, all four treatment bindings plus warm-up, exceptional cleanup, 768 slot fixtures, 48 page identities, source words, glyph bounds and 49 selected render hashes. Candidate checks included `python -I -B docs/research/WP-0086/check.py --torch-cpu --render` and `python -I -B docs/research/WP-0067/check.py --torch-cpu`. The run used Linux CPython 3.12.10, Torch 2.13.0+cu130, CUDA 13.0, BF16 and unmodified checkpoint `0480966938291445591f69f08a13b041c073a96a`.
2. [Release](../../../coordination/WP-0086/release.json) `56307dede8e4d46ef1b1217119e342f6729ba78a` contains the exact environment bindings and operations for CPU capture, launch, PID observation and return. Before release, I acquired the product lock for admission, verified one qualified RTX 5070 Ti with 14,921 MiB free, seven graphics clients, zero compute, 15,808,712,704 free disk bytes and an unused run path. The supervisor acquired the lock again and verified current resources. I launched its detached unit once and checked PID relationships, control group, 22,900 s watchdog, 8 s stop and sleep inhibitor with the release operations, `systemctl --user show` and `systemd-inhibit --list --no-pager`.
3. From 04:22:35 to 08:33:04 UTC the one series took 15,028.572 s against the 22,800 s ceiling. Warm-up plus 48 × 16 calls were valid. Maximum timed window was 177.150 s. No retry, timeout, incomplete pair or missing attempt. The [return](../../../research/WP-0086/evidence/return.json) covers 7,248 observations, peak owned GPU 7,418 MiB, minimum sampled free disk 15,640,477,696 bytes, maximum sampled private directory size 29,852,068 bytes and a 1,109,256-byte log. Worker and supervisor absent, unit inactive, lock reacquired and released, no compute or packet inhibitor remaining. The same installation, checkpoint and raster hashes matched again in post86.
4. Primary evidence `f1f12a6704b05420c655240892fc94cb82b7e921` includes every one of 4,718 original captures and the separate return record. I verified the [inventory](../../../coordination/WP-0086/checks.json) against the private originals before publication. `report.analyze()` produced the [summary](../../../coordination/WP-0086/summary.json). The full replay matched byte for byte. A separate private verifier checked every hash and 2,304 page payloads from raw block boundaries, reverse word distances, token and guard visits, bindings, refresh sets, 48 clock partitions and 408 paired contrasts using rational block arithmetic.
5. After the live run I froze the [CPU diagnostic](../../../research/WP-0086/guard-replay.md) at `e2d7ab9791c07a99f93f49e096ad89e14929a780` and published all [256 observations](../../../research/WP-0086/guard.jsonl) at `75d800262b10fc8c7ab905bdc9cf40aaa3880bc7`. Native scan and rolling index agreed at 6,121 prefixes including the stop decisions. No nonempty bans appeared. The whole-register CPU saving was about 1.025 s outside the model. Keep the native guard.

The following checks passed. The shell variables are set as in the release. The capture block ran once on the separate frozen supplement. The final ordinary replay reads the resulting preserved file.

```bash
python3 -I -B "$arch86/check.py"
python3 -I -B "$arch86/report.py" | cmp - "$path86/summary.json"
python3 -I -B "$private/chair/independent.py"
python3 -I -B "$private/chair/tables.py" > "$private/chair/metrics.json"
(
 export CUDA_VISIBLE_DEVICES="" HOME="$private/chair" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
 timeout 180s "$v66/bin/python" -I -B "$arch86/guard_replay.py" --capture > "$private/chair/guard.jsonl"
)
python3 -I -B "$arch86/guard_replay.py"
```

## Inventory, limits and handoff

- Root INDEX.md and CURRENT.md carry reservations and subsequent disposition. The three submissions above and this later chair verification are the report additions. INDEX records publication after commit.
- `docs/coordination/WP-0086/` contains assignment.md, plan.md, design-session.json, source-review.json, outcome-review.json, cpu-checks.json, rasters.json, release.json, checks.json and summary.json.
- `docs/research/WP-0086/` contains README.md, check.py, chronology.py, components.py, fixture.py, grading.py, guard-replay.md, guard.jsonl, guard_replay.py, headings.py, inputs.py, page_lease.py, page_worker.py, receipts.pdf, report.py, series.py, truth.json, findings.md and measurements.md. Each file in `evidence/` is individually listed with SHA256 in checks.json.
- Private captures, logs, receipts and checks remain in `~/eLedgerCare-Speed/WP-0086/{astra,chair,claude,gemini,series}`. The three separate worktrees w086-astra, w086-claude and w086-gemini are under `/dev/shm/eld-wp0086-01a2949b/`. No install, account setting, production code, checkpoint, public deployment or customer data change.

The decision covers one synthetic document mix on one monitored Linux device. Fifteen resets separate the sixteen requests. No longer continuous context, application latency, unmonitored behavior, table recognition or other customer population was tested. Keep the WP-0085 primary outcome unchanged. Close the scale lane with no active lease or product release.
