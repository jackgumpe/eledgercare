# Disposition and reproducibility of the first-layer GPU comparison

[Full results](../../research/WP-0107/findings.md) · [Two-page PDF](../../research/WP-0107/brief.pdf) · [Interactive examples](../../research/WP-0107/explorer.html) · [Protocol](plan.md) · [Assignment](assignment.md)

Each hybrid path matched native results exactly **on the isolated inputs tested**. Packed was the fastest. Direct traded some speed for lower peak Torch allocation. The projection grid remained ineligible. The reconstructed FP32 sums explain the sampled differences at both widths. They have not been installed in a new kernel. This packet made no production or serial integration change.

## Traceable revisions

Work began at `c04e5797ffba76e8633a3ebe2a02d1bcef973315` on `jackgumpe/eledgercare`. Reservations and native implementation desks were bound to `9f267ff1a7008d49f8c89f40394423a0d47ba5ae`.

| Assignment | Implementation or inspected candidate | Published report |
| --- | --- | --- |
| /001 Direct and packed Triton transport | `dc5f50d632786f4fd178837756ee178dc868efec` | `7b732f26186bc1571837a21b807e6cfd20062c6c` |
| /002 Arithmetic probes and conversion | `bca450875246b6fb9b5c522f9459afbfdf44391b` | `a03e6a4d3903344f628c3393a69cdf0e279eabc6` |
| /003 Exact operand sweep | `1f31f5fdc9864e822c5d3f22c30ecca86c31a8b2` | `7f36391a8b0ba539ada371cf36a7ec70ed374a1e` |
| /004 Independent source review | `4730d3fa9312444ff6875ccd1952cee53861c484` | `dddc4e8d1bdc9c492b06f6502cd02ca1adbfe2d1` |
| /005 Independent evidence review | `214f4b613b405db976d5465715a705ad9a50464f` | `b98f5ad7125a776ffa94e72ab0e3813d166211df` |
| /007 Independent evidence recheck | `d35d59ba1f2244f5ef9098830d226db0b8a516e0` | `14f530c0ef4bad737947ecba0a97685706c50a3b` |

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0107/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0107/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0107/003_2026-12-28_implementation_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0107/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0107/005_2026-12-28_review_eld-math-reviewer.md) · [/007 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0107/007_2026-12-28_review_eld-math-reviewer.md)

| Coordinator milestone | Revision |
| --- | --- |
| Integrated code and design | `4730d3fa9312444ff6875ccd1952cee53861c484` |
| Source review acceptance and frozen offline tests | `8f059c070424fe52cef04a826346adb87425f6d4` |
| Single supervised GPU release | `462b3f1a176d57caf2960f4a9b130ff90700dc40` |
| Records and return | `e98bf13f991570c77a1d349abd8ba14e767e8a06` |
| Reconstruction and mutation checks | `c7a4f4dec06f99328ee3a5e6a700b09286b47671` |
| Study and measured results submitted for review | `214f4b613b405db976d5465715a705ad9a50464f` |
| Interactive and print editions | `088f08c7dae5f6668091be27b0248921a1758a60` |

The chair added a [separate check](crosscheck.py) at `ac03f28ba78d6e783510f6d8c992f7f5b04d7f9b` after dispatch of /005 and before /007. It reads the saved clock blocks, prediction records and peak snapshots without the runtime or reduction modules. [Output](crosscheck.txt) reproduced all timing decisions, sample denominators and the reported peak. The closest changing-input comparison was packed against direct for short singletons. The margin over the specified range threshold was about 0.15 µs per round. Repeat this case before relying on its rank outside this series.

## Independent review and limitations

Three continuing native OpenAI Codex authors contributed the implementations in their own worktrees. /001 requested gpt-6.3-astra max. /002 and /003 requested gpt-6.3-astra xhigh. Their sessions are in the assignment. Backend and applied effort were not separately attested. The chair merged each published branch unchanged.

[Runtime review receipt](source-review.json). Claude Code 2.1.358 metered claude-opus-5-6 in session `bb66916f-3ddc-438c-91fd-c07a1645830e`. Effort xhigh was requested. Effective effort was not returned. Provider list cost was USD 1.6813462, with actual billing unknown. An initial local prompt-size guard stopped before provider invocation. The reviewer opened the worker and supervisor directly in the accepted dispatch. Source approval was for one exact run after CPU and compiler checks. The chair verified that WP-0066 remained unchanged at the source and release revisions.

