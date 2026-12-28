# Independent checks of the three expert projections

[Study](../../research/WP-0110/findings.md) · [Two-page brief](../../research/WP-0110/brief.pdf) · [Interactive evidence](../../research/WP-0110/explorer.html) · [Protocol](plan.md) · [Assignment and amendment](assignment.md)

All five schedules matched all seven native BF16 stages in 17,495 replays. The 416 locations that failed under the earlier arithmetic matched in both relevant schedules. Adding custom down reduced median time per routed round 18.5–23.6% against the gate and up control on the four changing sequences. All three substitutions saved 40.1–45.4% against packed. Both comparisons passed the ten-pass direction and range test in every changing population. Peak allocation fell by 58.209 MiB against the two-projection schedule. The fastest schedule still uses 361.785 MiB more than direct in isolation. These are single-layer observations on two synthetic three-page windows. Whole-generation performance is open.

## Published revisions

Work began on jackgumpe/eledgercare at `c0b2c048be3c3b73b7d9ecdd0cba7ea287753c24`. The chair published the [assignment](assignment.md) and six reservations at `b9ff093ece8f9535a89f081b002c1fc7584578db`. A fresh build from a different path showed why /004's confirmation mattered. The chair reserved a seventh report for the same independent reviewer to inspect the correction. Each author worked on a separate branch. The chair published returned reports verbatim.

| Report | Source or reviewed revision | Publication |
| --- | --- | --- |
| /001 eld-rd-carbon | `bebc2881ffbc708925eadc359a98c7a9a9efdda2` | `ad3c3beca56cb039c7f5efa7f916065f06b0f60b` |
| /002 eld-decoder-systems | `02348e26393c04418ebe090a9dd1b99301290e3e` | `cb9ac46b29a328c8a8e8a725474ddf5e0828aac9` |
| /003 eld-decoder-discovery | `399a283c0571c783c8edbc6ec305789231181ecd` | `86b2629dcd4e26e81ef8c8eb301ca2c3c8d7d93d` |
| /004 eld-owner-probe | `65ca5b26c89068d7ac2479768a85f6ce91dc3925` | `633dedcd5461f5c67a70d4ce4b0e0d9ce3e5d94b` |
| /007 eld-owner-probe | `782eeec0b9ea847eacdc53235e74d0dd04340855` | `252748a29cafc49fc3f289f7188f235727a08f2d` |
| /005 eld-math-reviewer | `b8a6d4ce434774f74ee3a0e33f4af30f73469cd1` | `d830b2602763ef49eb1161ada232049561d402c7` |

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0110/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0110/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0110/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0110/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0110/005_2026-12-28_review_eld-math-reviewer.md) · [/007 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0110/007_2026-12-28_review_eld-owner-probe.md)

The three continuing native Codex roles used their existing session IDs as recorded in the assignment. The requested routes were gpt-6.3-astra max for /001 and xhigh for /002 and /003. The backend and applied effort were not independently exposed. The local coordinator owns the ledger and disposition.

| Milestone | Revision |
| --- | --- |
| Protocol and replay integration | `ff4bfad2c9cd5eb24646ddf2c8c7d2c5ebbe18a7` |
| Initial frozen source | `65ca5b26c89068d7ac2479768a85f6ce91dc3925` |
| First receipt and earlier CPU logs | `d6b13ab8a59432358ac73121c21005b91deca5da` |
| Amended source and clean compilation | `782eeec0b9ea847eacdc53235e74d0dd04340855` |
| Recheck and fresh CPU results | `d90983ad26d4badb77d5a930eb77205c9126a590` |
| Sole device release | `70d77e2da19771561cfd2f1f2f5354cb7155e93b` |
| Original device records | `d360f29d9896fde0f9f8f603b5f673e89ca21e6f` |
| Reader, separate count and negative tests | `bf2b21aab6d0f2adc756ebd20039b9927cdc7259` |
| Frozen study with results | `b8a6d4ce434774f74ee3a0e33f4af30f73469cd1` |
| Independent review receipt | `d7f06402e1682a76065d6332b50981eba57a5da7` |
| PDF and explorer | `6bcbea0cc3c4755d8e37b8e0b52567ab5c85bbc8` |

