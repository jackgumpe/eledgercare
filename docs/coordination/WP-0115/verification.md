# Verification of the one-call recovery experiment

The [protocol](plan.md) fixed recovery of all twelve selected synthetic pages before generation. The [full result](../../research/WP-0115/findings.md) failed that test. All four jobs completed. The [score](recovery.json) and [comparison](compare.json) distinguish that operational fact from strict success. See [assignment](assignment.md) and [post-run diagnostic remit](diagnosis.md).

## Evidence trail

| Stage | Exact revision |
| --- | --- |
| WP-0114 close | `ead211dc7b3258a0062f16b11bcf8a961f3d5374` |
| Opening reservation | `d33f689efa346ef87a297afd2ea5994b2678feec` |
| Chair protocol, instrumentation and controls | `442d2172769f4388bb2f420db9a5d0a3dc7db945` |
| Strict scorer by eld-rd-carbon | `48f6701cb96593fdbd7284f394f485dd1957f552` |
| First frozen source | `58cba10e4384c4cd2e6d4d24ed42d6616e25d427` |
| Correction assignment after /002 | `eb8a7ee3a3b29bb77a0f7256e9d25db75a36d7fd` |
| Corrected source, accepted by /008 | `3421b6e5a9d3ea7377110b3fb3de6700b526a2c9` |
| Source receipt and CPU controls | `9c4015d5a83fe8f4ffdc92184fab70d3b14d935d` |
| One live release | `1888c680c8c61a672fe6c1ecf471240e3efad7a6` |
| Untouched records with retirement receipt | `c3532cbed5ac3254a620f5597fa324145e66c478` |
| Outcome readers | `fe1a150ac43cb797598629f0120852c9f08c9033` |
| Scores and secondary geometry | `02265527f23ffbf6a2a0952a0748f94c59439f96` |
| Three offline diagnosis assignments | `a4689233909685fec1822300f322e93e9ffdbcfa` |
| Native rule replay | `7abd8910e42e8fc7e1506536a5bc67e1f5fad3af` |
| Eight paired histories | `cb5cdb5b1956aeda4f002f332ea9880ada6c476d` |
| Findings and three memos inspected by /003 | `a23e137d42f59a78448e4d2a8f3dce91f044383a` |
| Brief and standalone viewer | `d01d0add8fe77a8d914b1c95d33d13ae626a1f59` |

## Roles and review

| Agent and report | Authored or inspected revision | Verified report revision |
| --- | --- | --- |
| [/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0115/001_2026-12-29_implementation_eld-rd-carbon.md) | `48f6701cb96593fdbd7284f394f485dd1957f552` | `b4fb2a148b9b8234074b52c03e9c55e1101ff82c` |
| [/002 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0115/002_2026-12-29_review_eld-owner-probe.md) | `58cba10e4384c4cd2e6d4d24ed42d6616e25d427` | `3b7f2e0a0664c63cb807923117ccc6434b67fdfc` |
| [/003 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0115/003_2026-12-29_review_eld-math-reviewer.md) | `a23e137d42f59a78448e4d2a8f3dce91f044383a` | `c2039ca70ccd4fdd6596e5c05215b11b46409ff4` |
| [/005 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0115/005_2026-12-29_research_eld-rd-carbon.md) | `0e1abf2ed6cb77d20810d8d2a11d4bf4c0292ebc` | `2faa91834d90d3356dc94189e67195178b22c7f1` |
| [/006 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0115/006_2026-12-29_research_eld-decoder-systems.md) | `469f805d9e2238219944ded37d00527c66f32a6d` | `4a9a4c55189efe917782ed2b9cb9b980ca0bbb8b` |
| [/007 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0115/007_2026-12-29_research_eld-decoder-discovery.md) | `7180124469926c78024c8f0723af8b50f6aa67ef` | `92f8217ef6278f5fb2e9730f0dfeb5ca152ff73b` |
| [/008 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0115/008_2026-12-29_review_eld-owner-probe.md) | `3421b6e5a9d3ea7377110b3fb3de6700b526a2c9` | `966b7d909d749bc2c5138ebc9ff9292267ad0d19` |

The Ubuntu coordinator alone released this series. The [initial Opus receipt](initial-review.json) documents the /002 hold before any GPU use. Saving invalid split or length-stop returns could fail. The correction moved both durable writes before content checks, exercised both failure modes and an early exit and bound release to [the accepted recheck](source-review.json). A process kill or integrity abort before a native return can still leave just the log and earlier records. The session_id in the first provider response agreed with the dispatch. A different CLI storage path in /002 did not supersede that ID.

The /001 author also authored the earlier register and the /005 analysis. Treat those checks as author evidence. The other two continuing native sessions examined layout and identification. All three used committed data and separate worktrees. Their [runnable examples](memos.txt) reproduced. /007 disclosed a transient scratch directory under the wrong key, removed before the successful check. Opus was metered as claude-opus-5-6 in both reviews, xhigh requested. The [independent outcome receipt](math-review.json) records Gemini 4 Neon xhigh requested, reported as Gemini Neon (XHigh), without a separate provider usage model ID or applied effort meter. The reviewer accepted the negative outcome at the exact findings revision. The missing verification link in that revision resolves here at closeout.

