# Verification of the single-gate trial

[Research findings](../../research/WP-0108/findings.md) · [Two-page brief](../../research/WP-0108/brief.pdf) · [Interactive evidence](../../research/WP-0108/explorer.html) · [Protocol](plan.md) · [Assignment](assignment.md)

The single custom gate passed the declared numerical and replay checks and the speed rule against packed and direct for each changing population. The identical-input cache checks could not resolve gate against packed. Direct kept a roughly 420 MiB advantage in the isolated Torch profiles. This is an isolated first-layer result on two three-page windows with no production or decoder changes.

## Frozen inputs and authors

Work began on jackgumpe/eledgercare at `1d5a0b9a58347c2b53f503a7ea9aa21271d30a09`. The coordinator published the [assignment](assignment.md) and six reservations at `d51c70ee175d655f7e16c2907d323e2e17914294`. Each author worked on a separate branch. The chair published each submission unchanged.

| Owner | Deliverable or reviewed revision | Report publication |
| --- | --- | --- |
| /001 eld-rd-carbon | `7c5614f29ba83339e3bb7bae7a249fb058ef7f63` | `b782a4f69bb8f6376ea0b52a4ad1d6282a204076` |
| /002 eld-decoder-systems | `f52f935bcc22b85c5b427897971e35e6691beab6` | `51ad0f493364171220c503f997e2ec14ba471e49` |
| /003 eld-decoder-discovery | `5b6d6c6d4da66e6d77dcbbafb7c38a0878af083b` | `d1fc2174c6b1a16f4497a1fab72e76b660d9ef4d` |
| /004 eld-owner-probe | `6123c2f05256d2c3843350cd1a54f34e77b2772e` | `4bcdfb0cb72781818344d0f9eb7539df41b8b7e7` |
| /005 eld-math-reviewer | `938b6ee18a3f0c80665eec5a167c8640c50bbd3f` | `4c78e78aba7e9caba1c6878926f55c68fe6e6f40` |

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0108/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0108/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0108/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0108/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0108/005_2026-12-28_review_eld-math-reviewer.md)

The three continuing Codex authors used their original roles. Requested gpt-6.3-astra max for /001 and gpt-6.3-astra xhigh for /002 and /003. Session IDs are recorded in the assignment. Provider backend and actual effort for these turns were not separately attested. The lead has sole authority for coordination and disposition.

| Milestone | Revision |
| --- | --- |
| Integrated source, compiled gate and plan | `6123c2f05256d2c3843350cd1a54f34e77b2772e` |
| Runtime approval and CPU checks | `deef0abfc7a4dd84846e2d559d666ee5edaa717d` |
| Sole supervised release | `f7153d6b697c5df8fd75150bf382d56e6292b551` |
| Archived measurements and return | `2762c8040b73005520bdc342a9ef57e29334963b` |
| Study and reconstruction submitted to review | `938b6ee18a3f0c80665eec5a167c8640c50bbd3f` |
| Print and interactive editions | `d8f040d35f7dfe22c6f429c6024ef30371304809` |

## What was independently checked

[Source review receipt](source-review.json). Claude Code 2.1.358 reported claude-opus-5-6 in session `5f98ee96-eecc-4328-81d1-4922c8fb7262`. Xhigh was requested, with no metering of effective effort. The provider reported a list cost of USD 1.521842. Actual billing is unknown. /004 accepted one supervised series. The reviewer inspected the actual source, runtime scripts and kernel instructions and ran the standard-library precheck. The chair independently regenerated the compiler output on the reviewed source, including the normalized PTX and local cubin digest. All author tests, CPU integration checks, compiler checks and prior reconstructions passed. [Log](cpu.txt) · [Frozen inputs](cpu.sha256) · [PTX](compiled.json).

The review changed how I checked the final evidence.

- The live kernel has to run before the worker can inspect its compiled object. The first two launches use only a disposable arena. No experimental output enters the generator. The runtime records and compares the compiled objects for the one-row and two-row launches before the timing decision.
- The live audit uses a dictionary of target coordinates. The independent offline count must prove all 139 were attached. The [reader](../../research/WP-0108/recount108.py) requires the complete set. The [second check](crosscheck.py) starts from the earlier records and independently checks the keys, experts, coordinates and words.
- A failed diagnostic can take the first-fault entry. Always inspect stage counts too. An aborted slot on reference drift or timed divergence would have only a short failure receipt. All twelve slots ran to completion without either abort.
- The allocator peak resets during the isolation slot. The second check takes the maximum across loading, warm-up, all slots and every saved lifecycle snapshot. It does not infer driver allocations.

[Outcome review receipt](math-review.json). Antigravity CLI 1.6.4 used session `390cafb3-9822-40a6-8fa9-3edf306b5963`. The request named `gemini-4-neon-xhigh` with xhigh effort. The reviewer identified itself as Gemini Neon. The CLI did not meter the model or effort. /005 accepted the isolated findings after running the precheck, reader, crosscheck and all 16 mutations in a separate checkout.

The reviewer identified a gap in the verification of one sentence in the findings. The reader compares the two live cubin digests with one another and their normalized PTX with the offline compilation. The stated decision rule did not require a match to the offline cubin digest. I compared the three recorded SHA-256 digests directly with the additional command below. All matched. That check corroborates the statement for this specific build. The underlying binaries are absent from the archive. Paths and debug data may affect digests from other builds. The extra check changes no timing criterion or eligibility decision.

