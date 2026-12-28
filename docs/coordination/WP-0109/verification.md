# Verification of the five projection schedules

[Research findings](../../research/WP-0109/findings.md) · [Two-page brief](../../research/WP-0109/brief.pdf) · [Interactive evidence](../../research/WP-0109/explorer.html) · [Protocol](plan.md) · [Assignment](assignment.md)

All five schedules matched the seven BF16 stages in 17,495 replays of 2,086 rounds. The 275 selected historical failures matched both alone and in combination. Adding up to the custom gate cut median time per routed round 13.8–20.5% against gate alone and 24.1–28.4% against packed, winning all ten passes per changing population and clearing the stricter range criterion. Up alone and gate alone remain unresolved against each other. Only dense pairs showed a consistently larger saving from up after the gate substitution across the four changing populations. Direct retained its roughly 420 MiB isolated allocation advantage. Two synthetic windows and a single routed layer on a single device cannot establish a whole-decoder gain.

## Frozen inputs and authors

Work began on jackgumpe/eledgercare at `1cbc70f53609c76d4f98c988e8a194c13bdc648a`. The coordinator published the [assignment](assignment.md) and six reservations at `884cbfb762e964ea3fc8421e624cf98a1e590853`. Each author worked on a separate branch. The chair published each submission unchanged.

| Owner | Deliverable or reviewed revision | Report publication |
| --- | --- | --- |
| /001 eld-rd-carbon | `271adbe176de7532745448da1f288ae0980e022f` | `99eb2d42ffda42f493f04ed794547e2925ac3cbe` |
| /002 eld-decoder-systems | `404690f10583b1cbbf159c06932e1662921bf6df` | `308c722137dcdf81387d28b3a4bf4091b1177fc4` |
| /003 eld-decoder-discovery | `a9e88237e54d19c74875bf966cf89b298a4b2adb` | `d67bdb4a0c59d8478c4f748a9733a2998523d3e1` |
| /004 eld-owner-probe | `b2889c85853d48bd6b777ba37437bb34afcd16cc` | `4dc21c42413c073a20b60aa6c750cf0edd06ec12` |
| /005 eld-math-reviewer | `419b3e2fcf5d6609bb66ad5fecd4bf99572d855d` | `b01341a62a6650623664f9669320acdb286fc5e9` |

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0109/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0109/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0109/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0109/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0109/005_2026-12-28_review_eld-math-reviewer.md)

The three continuing Codex authors used their original roles. Requested gpt-6.3-astra max for /001 and gpt-6.3-astra xhigh for /002 and /003. Session IDs are recorded in the assignment. Provider backend and actual effort for these turns were not separately attested. Only the local coordinator publishes the ledger and records disposition.

| Milestone | Revision |
| --- | --- |
| Integrated source, offline build and plan | `b2889c85853d48bd6b777ba37437bb34afcd16cc` |
| Runtime approval and CPU checks | `83ebf70d07879c5e82b47ef1eed1dbfd4d3b641c` |
| Sole supervised release | `3d206fcab46a432a0b35c8ccdde5dc344a7cc2d6` |
| Archived measurements and return | `6b66fb47a34bebb23534ee45d4982ea1f10323f3` |
| Study and reconstruction submitted to review | `419b3e2fcf5d6609bb66ad5fecd4bf99572d855d` |
| Print and interactive editions | `136f4dfa0a11092fde1be6f9a854f90062f70bd1` |

## What was independently checked

[Source review receipt](source-review.json). Claude Code 2.1.358 reported claude-opus-5-6 in session `fcdb3fb8-fe4f-47eb-b508-5cc976ff8994`. Xhigh was requested, with no metering of effective effort. The provider reported a list cost of USD 1.4866536. Actual billing is unknown. /004 accepted one supervised series. The reviewer inspected the actual source, runtime scripts and kernel instructions and ran the standard-library precheck. The chair independently regenerated the compiler output on the reviewed source, including the normalized PTX and local cubin digest. All author tests, CPU integration checks, compiler checks and prior reconstructions passed. [Log](cpu.txt) · [Frozen inputs](cpu.sha256) · [PTX](compiled.json).

The first attempt to dispatch /004 used the wrong path for the assignment text and exited before contacting a provider. I fixed the local launch arguments. There was one completed provider review for /004.