In applying /004, keep all of the following limits with the results.

- The address exercise spans twelve experts and the copy exercise all 64. The tree exercise uses one six-slot route. Shifting by 448 or 640 outputs preserves position within a 16-output tile. Pair predictions extend that singleton model. The separate rotating arithmetic panel covered every output. Address, signed-term, conversion and stability checks all passed. Their failure would bar arithmetic attribution regardless of any fit.
- The inference routine can abstain. A CPU forward-fold challenge on the chair's Python build returned a fit at 896 and a depth abstention at 1,280. This implementation limit would leave a shape unresolved. All four trees derived from the device observations stayed within the limits. The named grid pattern was selected after inspection and tested against all internal groupings and recorded triples. It was outside the original eleven-model set.
- The 384 natural and 32 forced tests each select a differing coordinate. The natural sample spans 241 distinct rounds (122 short and 119 dense). The forced sample spans 16. A round can contribute several projections. These inputs are separate from the constructed triples. Neither held-out counts nor individual words constitute independent samples of document performance. Crossed totals compare rounds. The analysis cannot assign individual changed words to the intersection of causes.
- The direct memory measurement excluded the packed bank. Warmed clocks kept that bank resident for all three methods. Report peak Torch allocation separately from reservation and device samples. Capture timings include three warm passes per graph. Initial calls can compile. A timed output mismatch would stop the worker. No such mismatch occurred.

[First mathematics review](math-review.json). In session `63b1e00a-4ef9-4b0f-9b31-f74224b6a976`, /005 verified the raw tree and panel results but blocked the wider disposition. I omitted WP-0101 from the sparse checkout. Its oracle.py is an indirect dependency of the WP-0103 round checks. After I restored the committed directory, both blocked commands reproduced their saved outputs exactly in that checkout at the original study revision. The [recheck assignment](recheck.md) was appended at dispatch, then moved intact to a separate file to keep assignment.md identical to the frozen CPU manifest. I verified the original study, raw trials and readers were unchanged at recheck.

[Evidence recheck](math-recheck.json). In session `87b46044-1ecd-4bea-8328-47c5ef3dea63`, /007 independently reran the primary reader, twelve mutation challenges and the separate clock and prediction check on the raw records. The reviewer accepted this isolated study and resolved /005 without changes to the research. The recorded predictions can be checked offline. The review did not recalculate them from model weights. Both outcome sessions used Antigravity CLI 1.6.4 with `gemini-4-neon-xhigh` and xhigh requested. The reviewer reported Gemini 4 Neon. The CLI provided session and usage counts but no separate model or effort metering.

Two initial /005 dispatches ended with process status 143 before returning a report, session identifier or usage. Both left the assigned checkout clean. The cause is unknown. A transient user service supervised the subsequent review using the same route, frozen study and a bounded reading request. No extra GPU run occurred. All three published CLI reports compare byte for byte with the original replies and receipt hashes.

## Execution and custody

- [CPU log](cpu.txt) and [source hashes](cpu.sha256). The chair reran the address, arithmetic, synthetic integration, inference, transport interpreter and offline sm_120 compilation checks at the frozen candidate. The original WP-0105 evidence and WP-0106 predictions matched. During preparation, an exploratory tiny-tree test sought more distinct holdouts than existed. I stopped that local CPU test, added a capacity check and retry bound, and tested unknown, wave and query limits before the freeze.
- [Release](release.json) includes the exact Bash bindings and operations. These are historical records of a spent lease. The original Linux environment and package record, model at revision `0480966938291445591f69f08a13b041c073a96a`, notices, rasters and pinned code matched before and after. Hardware was one RTX 5070 Ti under the existing WP-0066 environment. No process was using compute at admission. Free VRAM was 15,045 MiB and free disk was 11,063,861,248 bytes.
- The supervisor observed one assigned worker under the file lock and isolated user unit. All twelve slots finished in 526 seconds from lease opening to termination. The first six matched the reference and both complete route ledgers were unchanged. The final six covered address, arithmetic, triples, resource isolation, the full audit and matched timing. [Terminal](../../research/WP-0107/evidence/terminal.json) · [Return](../../research/WP-0107/evidence/return.json). The service became inactive, the observed processes exited, no compute client remained and the lock was reacquired and returned.
- Maximum recorded Torch reservation was 7,666 MiB across the controls, isolated snapshots and subsequent phases. Peak sampled process GPU use was 8,024 MiB over 255 observations. They measure different things. The minimum sampled free disk was 11,039,879,168 bytes. The largest sampled series directory was 8,111,541 bytes.
- Five contributing branches and the coordinator branch were published with normal Git pushes. The five contributing worktrees remain sparse after publication. Scratch in `~/eLedgerCare-Speed/WP-0107` contains the assigned runtime and CLI records, offline checks and local renderings. Only the scoped synthetic receipts and results were copied into the repository. Original model weights, private prompts and runtime logs stay outside Git.