For clarity, the coordinate score differences in /003 and the brief are measured against the explicitly banned earlier coordinates. The margins over the second-best available candidates with only page masking were 1.5, 3 and 3.75 respectively. Both comparisons follow from [the recorded vectors](summary.json). The /003 phrase about glyph coverage means that origin containment leaves glyph coverage untested. The chair independently ran the three memo examples, including the raw payload checks outside the reviewer’s executed subset.

## Native run and return

- The [release record](release.json) preserves the exact command strings under operations, observed device and disk, model, input digests, ordered targets and resource bounds. The lease was retired. Do not replay the live commands.
- [Initial](initial-cpu.txt) and [corrected](cpu.txt) CPU checks covered WP-0066 Python 3.12.10, Torch 2.13.0+cu130, the read-only checkpoint at 0480966938291445591f69f08a13b041c073a96a, dependency lock, notices, unchanged native guard code, register identity and raster reproduction. On the corrected source six instrumentation and nine endpoint tests passed. The paired CPython monitors were exercised on CPU tensors with synthetic follow-up logits. No synthetic logits entered live measurements.
- The one Linux process used a single RTX 5070 Ti after exclusive lock and idle admission. After a standard Stock warm-up and device fixtures, it processed windows 2, 23, 42 and 62 once each. The observed peak owned allocation was 7,418 MiB across 291 resource samples. Minimum sampled disk availability was 11,096,772,608 bytes. The [return](../../research/WP-0115/evidence/return.json) confirms exit, no remaining compute and independent lock reacquisition. Postflight comparisons of installed packages, model files, warm inputs and all 192 rasters passed. No throughput measure follows.
- Compare [tokenizer receipts](pieces.json) and [native replay](pairs.txt) with the [separate reconstruction](crosscheck.txt). The pinned tokenizer decoded all eight streams exactly, including any suffix changes. The native rule was re-executed with recorded histories only. Reverting the earlier 56 to 58 in a copied prefix removes the space ban at 1995. No new decoding occurred. [Fault injection](negative.txt) rejected 42 in-memory changes.
- The local report copies in Downloads match the repository [PDF](../../research/WP-0115/brief.pdf) and [viewer](../../research/WP-0115/explorer.html). The [browser exercise](browser.txt) used isolated headless Chrome with CUDA hidden, GPU disabled and no external resources. Both pages of the brief were rendered and visually inspected.

## Offline reproduction

Use the final packet checkout. Run the following in Bash at its root with CPU-only Python 3.12. The [pinned prior files](offline-inputs.sha256) and [packet inventory](inventory.txt) allow a small isolated Git archive. The [packet manifest](SHA256SUMS) excludes itself and the mutable routing files. No inference or model files are needed for the standard-library checks.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
rd=docs/research/WP-0115
co=docs/coordination/WP-0115
run114=docs/research/WP-0114
work="$(mktemp -d)"
export TMPDIR="$work"
sha256sum --check --quiet "$co/offline-inputs.sha256"
sha256sum --check --quiet "$co/cpu.sha256"
python3 -I -B "$rd/check115.py"
python3 -I -B "$rd/recovery115_test.py"
python3 -I -B "$rd/recount115.py" | cmp - "$co/summary.json"
python3 -I -B "$rd/recovery115.py" "$run114/evidence" "$rd/evidence" | cmp - "$co/recovery.json"
for check in endpoint crosscheck negative;do python3 -I -B "$co/$check.py" | cmp - "$co/$check.txt";done
python3 -I -B "$co/compare.py" | cmp - "$co/compare.json"
python3 -I -B "$co/geometry.py" | cmp - "$co/geometry.json"
python3 -I -B "$co/pairs.py" 2>"$work/pairs.txt" | cmp - "$co/pairs.json"
cmp "$work/pairs.txt" "$co/pairs.txt"
for name in conflicts layout causality;do
 sed -n '/^```python$/,/^```$/p' "$rd/$name.md"|sed '1d;$d' |python3 -I -B -
done | cmp - "$co/memos.txt"

sha256sum --check --quiet "$co/SHA256SUMS"
```

The reconstructed masks and score tests use standard-library code, the original guard functions extracted from pinned source and captured scores. For exact text-to-ID verification the chair additionally ran the pinned WP-0066 interpreter on `pieces.py "$modeldir/tokenizer.json"` and retained the fragments. That step requires the local pinned tokenizer. With the existing WP-0099 Typst tools and local Node and Chrome available, the chair also reproduced the assets in isolated scratch using the following commands after the checks above.

```bash
python3 -I -B "$co/brief.py"
python3 -I -B "$co/explorer.py"
node "$co/browser.mjs" "$work" | cmp - "$co/browser.txt"
sha256sum --check --quiet "$co/SHA256SUMS"
```

## Decision

The panel examined the new rejection, the layout changes and whether the late choice is identifiable. No general guard design was selected. The next proposed observation is limited to the missing space and comma scores on the matching page 186 history. No release for that observation, a global exemption, another model run, Eleven, a benchmark or a product change follows from this report.
