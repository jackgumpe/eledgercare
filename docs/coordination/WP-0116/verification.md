# Verifying the page 186 replay

The [protocol](plan.md) required a matched replay of one prior window. The [result](../../research/WP-0116/findings.md) met that requirement and reproduced the loss of 22 orders. The run preserved the previous experiment's single exception on page 184. It made no exception on page 186. The new information is the local ranking. The discussion compares proposals only.

## Evidence trail

| Stage | Revision |
| --- | --- |
| Previous packet closed | `d07bea8b3cc7032ff5a02331a41d87d6788bea53` |
| Opening reservation | `75ef96841769b6203ac1d226adfb270acd922132` |
| Protocol, guard observer, CPU checks, worker and supervisor | `3ec2769def3eb6271853b835ece54e23591bd0c0` |
| Source review receipt and controls | `5b99f074711d74c712f00449263731a26e3ddee3` |
| Single supervised release | `b0e40f8d3f6ada471f54f36e48c59c5cb346d0b8` |
| Original capture and retirement receipt | `15b854c8dbfcdf7c9b37ee83141b457ea54137d8` |
| Outcome readers | `0b7a2e3cf1b1808d1fde7db514b78e4b42ef3d7b` |
| Comparison and negative controls | `3cda46ee7b589613939bc4f86bc4b75b83844b6b` |
| Panel assignments | `19ed0b5b314cfbba2bd616967e6af966e183d129` |
| Box grammar examples | `d877c6a5d1aed2b85cca1d7b472e9f368c3475c1` |
| Grammar results | `daeb4f0495e9960db8a8b400d581cada3df49f10` |
| Chair's alternative | `54766e1aa50a9a46bf0517bddb0ae934ddb61b61` |
| Comparison of conditional next masks | `06010d5ee7ce240d54b528f1d7cf946306d757e0` |
| Conditional mask results | `1dd29c05b2ff63ea55f1538797df3270e9b70141` |
| Integrated findings reviewed in /002 | `ff6dc149d92d41b09eb07670eb2be5d77b31b68e` |
| Brief with links to the reviewed revision | `0cc8c53613394001f0a64fd6c1881d2ba9c07008` |
| Independent outcome receipt | `71ff17165966ae6432b25d693c4f2392a705f079` |

## Roles and review

| Reserved report | Source examined or memo delivered | Publication |
| --- | --- | --- |
| [/001 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0116/001_2026-12-29_review_eld-owner-probe.md) | `3ec2769def3eb6271853b835ece54e23591bd0c0` | `2f7cb33412a4098fb10712aa447dd133680e5651` |
| [/002 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0116/002_2026-12-29_review_eld-math-reviewer.md) | `ff6dc149d92d41b09eb07670eb2be5d77b31b68e` | `980dd87581b5d99b28951dc90f959ec9f6a58587` |
| [/004 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0116/004_2026-12-29_research_eld-rd-carbon.md) | `a305a60d52b8ce63511d4bcd8b2e30da4fb44f9b` | `98919e01919f62d3d4cca3598be54896b4be54e2` |
| [/005 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0116/005_2026-12-29_research_eld-decoder-systems.md) | `ff61a7092bc89f12140d185cb19d98116af6c737` | `fe07930808bc3cd5d0b89714e66bb57c8942ebab` |
| [/006 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0116/006_2026-12-29_research_eld-decoder-discovery.md) | `3fcf791c76f840b2144181468b49260eb184c8e1` | `400ccd40abf86494d0bb43465723c7e510b9bdad` |

On the [assignment](assignment.md), the coordinator reserved the packet and wrote the instrumentation. The [Opus receipt](source-review.json) records the metered Claude Opus 5.6 response, session and requested xhigh setting. A separate effort measurement was unavailable. The reviewer required the pinned CPU tensor check, an exact release and the external watchdog. All three were supplied. Its note on failures before a native return remains relevant. A failed or interrupted capture would have remained inconclusive. There was one release and no retry.

On the [discussion assignment](panel.md) the continuing Codex authors provided separate initial positions before the chair exchanged challenges and the legal newline option with them. Their reports distinguish requested backend and effort from direct observations. Their example results are author evidence. The chair verified their two commits each, reran [all three examples](memos.txt), reconstructed the [next mask](next_mask.txt) separately and integrated all memos and reports unchanged. The role name eld-rd-carbon is a historical ID. No Carbon or DeepSeek provider, remote coordinator or new policy was used.

The [independent outcome receipt](math-review.json) binds the response to session `506c90ae-823f-4545-bb5c-231b969cd256`. The reviewer reported Gemini Neon, requested `gemini-4-neon-xhigh` at xhigh through Antigravity CLI 1.6.5. No separate model or effort meter was returned. The reviewer accepted the measurement and bounded discussion. All eleven permitted commands passed. The raw return is preserved in /002.

Two terms in /002 benefit from precision. At 1995 the history starts at 971 and the candidate earlier **continuation indices** range from 1005 through 1994. The first 34 IDs of history are needed to form a context for 1005. The recorded comma did continue through stop. No *alternative* continuation was computed.

The reviewer identified a coverage limit in /004. A decoded fragment can start with a digit and still contain illegal punctuation. The proposed first-character predicate abstains there. A syntax test should check the entire decoded fragment and keep uncertain cases separate. On constructed strings the same grammar accepts `107,` and ` 107,` with the fixed suffix below and rejects `107,,`. This example makes no claim that any string is a single vocabulary ID. The reviewer also recommends checking surviving alternatives on the earlier failures and establishing rollback before using speculative branches.