## Offline verification

Use Bash and the Python 3.12 standard library. A full checkout works. For an isolated export take the WP-0107 research, coordination and report paths in the [inventory](inventory.txt) plus these [23 predecessor files](offline-inputs.sha256). I traced project file reads in all five CPU commands, added the earlier files covered by the CPU source hashes and repeated the commands in a clean archive of this subset. All outputs matched. The offline commands need neither a model nor a CUDA runtime.

To make a small export from the published closeout, run this optional step at the repository root. It leaves the shell in the new temporary directory.

```sh
set -euo pipefail
packet=docs/coordination/WP-0107
mapfile -t selected < <(grep '/WP-0107/' "$packet/inventory.txt")
mapfile -t prior < <(awk '{print $2}' "$packet/offline-inputs.sha256")
out=$(mktemp -d)
git archive HEAD -- "${selected[@]}" "${prior[@]}" | tar -xf - -C "$out"
cd "$out"
```

The [primary reader](../../research/WP-0107/recount107.py) rebuilds the slot checks, analytical address checksums, rotating signatures, crossed populations, memory observations, order and paired clock decisions. The [structural reader](../../research/WP-0107/structure107.py) compares all leaf sets, measured triplets and raw panel words with the stated models. The readers verify the stored real-coordinate predictions against observed outputs. Repeating those predictions from the input vectors would require the original checkpoint and another controlled execution.

```sh
set -euo pipefail
export CUDA_VISIBLE_DEVICES=""
sha256sum --check --quiet docs/coordination/WP-0107/offline-inputs.sha256
sha256sum --check --quiet docs/coordination/WP-0107/cpu.sha256
python3 -I -B docs/research/WP-0107/triple107_test.py
python3 -I -B docs/research/WP-0107/recount107.py | diff - docs/coordination/WP-0107/summary.json
python3 -I -B docs/research/WP-0107/structure107.py | diff - docs/coordination/WP-0107/structure.json
python3 -I -B docs/coordination/WP-0107/negative.py | diff - docs/coordination/WP-0107/negative.txt
python3 -I -B docs/coordination/WP-0107/crosscheck.py | diff - docs/coordination/WP-0107/crosscheck.txt
sha256sum --check --quiet docs/coordination/WP-0107/SHA256SUMS
```

All twelve [in-memory mutations](negative.txt) were rejected. The chair also compared all archived series files with their private originals. The independent review covers the study. Presentation checks are by the chair. The local [builder](explorer.py) generates a standalone HTML file with no runtime network dependency. Node 24.18.0 and Chrome 159.0.8154.112 with GPU disabled checked the 20 measured triples, ten invalid states, four sequence choices and four browser widths. The [PDF builder](brief.py) used existing typst 0.14.9 with engine 0.14.2. I inspected the two pages and both phone and desktop layouts, verified rerendered hashes and compared the Downloads copies byte for byte.

| Export in ~/Downloads | SHA-256 |
| --- | --- |
| eLedgerCare-WP-0107-Triton-Results.pdf | `5c98fc9e9d016a212ecf6c030be8a2719393cc1c30052f695d87dba879113b09` |
| eLedgerCare-WP-0107-Triton-Results.html | `4fb3beaf79ad10c611bf090ef1e1c403b1567f3cf4c441de456fd50cdf6ed8e8` |
