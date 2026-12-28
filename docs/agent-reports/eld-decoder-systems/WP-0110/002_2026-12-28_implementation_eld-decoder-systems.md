# WP-0110 / 002 · Per-slot down arithmetic

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0110/002_2026-12-28_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/b9ff093ece8f9535a89f081b002c1fc7584578db/INDEX.md#L2717) and [assignment](../../../coordination/WP-0110/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and session ID exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, WP-0066 Python 3.12.10, PyTorch 2.13.0+cu130, Triton 3.7.1
- **Publisher** Author committed locally. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T18:23:35Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0110-arithmetic` in `/home/eledgercare/dev/eledgercare-worktrees/w110-systems`
- **Base** `b9ff093ece8f9535a89f081b002c1fc7584578db`
- **Deliverable** `02348e26393c04418ebe090a9dd1b99301290e3e`
- **Previous report** None by this author in WP-0110
- **Related** [WP-0107 /002](https://github.com/jackgumpe/eledgercare/blob/a03e6a4d3903344f628c3393a69cdf0e279eabc6/docs/agent-reports/eld-decoder-systems/WP-0107/002_2026-12-28_implementation_eld-decoder-systems.md) and [WP-0108 /002](https://github.com/jackgumpe/eledgercare/blob/51ad0f493364171220c503f997e2ec14ba471e49/docs/agent-reports/eld-decoder-systems/WP-0108/002_2026-12-28_implementation_eld-decoder-systems.md), my prior panel and gate probes
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The two predicted orders differ on five of the 22 earlier probes and 2,748 of 4,096 new triples. Five CPU tests passed. I authored the previous grid and diagnostic probes. This is author verification independent of the new kernel source.

## Objective and acceptance criteria

Test down on 896 inputs and 1,280 outputs for both row counts. Compare every native and candidate word to an independently computed expectation. Preserve scientific failures, reject damaged evidence and support verification without Torch.

## Change inventory

| Added path | Purpose |
| --- | --- |
| [docs/research/WP-0110/probes110.py](../../../research/WP-0110/probes110.py) | `run(device, launch)`, `verify(record)` and `precheck()` |
| [docs/research/WP-0110/probes110_test.py](../../../research/WP-0110/probes110_test.py) | CPU simulation, archived tree comparison and fault injection |
| `~/eLedgerCare-Speed/WP-0110/systems` | Private temporary and cache directories retained locally |

Only this report follows in the metadata commit.

## Decisions and rationale

The [prior order definitions](../../../research/WP-0107/findings.md) apply at width 896. Seed 110 draws triples excluding 19,096 unordered sets from the prior training, held and panel queries. All three unit placements test whether the two large terms cancel first. Twenty-two turns rotate the old panel through every output. Ten more cover the 12,288 placements and 512 zero pads. A second pass shifts each result one position within its 16-output tile.

Product slot q = 6r + s receives a vector of 2^q values for zero-based row r and slot s. These exact positive scales preserve rounding on the finite normal probes and keep zero positive. Even when row 1 reverses the route, slots 0 and 11 use different products for expert 3. Native receives one [1,896] slice per slot.

Decode `words` with base64 then zlib. Read little-endian BF16 words in C order for R = 1 then 2, each [2,32,2,R,6,1280] for repeat, turn, native/custom, row, slot and output. The verifier recomputes both fault counts, pairwise disagreements and first fault from the tape.

## Verification

Executed on the clean frozen deliverable with private scratch.

```bash
set -euo pipefail
private="$HOME/eLedgerCare-Speed/WP-0110/systems"
venv="$HOME/eLedgerCare-Speed/WP-0066/venv"
umask 077
mkdir -p "$private"/{tmp,triton,torch,xdg,cuda}
export CUDA_VISIBLE_DEVICES='' TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/xdg" TRITON_CACHE_DIR="$private/triton" TRITON_HOME="$private" TORCH_HOME="$private/torch" TORCHINDUCTOR_CACHE_DIR="$private/torch/inductor" CUDA_CACHE_PATH="$private/cuda" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$venv/bin/python" -I -B docs/research/WP-0110/probes110_test.py
"$venv/bin/python" -I -B -S - <<'PY'
import sys
sys.path[:0] = ["docs/research/WP-0110", "docs/research/WP-0107"]
import probes110 as p
print(p.precheck())
rows, digest = p._fixtures()
assert len(rows) == 22+4096*3+1
record = p._record(bytes(p.RAW_BYTES), rows, digest)
summary = p.verify(record)
assert not summary["passed"] and "torch" not in sys.modules
print(len(p._excluded()), summary)
PY
"$venv/bin/python" -I -B -S - <<'PY'
import base64, json, struct, subprocess, sys, zlib
sys.path[:0] = ["docs/research/WP-0110", "docs/research/WP-0107"]
import probes110 as p
ref = "b9ff093ece8f9535a89f081b002c1fc7584578db:docs/research/WP-0107/evidence/trial-7.json"
panel = json.loads(subprocess.check_output(["git", "show", ref]))["widths"]["896"]
tape = zlib.decompress(base64.b64decode(panel["words"], validate=True))
predicted = b"".join(struct.pack("<H", p._predict(row, old))*(6*1280)
                     for old in (False, True) for _ in range(2) for row in p._panel())
assert predicted == tape
print("WP-0107 panel words matched",len(tape)//2)
PY
git diff --check b9ff093ece8f9535a89f081b002c1fc7584578db HEAD
git status --short --branch
```

Five tests passed in 12.868 seconds. The CPU simulation supplied both arms, yielding 491,520 singleton and 983,040 paired words per arm in 277,112 JSON bytes. Independent archived topologies confirmed all fresh predictions. The two models reproduced all 675,840 archived width-896 panel words. Wrong-slot copying and identical negative-zero errors failed. Malformed records raised errors. With site packages disabled the all-zero tape failed at the first word. Git checks were clean.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/b9ff093ece8f9535a89f081b002c1fc7584578db...02348e26393c04418ebe090a9dd1b99301290e3e), especially `_excluded`, `_predict`, `_capture` and `_summary`. Include WP-0107 on the verifier import path.

## Risks, disagreements, and unfinished work

No GPU, model or candidate kernel execution. The 90-second device target remains unmeasured. An evidence size of 1 MiB or greater raises a resource error. Uniform product coordinates cannot identify every column substitution. The address sweep and complete seven-stage audit remain necessary.

## Handoff

`eld-owner-probe` /004 should review the integrated call site, stream and memory assumptions. The chair retains release and publication.
