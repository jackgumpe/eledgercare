# WP-0111 / 002 · Native histories at all routed layers

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0111/002_2026-12-28_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/47ea1cb6c4e6d14bb435fa328260aac2dd839118/INDEX.md#L2731) and [assignment](../../../coordination/WP-0111/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and session ID exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, WP-0066 Python 3.12.10, PyTorch 2.13.0+cu130, Triton 3.7.1
- **Publisher** Author committed locally. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T19:44:53Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0111-capture` in `/home/eledgercare/dev/eledgercare-worktrees/w111-systems`
- **Base** `47ea1cb6c4e6d14bb435fa328260aac2dd839118`
- **Deliverable** `f893509b5035971d317c594ca37df8b255a46a65`
- **Previous report** None by this author in WP-0111
- **Related** [WP-0110 /002](https://github.com/jackgumpe/eledgercare/blob/cb9ac46b29a328c8a8e8a725474ddf5e0828aac9/docs/agent-reports/eld-decoder-systems/WP-0110/002_2026-12-28_implementation_eld-decoder-systems.md), my prior down probes, and [WP-0110 /006](https://github.com/jackgumpe/eledgercare/blob/b9b26fbfbc9c0af66c486aae659fa0057e2ab41e/docs/agent-reports/eld-coordinator/WP-0110/006_2026-12-28_verification_eld-coordinator.md)
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The new observer matched all five legacy fields in side-by-side synthetic CPU tests. It supplies a replay window and three tensor hashes per routed layer. This is author verification. I also authored the earlier grid and arithmetic diagnostics.

## Objective and acceptance criteria

Preserve every original route, prompt count and layer-1 pin. Capture each native input, gate IDs and weights, and final MLP output without changing model storage. Reject inconsistent histories, retain only needed rows and verify ledger structure without Torch.

## Change inventory

| Added path | Purpose |
| --- | --- |
| [docs/research/WP-0111/observe111.py](../../../research/WP-0111/observe111.py) | `Observer.listen`, `Observer.finish` and `verify` |
| [docs/research/WP-0111/observe111_test.py](../../../research/WP-0111/observe111_test.py) | Synthetic compatibility, snapshot, fault and ledger tests |
| `~/eLedgerCare-Speed/WP-0111/systems` | Private temporary and cache directories retained locally |

Only the report follows in the metadata commit.

## Decisions and rationale

Hooks require one gate between each MLP entry and exit. Prefill is counted once per layer and its tensors are discarded. Decode data is copied into 128-row blocks on the caller’s stream. Finish checks twelve equal graph counts and the original round indexing, compacts one layer at a time, then releases its blocks. Each row per layer takes 5,192 bytes for two 1,280-element BF16 vectors, six int64 IDs and six FP32 weights. The two prior histories imply a final device tensor payload of 198,121,528 bytes before allocator overhead or transient copies.

`windows[1..11]` contains the original indices, x, IDs, weights and y tuple. The ledger keeps `ids`, `prompts`, `x`, `y` and `weights`. The twelve prompt counts represent eleven gates and the first MLP boundary. The additional `layers` list holds ordered hashes of x, y and weights. Its digest uses compact sorted-key JSON. The prior pins authenticate layer 1 only. The new digest checks internal consistency for the other ten layers.

## Verification

Executed on the clean frozen deliverable with private scratch.

```bash
set -euo pipefail
private="$HOME/eLedgerCare-Speed/WP-0111/systems"
venv="$HOME/eLedgerCare-Speed/WP-0066/venv"
umask 077
mkdir -p "$private"/{tmp,triton,torch,xdg,cuda}
export CUDA_VISIBLE_DEVICES='' TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/xdg" TRITON_CACHE_DIR="$private/triton" TRITON_HOME="$private" TORCH_HOME="$private/torch" TORCHINDUCTOR_CACHE_DIR="$private/torch/inductor" CUDA_CACHE_PATH="$private/cuda" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$venv/bin/python" -I -B docs/research/WP-0111/observe111_test.py
python3 -I -B -S - <<'PY'
from hashlib import sha256
import json, subprocess, sys
sys.path.insert(0, "docs/research/WP-0111")
import observe111 as observer
for case, n in (("w09", 246), ("w02", 3223)):
    path = f"47ea1cb6c4e6d14bb435fa328260aac2dd839118:docs/research/WP-0105/evidence/routes-{case}.json"
    prior = json.loads(subprocess.check_output(["git", "show", path]))
    fields = ("x", "y", "weights")
    layers = [{k: prior[k] for k in fields}]
    for i in range(2, 12):
        layers.append({k: sha256(f"synthetic-{case}-{i}-{k}".encode()).hexdigest() for k in fields})
    digest = sha256(json.dumps(layers, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    ledger = dict(prior, layers=layers, layers_sha256=digest)
    assert observer.verify(ledger, prior, n)["passed"]
    assert "torch" not in sys.modules
    print(case, 11*n, "route rows accepted")
print("Payload bytes", 5192*11*(246+3223))
PY
git diff --check 47ea1cb6c4e6d14bb435fa328260aac2dd839118 HEAD
git status --short --branch
```

Five tests passed in 0.637 seconds. All eleven synthetic windows worked with the legacy suite. Tests exercised 128 and 129 rows, source mutation, hook failures, invalid IDs, nonfinite data, missing captures and ledger corruption. The isolated verifier accepted the 2,706 short and 35,453 dense archived route rows with synthetic additional pins. Git checks were clean.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/47ea1cb6c4e6d14bb435fa328260aac2dd839118...f893509b5035971d317c594ca37df8b255a46a65) beside the [legacy observer and suite](../../../research/WP-0105/challenge105.py). Check hook pairing, block lifetimes, prompt exclusions and exact legacy field equality.

## Risks, disagreements, and unfinished work

No checkpoint, GPU or model execution. The observer assumes the native gate receives the same positional input object as the MLP. Real layer hashes, memory peaks and replay equality require separate qualification. No disagreement arose.

## Handoff

`eld-owner-probe` /004 should inspect the integrated capture and every layer’s replay checks. Release and publication remain with the chair.