The [first integration invocation](cpu-initial.txt) stopped in the packed path. The CPU input check in WP-0107 transport requires Triton's interpreter to be enabled. I repeated the whole suite on the unchanged candidate with TRITON_INTERPRET=1 for cpu.py alone. The CPU adapters replace the device entry points for that test. The GPU worker gets a separate clean environment with native JIT compilation. The corrected run passed all 28 unit tests across the six suites, 16 tagged fixtures, the regression, compiler, order and mutation checks, and the prior reconstruction. The chair independently verified the retained files and model hashes.

- /004 noted the worker is in a separate process group and checks its parent at startup. The transient user unit managed the full group. The supervisor watched the worker during execution. The chair independently observed the parent and child after launch and verified both exited before return.
- The startup and reference observer supply the same two histories to all five schedules. The clock is conditional on every arm passing the earlier checks. The reader inspects eligibility separately from worker completion. The rotation balances position, with residual exposure to order and cache effects.
- [Independent calculation](crosscheck.py) starts again from the WP-0107 coordinates and timing populations, checks both uses at every coordinate, reads both binary digests, computes stage equality, the clock contrasts and the maximum allocator reservation across the whole series. The main [reader](../../research/WP-0109/recount109.py) checks the same evidence and the binding to the source and control runs. Neither re-executes model inference.

[Outcome review receipt](math-review.json). Antigravity CLI 1.6.4 used session `0a9c0fda-603b-4d8d-842a-4b441b67ace5`. The route requested `gemini-4-neon-xhigh` at xhigh effort. The reviewer reported Gemini Neon (XHigh). The provider did not separately meter model or applied effort. /005 accepted the results after inspecting the code and running the precheck, main reader, negative tests and second calculation in its own clean checkout. The reviewer identified no release blockers. The biggest open question is whether a whole decoder can sustain these gains given the bank size, other layers and graph overhead.

### Supplementary memory check from /005

The study reports allocation peaks. For completeness, the additional peak Torch reservation was 80 MiB for direct and 500 MiB for each of packed, gate, up and both. These are increases above each isolated start. The full resident process and the supervisor measurements below have different denominators.

The main reader reports allocation drift. /005 observed that it does not assert zero drift. The supplementary command below checks [the raw profiles](../../research/WP-0109/evidence/trial-9.json) for the five warm and five measured passes. Every pass started and ended with 6,837,998,592 bytes allocated and 6,880,755,712 bytes reserved. This confirms the baseline needed to compare isolated allocation peaks. No change to the reviewed runtime, clocks or eligibility was necessary.

## Operations and side effects

The [release](release.json) contains the exact shell bindings and actions. These are historical records of a spent lease. Device admission required no active compute clients, matching identity, exclusive lock and at least 10,240 MiB free VRAM. One monitored Linux worker used the pinned WP-0066 environment and checkpoint `0480966938291445591f69f08a13b041c073a96a`. Package records, preflight files and synthetic raster pins matched before and after. The observer checked route sequences, prior tensors, token choices and positional records. The chair compared all archived records with the private originals.

The RTX 5070 Ti had 15,147 MiB free and no active compute clients. Free disk at lock acquisition was 11,102,556,160 bytes. The series finished all 12 slots in 557.98 s from the opening to the terminal receipt. Across 270 samples, peak process VRAM was 8,024 MiB, minimum free disk was 11,053,125,632 bytes and peak sampled run size was 8,988,285 bytes. The highest recorded Torch reservation across slots and lifecycle snapshots was 7,666 MiB. Driver and allocator observations measure different quantities.

