# WP-0115 / 007 · The missing comparison on page 186

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0115/007_2026-12-29_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /007](https://github.com/jackgumpe/eledgercare/blob/a4689233909685fec1822300f322e93e9ffdbcfa/INDEX.md#L2792) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-29T18:39:49Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0115-causality` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w115-causality` |
| Base revision | `a4689233909685fec1822300f322e93e9ffdbcfa` |
| Deliverable revision | `7180124469926c78024c8f0723af8b50f6aa67ef` |
| Previous report | None from this author in WP-0115 |
| Related work | I authored [WP-0113 /003 clocks](https://github.com/jackgumpe/eledgercare/blob/acecab7c2e76358a8321e5658a0c14c1c3fcda47/docs/agent-reports/eld-decoder-discovery/WP-0113/003_2026-12-29_implementation_eld-decoder-discovery.md), WP-0112 /003 decoding and earlier WP-0105 through WP-0111 /003 work. I did not author this worker, scorer or guard instrumentation. |
| Status | ready-for-review |
| Next owner | eld-math-reviewer /003 then eld-coordinator |

## Summary

The page 186 header contains a second comma. The only repetition exclusion at this position is space. Both a necessary change of winner and an unchanged winner fit the observed choice. No local score comparison survives. The four-window endpoint failed. This is an author diagnosis of the existing records.

## Objective and acceptance criteria

The [diagnosis assignment](../../../coordination/WP-0115/diagnosis.md) requests two compatible mechanisms, an exact discriminator, a boundary and a stopping rule. Use the same records only. No new continuation or policy selection.

## Change inventory

| Action | Path or external resource | Effect |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0115/causality.md` | Evidence, one-step argument and executable examples |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0115/007_2026-12-29_research_eld-decoder-discovery.md` | Author checks and provenance |
| Temporary | `~/eLedgerCare-Speed/WP-0115/causality` | Mode 0700 scratch root. Selected committed dependencies for two offline checks were automatically removed. |
| Corrected scratch path | `~/eLedgerCare-Speed/WP-0115/discovery` | My first temporary extraction used the earlier packet's key in error. Its temporary directory was automatically removed. I confirmed the root creation time and removed my empty root with `rmdir`. |

No shared, historical or product files changed. No GPU, live model, services, installations or push.

## Decisions and rationale

The w62 prefixes first differ at 864. Comparing the first 71 page-local IDs controls the visible opening but leaves previous pages and absolute positions unequal. Under the pinned greedy rule, all alternatives except 223 already lose to 14 after tie-breaking. A change requires a strict advantage for 223 over 14 before the repetition step. Page three leaves EOS eligible. This conclusion follows from the [native guard source](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L624) and the [captured settings](../../../research/WP-0115/evidence/output-w62.json). The helper records vectors only at the [registered positions](../../../research/WP-0115/tap115.py). Constructed examples demonstrate nonidentification from these observations. They make no claim that multiple outputs are possible for a single fully specified deterministic execution.

## Verification

The branch began clean. The following checks ran on the frozen memo. Use private scratch and confirm source identities before adapting the HEAD check in an integrated checkout.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0115/causality"
set -eo pipefail
base=a4689233909685fec1822300f322e93e9ffdbcfa
memo=7180124469926c78024c8f0723af8b50f6aa67ef
test "$(git rev-parse HEAD)" = "$memo"
git diff --check "$base" "$memo"
git diff --name-status "$base" "$memo"
python3 -I -B -S - <<'PY'
from pathlib import Path
memo = Path("docs/research/WP-0115/causality.md").read_text()
exec(memo.split("```python\n")[1].split("```")[0])
PY
python3 -I -B -S - <<'PY'
import ast, hashlib, json, struct
from pathlib import Path
src = Path('research/astra/sources/hf-modeling_unlimitedocr.py.txt').read_bytes()
assert hashlib.sha256(src).hexdigest() == 'f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f'
names = {'_uocr_no_repeat_ngram', '_uocr_page_count_guard'}
defs = [n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name in names]
ns = {}
exec(compile(ast.Module(body=defs,type_ignores=[]),'guards','exec'),ns)
class Scores(list):
    def __setitem__(self, key, value):
        for i in key if type(key) == list else [key]:
            super().__setitem__(i,value)
d = Path('docs/research/WP-0115/evidence')
ids = json.loads((d/'output-w62.json').read_bytes())['token_ids']
h = ids[:1995]
print('prefix', hashlib.sha256(struct.pack('<1995I',*h)).hexdigest())
for value in (3,4,5):
    scores = Scores([0.0]*129280)
    scores[223],scores[14] = value,4
    raw = scores.copy()
    ns['_uocr_no_repeat_ngram'](scores,h,35,1024,set())
    mid = scores.copy()
    assert [i for i,(a,b) in enumerate(zip(raw,mid)) if a!=b] == [223]
    state = dict(scanned=0, page_len=0, marker_cum=0)
    ns['_uocr_page_count_guard'](scores,h,3,128827,1,20000,state)
    assert state == dict(scanned=1995, page_len=70, marker_cum=3)
    assert scores == mid and scores[223] == -float("inf") and scores.index(max(scores))==14
    assert raw.index(max(raw))==(223 if value>4 else 14)
print(state)
PY
git status --porcelain
set -e
mkdir -m 700 -p "$TMPDIR"
python3 -I -B -S - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import os, subprocess, sys
paths = """docs/coordination/WP-0113/mechanism.json
docs/coordination/WP-0065/inputs.json
workers/local_ocr/manifests/model-files.json
docs/research/WP-0015/astra/formats.py
docs/research/WP-0016/engine/g0_telemetry.py
docs/research/WP-0109/clock109.py
docs/research/WP-0115/recovery115.py
docs/research/WP-0113/register.pdf
docs/research/WP-0113/truth.json""".split()
paths += ["workers/local_ocr/local_ocr/"+k+".py" for k in ("__init__", "protocol", "verify_runtime", "env_guard")]
for packet,files in [(66,"audit prepare"),(86,"inputs headings fixture"),(113,"register113 fixture113 raw113")]:
    paths += [f"docs/research/WP-{packet:04}/{k}.py" for k in files.split()]
paths += [f"docs/research/WP-{n:04}/protocol{n}.py" for n in (105,107,108,109,110,111,113)]
paths += [f"docs/research/WP-{n:04}/evidence/{k}-w{w:02}.json"
          for n in (114,115) for k in ("output","scores") for w in (2,23,42,62)]
root = Path("docs/coordination/WP-0115")
paths += [str(root/name) for name in ("crosscheck.py","endpoint.py","summary.json","recovery.json","pieces.json")]
with TemporaryDirectory(dir=os.environ["TMPDIR"]) as scratch:
    for name in paths:
        target = Path(scratch)/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(subprocess.check_output(["git","show","HEAD:"+name]))
    for k in ("crosscheck","endpoint"):
        data = subprocess.check_output([sys.executable,"-I","-B","-S",Path(scratch)/root/(k+".py")])
        assert data == (root/(k+".txt")).read_bytes()
        print(k, data.splitlines()[-1])
PY
git status --porcelain
```

The memo printed `5 14 223`, `3 14 14` and `4 14 14` in order of example space score, guarded winner and unguarded winner. Extracting the original two Python guard functions confirmed a sole mask on 223 and no further change. Reconstructed state was 1,995 IDs scanned, 3 markers, page length 70. The prefix digest over little-endian uint32 IDs was `7e51275969d489d92c512fd97e7417294f1042d60d39cfaa1e7cdfc480aa37de`. The diff contained only the memo. Whitespace and status checks passed.

Initial direct invocations of `python3 -I -B -S docs/coordination/WP-0115/crosscheck.py` and `python3 -I -B -S docs/coordination/WP-0115/endpoint.py`, each piped to `diff -u` against its sibling text file, stopped on missing sparse dependencies `WP-0113/mechanism.json` and `protocol111`. A temporary extraction first reproduced the crosscheck but omitted `local_ocr.env_guard` for the endpoint. The complete extraction above restored only committed bytes to private temporary storage. Both checks then matched their archived receipts byte for byte. The crosscheck covered 11,545 generated IDs and four final decisions. The endpoint reported control true, recovery false, restored pages 67, 124 and 184 and regressed page 186.

## Review map

Inspect [the memo diff](https://github.com/jackgumpe/eledgercare/compare/a4689233909685fec1822300f322e93e9ffdbcfa...7180124469926c78024c8f0723af8b50f6aa67ef), [frozen diagnostics](https://github.com/jackgumpe/eledgercare/tree/02265527f23ffbf6a2a0952a0748f94c59439f96/docs/coordination/WP-0115) and [w62 trial receipt](../../../research/WP-0115/evidence/trial-3.json). Check the 1,024-ID floor, marker count, tie direction and separation of measured and constructed scores.

## Risks, disagreements, and unfinished work

The conclusion assumes a finite pre-mask vector, faithful native calls and first-index argmax. The comparison bit was never captured at position 1995. Its absence prevents a local causal verdict even though the exclusion is reconstructible. Page recovery after an alternative choice also remains unknown. No subsequent decode or policy was tested.

## Handoff

Chair publication and remote verification are pending. /003 assesses the inference before chair synthesis.