## What the build check caught

[First review](first-review.json) and [recheck](source-review.json). Claude Code 2.1.358 reported claude-opus-5-6 in both sessions, `2c680e81-89cf-4313-b382-e895f971fc55` and `27ff1b13-6c0e-4d59-9e12-d94daaefb507`. Both requested xhigh. Applied effort was not metered. The provider reported USD 1.6971982 and 0.7725215999999999 at list price. Actual billing is unknown.

I first assembled a CPU interface check in a temporary directory using the authors' exact source commits. The scratch compiler populated the same Triton cache as the first integrated run. The [first CPU checks](first-cpu.txt) passed on the first candidate. Opus noticed that /001's cubin differed from that freeze and asked for confirmation of the build location. Comparing an empty-cache release build against the earlier file failed at byte 16 of the JSON. The normalized PTX matched. The private [section comparison](build_check.py) and [output](build_check.txt) identified three different debug paths. All 3,712 bytes of the executable section matched. Two fresh release builds produced the same whole binary, with digest beginning c5e44673. The initial study did not reach the GPU.

I corrected the frozen digest, preserved the full digest check and changed the supervisor to require the new acceptance. Only the receipt number changed in the live Python source. /007 independently inspected the amended source and section evidence, ran the precheck and accepted this exact candidate subject to a fresh CPU repeat. Opus had no access to private caches. A third clean release compilation passed, including a byte comparison with the previous clean binary. The worker had its own new cache. [Final CPU results](cpu.txt) · [Frozen input hashes](cpu.sha256) · [Compiler record](compiled.json). The first [input list](first-cpu.sha256) applies only at the original source revision.

The chair ran 22 unit tests in four suites, including the earlier gate tests. The integrated CPU checks covered 16 tagged fixtures, malformed and disagreeing witness controls, seven individual stage flips and balanced timing order. The CPU integration used adapters for the GPU calls with TRITON_INTERPRET=1 confined to cpu.py. Full device work used native compilation. Both review sessions kept their own worktree clean.

## Evidence review

The [mathematical review](math-review.json) used Antigravity CLI 1.6.4 session `60417b9e-788b-4e0c-831d-96695cab7a0b`, requested gemini-4-neon-xhigh with xhigh effort. The reviewer identified as Gemini Neon. The receipt does not meter the actual backend, effort or price. /005 inspected the frozen study independently and executed the precheck, main reader, mutation checks and separate reconstruction. It accepted the first-layer findings, with no downstream release. I agree with the recommendation to test per-layer accuracy and peak memory across eleven layers before a document trial.

The probe and store counts in /005 describe the shared down kernel. Their observations cover that kernel once against reference controls. The Down and All schedules were independently checked in the seven-stage replay. The approximately 6.41 GiB starting reservation includes runtime allocations, so it cannot be used as a precise weight size. The interaction changed direction across dense workloads, although the additional time saving was positive for every changing population.

The [second calculation](crosscheck.py) starts with the pinned WP-0107 historical coordinates, independently counts replays, verifies the crossed down comparison and checks every order, clock, paired decision, interaction and allocation peak. The [mutations](negative.py) operate on in-memory copies only. 23 records were rejected for the expected reasons, including substitute binaries, wrong experts and altered down coordinates. [Calculation log](crosscheck.txt) · [Mutation log](negative.txt).

## Operations and side effects

The [release](release.json) contains the exact shell bindings and actions. These are historical records of a spent lease. Device admission required no active compute clients, matching identity, exclusive lock and at least 10,240 MiB free VRAM. One monitored Linux worker used the pinned WP-0066 environment and checkpoint `0480966938291445591f69f08a13b041c073a96a`. Package records, preflight files and synthetic raster pins matched before and after. The observer checked route sequences, prior tensors, token choices and positional records. The chair compared all archived records with the private originals.