```bash
python3 -I -B - <<'PY'
import contextlib, io, runpy
with contextlib.redirect_stdout(io.StringIO()):
    check = runpy.run_path('docs/coordination/WP-0116/grammar.py')
for fragment, valid in [('107,', True), (' 107,', True), ('107,,', False)]:
    sample = check['start'] + fragment + ' 624, 140]<FORK>'
    parsed = bool(check['grammar'].fullmatch(sample))
    assert parsed is valid
    print(repr(fragment), parsed)
PY
```

## Operations and custody

The exact commands, source bindings, worker constraints, timeout and CPU checks are in [release.json](release.json) under `operations`. This is a historical record of an expired release. The [CPU receipt](cpu.txt) and [checksums](cpu.sha256) cover the accepted candidate. The pinned WP-0066 environment, notices and checkpoint at `0480966938291445591f69f08a13b041c073a96a`, WP-0098 warm fixture and WP-0113 synthetic inputs matched before and after execution. No new dependencies or model downloads. The isolated runtime used Linux, Python 3.12.10, PyTorch 2.13.0+cu130 and one RTX 5070 Ti.

The [opening](../../research/WP-0116/evidence/opening.json) at 21:11:29 UTC recorded no compute process and 14,832 MiB free GPU memory. The supervisor held the exclusive file lock. Worker 464620 ran with one measured window following the validated warm-up. The [terminal receipt](../../research/WP-0116/evidence/terminal.json) at 21:14:27 recorded slot 0 completed and returned. Across 86 samples the peak observed owned memory was 7,418 MiB and minimum free disk was 11,086,102,528 bytes. The [return check](../../research/WP-0116/evidence/return.json) confirmed process exit, service retirement, lock reacquisition and release and zero compute jobs. The timestamps are operational. The callbacks copy full score vectors and preclude a speed inference.

The [recount](../../research/WP-0116/recount116.py) verifies 18 records, the exact release and warm control, capture digests, masks and terminal evidence. A second reader [crosscheck.py](crosscheck.py) independently enumerates matches in the 2,888 generated IDs plus the terminal decision, reconstructs the raw characters, decompresses and checks nine vectors and compares every score after each guard. It reproduces three matches. Two are at positions 864 and 865 and one is at 1995. All [24 deliberate faults](negative.txt) were rejected. The [grammar examples](grammar.txt) use the original strict expression on constructed strings. The counterfactual masks use saved history and one assumed ID only. No continuation under either legal token was observed.

## Offline reproduction

Use the repository root, Bash, Python 3.12.3 and standard GNU tools on little-endian Linux. The [inventory](inventory.txt) covers all changed paths including shared routing. [SHA256SUMS](SHA256SUMS) covers the immutable packet files except the digest list itself. The [original dependencies](offline-inputs.sha256) and [panel inputs](panel-inputs.sha256) identify prior files without copying them into this packet. The chair tested the following calculations in a separate Git archive. The tests extract the two guard functions from pinned source. They require neither a GPU nor the model weights.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES=""
co=docs/coordination/WP-0116
rd=docs/research/WP-0116
sha256sum --check --quiet "$co/offline-inputs.sha256"
sha256sum --check --quiet "$co/cpu.sha256"
sha256sum --check --quiet "$co/panel-inputs.sha256"
python3 -I -B "$rd/check116.py"
python3 -I -B "$rd/recount116.py" | cmp - "$co/summary.json"
for test in crosscheck grammar next_mask negative;do python3 -I -B "$co/$test.py" | cmp - "$co/$test.txt";done
(
for name in syntax spatial adaptive; do
 [[ $(grep -c '^```python$' "$rd/$name.md") -eq 1 ]]
 sed -n '/^```python$/,/^```$/p' "$rd/$name.md" | sed '1d;$d' | python3 -I -B -
 echo "$name example passed"
done
) | cmp - "$co/memos.txt"
sha256sum --check --quiet "$co/SHA256SUMS"
```

As an extra check, the chair also asked the original repetition function which IDs it would remove. In order the four answers were `[223]`, `[]`, `[]`, `[33415]`. The collector records writes and contains no scores.

```bash
python3 -I -B - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, 'docs/research/WP-0114')
from check114 import functions
guard, _ = functions()
class Collect(set):
    def __setitem__(self, ids, value):
        assert value == float('-inf')
        self.update(ids)
f = Path('docs/research/WP-0116/evidence/output-w62.json')
h = json.loads(f.read_bytes())['token_ids'][:1995]
for tail, expected in [([], [223]), ([14], []), ([201], []), ([223], [33415])]:
    got = sorted(guard(Collect(), h + tail, 35, 1024, set()))
    assert got == expected
    print(tail, got)
PY
```

The [brief](../../research/WP-0116/brief.pdf) is optional for verification. In a scratch copy with the existing WP-0099 document tools, `python3 -I -B "$co/brief.py"` regenerated it byte for byte. The chair checked both rendered pages with `pdfinfo`, `pdftotext -layout` and `pdftoppm -r 90 -png`. The six PDF links point to ff6dc149d92d41b09eb07670eb2be5d77b31b68e. The Downloads copy has SHA-256 `e54d04c62e9d78898ace2b6db615745af27ff458fa811f2e65cc1b22d572901c`.

## Disposition

The measured decision is resolved. The previous recovery criterion remains failed. Test syntax on saved prefixes and controls before proposing any further run. Spatial separation and immediate divergence are competing checks if valid headers still admit a bad trajectory. No additional decoder intervention, performance test, general recovery claim, full-register run or production release follows.