Signed zero and subnormals remain untested as distinct edge cases. The reviewer also noted that the proposed comparison of five schedules needs a new balanced clock. Five rotations and their reverses would give ten passes, with each schedule twice at each position. No further run was released.

## Operations and side effects

The [release](release.json) contains the exact shell bindings and actions. These are historical records of a spent lease. Device admission required no active compute clients, matching identity, exclusive lock and at least 10,240 MiB free VRAM. One monitored Linux worker used the pinned WP-0066 environment and checkpoint `0480966938291445591f69f08a13b041c073a96a`. Both package and preflight files and all synthetic raster pins matched before and after. The observer checked route sequences, prior tensors, token choices and positional records. The chair compared all archived records with the private originals.

One RTX 5070 Ti had 15,235 MiB free and no compute users at admission. Initial free disk at lock acquisition was 10,896,916,480 bytes. The unit and supervisor were observed with their assigned child. The series finished in 563.45 seconds from opening to the terminal receipt. All 12 slots completed. Across 273 samples the largest recorded run directory was 8,265,375 bytes, minimum free disk was 10,839,896,064 bytes and peak sampled process use was 8,024 MiB. Combining allocator snapshots and slot peaks gave 7,666 MiB maximum Torch reservation. Device sampling and Torch accounting measure different resources.

[Opening](../../research/WP-0108/evidence/opening.json) · [Terminal](../../research/WP-0108/evidence/terminal.json) · [Return](../../research/WP-0108/evidence/return.json). The unit stopped, its process tree exited, no compute client remained and the lock was reacquired and returned. No retries. The unchanged author branches and coordinator branch were published with normal Git pushes. Five contributing checkouts are sparse. Private scratch is under ~/eLedgerCare-Speed/WP-0108. Model data, prompts, provider logs and compiler caches stay outside the repository. Global settings and checkouts outside the assigned product worktrees stayed unchanged.

## Offline reproduction

Use Bash and the Python 3.12 standard library in a checkout of the published closeout. To run from an isolated subset, optionally export the packet and the [earlier inputs](offline-inputs.sha256) from the repository root. The commands below leave the shell in the temporary directory.

```bash
set -euo pipefail
packet=docs/coordination/WP-0108
mapfile -t selected < <(grep '/WP-0108/' "$packet/inventory.txt")
mapfile -t prior < <(awk '{print $2}' "$packet/offline-inputs.sha256")
out=$(mktemp -d)
git archive HEAD -- "${selected[@]}" "${prior[@]}" | tar -xf - -C "$out"
cd "$out"
```

Run these commands without model or GPU access.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES=""
sha256sum --check --quiet docs/coordination/WP-0108/offline-inputs.sha256
sha256sum --check --quiet docs/coordination/WP-0108/cpu.sha256
python3 -I -B - <<'PY'
import json
from pathlib import Path
offline = json.loads(Path("docs/coordination/WP-0108/compiled.json").read_bytes())
live = json.loads(Path("docs/research/WP-0108/evidence/trial-6.json").read_bytes())["result"]["arms"]
assert [arm["rows"] for arm in live] == [1, 2]
digests = [offline["cubin"]] + [arm["compiled"]["cubin"] for arm in live]
assert digests == ["222297080a11c2f26ae89c9caade9b5fce6d589ce680ba99d917adda67592598"] * 3
print("Offline and both live cubin hashes match", digests[0])
PY
python3 -I -B docs/research/WP-0108/precheck108.py
python3 -I -B docs/research/WP-0108/recount108.py | diff - docs/coordination/WP-0108/summary.json
python3 -I -B docs/coordination/WP-0108/crosscheck.py | diff - docs/coordination/WP-0108/crosscheck.txt
python3 -I -B docs/coordination/WP-0108/negative.py | diff - docs/coordination/WP-0108/negative.txt
sha256sum --check --quiet docs/coordination/WP-0108/SHA256SUMS
```

The [mutation log](negative.txt) and [second check](crosscheck.txt) distinguish missing evidence from a scientific failure. The readers reconstruct synthetic expectations, compare the full stored probe tape, recompute store digests, verify comparisons and clocks, and check the saved gate coordinates. Live weights and full per-element op buffers are absent. Recomputing the original model outputs requires a fresh controlled execution.

## Local editions

The [PDF builder](brief.py) used the existing Typst 0.14.9 package with engine 0.14.2. I inspected both pages and the text extraction. The [explorer](explorer.py) uses only synthetic evidence and runs without a network. For each of the 4,096 triples it takes the first test pass, row and slot for all three placements. The [browser checks](browser.mjs) used Node 24.18.0 and Chrome 159.0.8154.112 with GPU disabled. They compared 12,288 placements, all 139 regressions and eight clock comparisons and checked layout widths of 320, 390, 800 and 1,200 pixels. [Results](browser.txt). The chair rebuilt both editions and checked the local copies byte for byte after the study freeze.

| Downloads copy | SHA-256 |
| --- | --- |
| eLedgerCare-WP-0108-Triton-Gate.pdf | `208ff399fd7ea894bab93c8980e4a2d4a71242f4494719eb1f251175b86022be` |
| eLedgerCare-WP-0108-Triton-Gate.html | `8701dcda6e6b7624b9a780d6d64568cc89bbc17fb718a99d2fd9d11007751ad5` |