The RTX 5070 Ti had 15,117 MiB free at admission with no compute clients. Free disk was 11,064,041,472 bytes. The series completed all 12 slots in 526.19 s between opening and terminal records. The 255 supervisor samples showed peak device process memory of 8,024 MiB, a minimum of 11,056,984,064 free disk bytes and a maximum sampled run directory size of 9,355,706 bytes. The highest logged Torch reservation across slots and lifetime samples was 7,666 MiB. Device process and allocator figures measure different quantities. I checked that all ten isolated profiles returned to their starting allocation and reservation, and independently recomputed all ratios to the three-projection schedule. The commands below repeat those checks.

[Opening](../../research/WP-0110/evidence/opening.json) · [Terminal](../../research/WP-0110/evidence/terminal.json) · [Return](../../research/WP-0110/evidence/return.json). The chair verified the supervisor and its worker at launch and checked retirement, compute clients and the exclusive lock after exit. There was no retry. The coordinator and five contributing branches were published without force. The five new worktrees are sparse. The runtime branch advanced by fast-forward to recheck the new source. Private scratch, build caches and provider logs stay outside Git under ~/eLedgerCare-Speed/WP-0110. No checkpoint files, production application paths, account settings or unrelated worktrees changed.

## Offline reproduction

Run from the closed revision with Python 3.12.3. The [release](release.json) preserves the exact earlier live bindings, actions and environment checks as historical records. No device or provider is required for reconstruction. The archive contains compact observations and digests. Recomputing full model tensors would need a new controlled run.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES=""
sha256sum --check --quiet docs/coordination/WP-0110/offline-inputs.sha256
sha256sum --check --quiet docs/coordination/WP-0110/cpu.sha256
python3 -I -B - <<'PY'
from pathlib import Path
from statistics import median
import json
r=Path("docs/research/WP-0110/evidence")
trial=lambda k:json.loads((r/f"trial-{k}.json").read_bytes())
profiles=trial(9)
expected={"direct":80,"packed":500,"both":500,"down":500,"all":426}
assert set(profiles["runs"])==set(expected)
for name,first in zip(expected,profiles["warm"],strict=True):
    for row in (first,profiles["runs"][name]):
        start, end = row["start"], row["end"]
        assert start["allocated"]==end["allocated"]==6837998592
        assert start["reserved"]==end["reserved"]==6880755712
        assert row["live"]["peak_reserved"]-start["reserved"]==expected[name]*2**20
clock=trial(11)["blocks"]
for label,panel in clock.items():
    row=list(map(dict,panel["times"]))
    assert len(row)==10
    for rec in row:
        assert rec["all"]<rec["both"]<rec["down"]<rec["packed"]<rec["direct"]
    for arm in ("both","packed","direct"):
        speed=median(x[arm] for x in row)/median(x["all"] for x in row)
        print(label,arm,"/ all",round(speed,5),"times")
print("All ten isolated lifetimes returned to both baselines")
PY
python3 -I -B docs/research/WP-0110/precheck110.py
python3 -I -B docs/research/WP-0110/recount110.py | diff - docs/coordination/WP-0110/summary.json
python3 -I -B docs/coordination/WP-0110/crosscheck.py | diff - docs/coordination/WP-0110/crosscheck.txt
python3 -I -B docs/coordination/WP-0110/negative.py | diff - docs/coordination/WP-0110/negative.txt
sha256sum --check --quiet docs/coordination/WP-0110/SHA256SUMS
```

## Local editions

The [PDF builder](brief.py) used the existing Typst 0.14.9 Python package with engine 0.14.2. I checked text extraction and both rendered pages. The [explorer](explorer.py) uses synthetic evidence entirely offline. The [browser test](browser.mjs) used Node 24.18.0 and Chrome 159.0.8154.112 with GPU disabled. It verified all 832 regression readings, 100 timing decisions, 80 interaction values and ten memory values, plus layouts at widths of 320, 390, 800 and 1,200 pixels. [Results](browser.txt). I rebuilt both editions and checked the local Downloads copies byte for byte.

| Download | SHA-256 |
| --- | --- |
| eLedgerCare-WP-0110-Triton-Down.pdf | `badaedf89a7431a4d139576486465370173c6545cab033640b4772d630500129` |
| eLedgerCare-WP-0110-Triton-Down.html | `41312469fa8ab65f5807e8ac53ca4aa87342e382811a0bbdad14c62f2b77a688` |