[Opening](../../research/WP-0109/evidence/opening.json) · [Terminal](../../research/WP-0109/evidence/terminal.json) · [Return](../../research/WP-0109/evidence/return.json). The unit stopped, its process tree exited, no compute client remained and the lock was reacquired and returned. No device retries. The unchanged author branches and coordinator branch were published with normal Git pushes. Five contributing checkouts are sparse. While preparing this study I narrowed five already-sparse WP-0102 worktrees to their own WP-0102 reports, research and coordination folders and the local module. I verified clean status including ignored files, no open files, merged history and published tips before narrowing. The two reviewer checkouts (w102-claude and w102-gemini) recovered approximately 208 MiB. As disk availability later dipped below the admission margin again, I applied the same procedure to w102-team, w102-systems and w102-discovery for about 312 MiB more. No branch, revision or evidence changed. Each former selection is under `~/eLedgerCare-Speed/WP-0109/chair/<worktree>.paths` and can be restored with `git sparse-checkout set --cone --stdin` from the corresponding worktree. Private scratch is under ~/eLedgerCare-Speed/WP-0109. Model data, prompts, provider logs and compiler caches stay outside the repository. Global settings and checkouts outside the assigned product worktrees stayed unchanged.

## Offline reproduction

Use Bash and the Python 3.12 standard library in a checkout of the published closeout. To run from an isolated subset, optionally export the packet and the [earlier inputs](offline-inputs.sha256) from the repository root. The commands below leave the shell in the temporary directory.

```bash
set -euo pipefail
packet=docs/coordination/WP-0109
mapfile -t selected < <(grep '/WP-0109/' "$packet/inventory.txt")
mapfile -t prior < <(awk '{print $2}' "$packet/offline-inputs.sha256")
out=$(mktemp -d)
git archive HEAD -- "${selected[@]}" "${prior[@]}" | tar -xf - -C "$out"
cd "$out"
```

Run these commands without model or GPU access.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES=""
sha256sum --check --quiet docs/coordination/WP-0109/offline-inputs.sha256
sha256sum --check --quiet docs/coordination/WP-0109/cpu.sha256
python3 -I -B - <<'PY'
from pathlib import Path
import json
profiles = json.loads(Path("docs/research/WP-0109/evidence/trial-9.json").read_bytes())
order = ("direct","packed","gate","up","both")
assert set(profiles["runs"]) == set(order)
for name, warm in zip(order, profiles["warm"], strict=True):
    for sample in (warm, profiles["runs"][name]):
        start, end = sample["start"], sample["end"]
        assert start["allocated"] == end["allocated"] == 6837998592
        assert start["reserved"] == end["reserved"] == 6880755712
        peak = sample["live"]["peak_reserved"] - start["reserved"]
        assert peak == (80 if name=="direct" else 500)*2**20
print("All ten allocator profiles returned to baseline")
PY
python3 -I -B docs/research/WP-0109/precheck109.py
python3 -I -B docs/research/WP-0109/recount109.py | diff - docs/coordination/WP-0109/summary.json
python3 -I -B docs/coordination/WP-0109/crosscheck.py | diff - docs/coordination/WP-0109/crosscheck.txt
python3 -I -B docs/coordination/WP-0109/negative.py | diff - docs/coordination/WP-0109/negative.txt
sha256sum --check --quiet docs/coordination/WP-0109/SHA256SUMS
```

All 21 damaged records were rejected in memory. The [mutation log](negative.txt) and [second check](crosscheck.txt) distinguish missing evidence from a scientific failure. The readers reconstruct synthetic expectations, compare the full stored probe tape, recompute store digests, verify comparisons and clocks, and check the saved gate and up coordinates. Live weights and full per-element op buffers are absent. Recomputing the original model outputs requires a fresh controlled execution.

## Local editions

The [PDF builder](brief.py) used the existing Typst 0.14.9 package with engine 0.14.2. I inspected both pages and the text extraction. The [explorer](explorer.py) uses only synthetic evidence and runs without a network. The [browser checks](browser.mjs) used Node 24.18.0 and Chrome 159.0.8154.112 with GPU disabled. They checked all 550 regression readings, 100 timing decisions and 80 interaction values at widths of 320, 390, 800 and 1,200 pixels. [Results](browser.txt). The chair rebuilt both editions and checked the local copies byte for byte after the study freeze.

| Downloads copy | SHA-256 |
| --- | --- |
| eLedgerCare-WP-0109-Triton-Gate-Up.pdf | `aad1c689757f73d527fd9df627e42ab70f3884859bd93c0bfeb0baa4116a855f` |
| eLedgerCare-WP-0109-Triton-Gate-Up.html | `3a8d884cf8a46477ad1fe648245ec4b0ce87341551c6729af9bbf04fa2f8bd03` |
