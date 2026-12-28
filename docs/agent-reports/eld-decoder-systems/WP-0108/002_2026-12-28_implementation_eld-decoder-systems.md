# WP-0108 / 002 · Fresh cancellation tests for the gate

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0108/002_2026-12-28_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/d51c70ee175d655f7e16c2907d323e2e17914294/INDEX.md#L2691) and [assignment](../../../coordination/WP-0108/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and session ID exposed. Actual backend and applied effort not independently exposed.
- **Environment** Linux shell, WP-0066 Python 3.12.10, PyTorch 2.13.0+cu130, Triton 3.7.1
- **Publisher** Local commits by author. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T16:09:55Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0108-probes` in `/home/eledgercare/dev/eledgercare-worktrees/w108-systems`
- **Base** `d51c70ee175d655f7e16c2907d323e2e17914294`
- **Deliverable** `f52f935bcc22b85c5b427897971e35e6691beab6`
- **Previous report** None by this author in WP-0108
- **Related** [WP-0107 /002](https://github.com/jackgumpe/eledgercare/blob/a03e6a4d3903344f628c3393a69cdf0e279eabc6/docs/agent-reports/eld-decoder-systems/WP-0107/002_2026-12-28_implementation_eld-decoder-systems.md), my arithmetic panel, and [WP-0107 /006](https://github.com/jackgumpe/eledgercare/blob/54d3e1ea924a3cb18a81adb8bbe5a52bbc18a6a1/docs/agent-reports/eld-coordinator/WP-0107/006_2026-12-28_verification_eld-coordinator.md), chair evidence
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The old grid prediction differs from the proposed order on four prior probes and 2,678 of 4,096 new triples. These are offline predictions. I authored the earlier grid and panel. This is author verification independent of the new kernel source.

## Objective and acceptance criteria

Challenge both row counts with the previous 22 probes at every output and all three unit placements on fresh triples. Check exact native and candidate BF16 words against the 32-stripe prediction, including repeats and padding. Preserve scientific failures and reject damaged evidence.

## Change inventory

| Added path or resource | Purpose |
| --- | --- |
| [docs/research/WP-0108/probes108.py](../../../research/WP-0108/probes108.py) | `run(device, launch)`, fixtures and Torch-free `verify(record)` |
| [docs/research/WP-0108/probes108_test.py](../../../research/WP-0108/probes108_test.py) | CPU tests of predictions, observer and fault handling |
| `~/eLedgerCare-Speed/WP-0108/systems` | Private temporary and cache directories retained locally |

Only the report path follows in the metadata commit.

## Decisions and rationale

The [prior arithmetic definitions](../../../research/WP-0107/findings.md) apply. The verifier replays both adaptive width-1,280 traces, excluding training, holdouts and prior cancellation probes by unordered column set. Seed 108 selects new triples. The two large terms ±2²⁶ cancel exactly or absorb the unit before cancellation. Predictions round each addition to FP32 and the final value to nearest-even BF16.

Turn t below 22 assigns output n probe (t + n) modulo 22 before shifting each 16-output tile by the expert’s original slot plus repeat number. This is a permutation and moves each probe by one lane on repeat. The remaining 14 turns contain 12,288 fresh placements plus 256 zero outputs. Row two reverses expert order and doubles the input. Scaling commutes with rounding here because all nonzero results remain normal and finite.

Decode `words` with base64 then zlib. Read little-endian BF16 words in C order for R = 1 then 2 with shape [2,36,2,R,6,896] for repeat, turn, native/custom, row, slot and output. The verifier checks the payload and triple hashes, length, schema, first fault and counts. Agreement between two wrong results fails.

## Verification

The initial isolated test at `96fd2e6284fb0fd1ca9b54beee141aacc3bc199a` could not import `slot` through the old panel. I added WP-0105 to the test path and ran the following checks on the clean frozen deliverable.

```bash
set -euo pipefail
private="$HOME/eLedgerCare-Speed/WP-0108/systems"
venv="$HOME/eLedgerCare-Speed/WP-0066/venv"
umask 077
mkdir -p "$private"/{tmp,triton,torch,xdg,cuda}
export CUDA_VISIBLE_DEVICES='' TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/xdg" TRITON_CACHE_DIR="$private/triton" TRITON_HOME="$private" TORCH_HOME="$private/torch" TORCHINDUCTOR_CACHE_DIR="$private/torch/inductor" CUDA_CACHE_PATH="$private/cuda" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$venv/bin/python" -I -B docs/research/WP-0108/probes108_test.py
"$venv/bin/python" -I -B -S - <<'PY'
import sys
sys.path[:0] = ["docs/research/WP-0108", "docs/research/WP-0107"]
import probes108 as p
rows, digest = p._fixtures()
assert len(rows) == 22+4096*3+1
record = p._record(bytes(p.RAW_BYTES), rows, digest)
summary = p.verify(record)
assert not summary["passed"] and "torch" not in sys.modules
print(len(p._excluded()), digest, summary)
PY
git diff --check d51c70ee175d655f7e16c2907d323e2e17914294 HEAD
git status --short --branch
```

Four tests passed in 7.650 seconds. A CPU simulation supplied both arms in 144 launches and checked 387,072 singleton and 774,144 paired words per arm. The record occupied 278,054 JSON bytes. The independent archived trees confirmed every fresh label. Corrupted records were rejected. Identical erroneous negative zeros failed both arms. With site packages disabled the all-zero fixture failed at the first word as intended. The prior exclusion set had 27,831 triples. Git checks were clean.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/d51c70ee175d655f7e16c2907d323e2e17914294...f52f935bcc22b85c5b427897971e35e6691beab6), especially `_excluded`, `_predict`, `_capture` and `_summary`. Keep WP-0107 on the verifier import path.

## Risks, disagreements, and unfinished work

No model, GPU or candidate kernel access. The device runtime target and actual arithmetic remain open. An evidence size of 1 MiB or greater raises a resource error. Matching these finite probes cannot establish universal equivalence. No disagreement arose.

## Handoff

`eld-owner-probe` /004 should verify the integrated launch, lifetime and controls. The chair retains release and publication.
