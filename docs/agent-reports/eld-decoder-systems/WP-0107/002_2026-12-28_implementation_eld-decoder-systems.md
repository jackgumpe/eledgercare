# WP-0107 / 002 · Singleton and grid arithmetic probes

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0107/002_2026-12-28_implementation_eld-decoder-systems.md`
- **Sequence** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/9f267ff1a7008d49f8c89f40394423a0d47ba5ae/INDEX.md#L2677) and [assignment](../../../coordination/WP-0107/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and session ID were exposed. Actual backend and applied effort were not independently exposed.
- **Environment** Linux shell, WP-0066 Python 3.12.10, PyTorch 2.13.0+cu130, Triton 3.7.1
- **Publisher** Local commits by author. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T09:53:33Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0107-arithmetic` in `/home/eledgercare/dev/eledgercare-worktrees/w107-systems`
- **Base** `9f267ff1a7008d49f8c89f40394423a0d47ba5ae`
- **Deliverable** `bca450875246b6fb9b5c522f9459afbfdf44391b`
- **Previous report** None by this author in WP-0107
- **Related** [WP-0105 /002](https://github.com/jackgumpe/eledgercare/blob/b4e5351429f1b419fb6637f982fbdc7dda47370b/docs/agent-reports/eld-decoder-systems/WP-0105/002_2026-12-28_implementation_eld-decoder-systems.md) and [WP-0106 /002](https://github.com/jackgumpe/eledgercare/blob/53cef1958457b0822a9a5aeeef9f31f63c5b0ed0/docs/agent-reports/eld-decoder-systems/WP-0106/002_2026-12-28_research_eld-decoder-systems.md), my prior slot kernel and reduction proposal
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` /004

## Summary

The diagnostic records 22 probes at every output in six slots, twice per arm at both projection shapes. Author checks passed on CPU. The frozen grid and the native CUDA projection have no new measurements.

## Objective and acceptance criteria

Compare native width-one linear calls with frozen `slot._linear` on a disposable singleton fixture. Preserve exact BF16 words and reveal unmatched signatures, instability and spatial variation. Check rotations, controls and encoding offline. Keep the JSON result under 1 MiB and target under 60 seconds on the separately released device run.

## Change inventory

| Action | Exact path or resource | Change |
| --- | --- | --- |
| Added | [docs/research/WP-0107/arithmetic107.py](../../../research/WP-0107/arithmetic107.py) | `run`, fixtures, rotation, capture and word summaries |
| Added | [docs/research/WP-0107/arithmetic107_test.py](../../../research/WP-0107/arithmetic107_test.py) | `ArithmeticTests` offline tests |
| Created locally | `~/eLedgerCare-Speed/WP-0107/systems` | Private temporary and cache directories, retained locally |

Only the report path above follows in the metadata commit.

## Decisions and rationale

The [study](../../../research/WP-0106/README.md) and [review decisions](../../../coordination/WP-0106/decision.md) specify the arithmetic hypotheses. With input width K, use one fresh 140 MiB BF16 weight bank per shape. Gate and up share one shape test (K = 1280). Down gets independent all-ones slot inputs (K = 896). Use the original forced-one route including expert 4 in slot 2. Each turn writes the same matrix to all six selected experts to reveal variation. This cannot distinguish substitutions among those identical matrices. The separate address test is essential.

Within a group of size M, output n on turn t sees probe (n + t) modulo M. The inverse uses (probe − n) modulo M, so every output receives each probe exactly once per repeat. The two shapes together require 88 grid calls and 528 singleton linear calls. Device writes use the calling stream and the observer reads back one signed-word tensor per shape after all turns.

For each input width, base64 decode `words`, zlib decompress and read little-endian unsigned 16-bit BF16 patterns in C order. The axes are arm (native, grid), repeat (2), probe (22), slot (6) and output (896 or 1280). Zero-based probes 0–11 follow the study. Probes 12–14 follow the high-column review order. Probes 15–18 expect nearest-even words `3f80 3f82 bf80 bf82`. Probe 19 is the original five-term witness. Probes 20–21 are single +1 and −1 at the final input column.

`panel12` partitions slot-output positions into stable known, stable unknown and unstable using only the first twelve exact words. For each probe `repeat_changes` counts differing slot-output positions. `slot_variation` counts repeat-output positions with slot disagreement and `output_variation` counts repeat-slot positions with output disagreement. `off_code` counts all words outside the probe's allowed set. `word_mismatches` counts arm disagreements over repeats, slots and outputs.

## Verification

Executed on the clean frozen commit above.

```bash
set -euo pipefail
private="$HOME/eLedgerCare-Speed/WP-0107/systems"
venv="$HOME/eLedgerCare-Speed/WP-0066/venv"
umask 077
mkdir -p "$private"/{tmp,triton,torch,xdg,cuda}
export CUDA_VISIBLE_DEVICES='' TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/xdg" TRITON_CACHE_DIR="$private/triton" TRITON_HOME="$private" TORCH_HOME="$private/torch" TORCHINDUCTOR_CACHE_DIR="$private/torch/inductor" CUDA_CACHE_PATH="$private/cuda" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$venv/bin/python" -I -B docs/research/WP-0107/arithmetic107_test.py
git diff --check 9f267ff1a7008d49f8c89f40394423a0d47ba5ae HEAD
git status --short --branch
"$venv/bin/python" -I -B - <<'PY'
import base64, json, sys, zlib
sys.path[:0] = ["docs/research/WP-0107", "docs/research/WP-0105"]
import torch
import arithmetic107 as a
g = torch.Generator().manual_seed(107)
total = 0
for n in (896, 1280):
    x = torch.randint(2, (2, 2, 22, 6, n), generator=g, dtype=torch.int32)
    x[:, :, :5] += 0xbd30
    x[:, :, 5:15] *= 0x3f80
    x[:, :, 19] += 0xbd30
    for i, w in zip((15,16,17,18,20,21), (0x3f80,0x3f82,0xbf80,0xbf82,0x3f80,0xbf80)):
        x[:, :, i] = w
    data = a._record(x.to(torch.int16))
    raw = zlib.decompress(base64.b64decode(data["words"], validate=True))
    assert len(raw) == 2*x.numel()
    assert torch.equal(torch.frombuffer(bytearray(raw), dtype=torch.uint16).to(torch.int32), x.flatten())
    for name in a.ARMS:
        s = data["summary"][name]
        assert sum(s["off_code"]) == 0 and sum(s["panel12"].values()) == 6*n
    total += len(json.dumps(data))
print("Two records", total, "bytes")
assert total+1024 < 2**20 and not torch.cuda.is_initialized()
PY
```

All three tests passed in 1.286 seconds. The CPU test used full-size synthetic matrices and native CPU calls with a marked substitute for the GPU grid in the observer test only. It checked both rotations and repeats, the original model signatures and controls. Injecting a NaN payload, stable negative zero and odd-midpoint truncation produced four flagged words and two changed repeats. The randomized check round-tripped 1,148,928 words from two records totaling 222,737 JSON bytes. CUDA initialization stayed false. Git status and whitespace checks were clean.

## Review map

Inspect the [source diff](https://github.com/jackgumpe/eledgercare/compare/9f267ff1a7008d49f8c89f40394423a0d47ba5ae...bca450875246b6fb9b5c522f9459afbfdf44391b), especially `_probes`, `_observe`, `_unrotate` and `_summary`. Reconstruct per-coordinate responses directly from the encoded words.

## Risks, disagreements, and unfinished work

No GPU, model, timing or integration work. The 60-second target and device results remain open. If corrupted output compresses poorly enough to exceed the size cap, the observer raises an explicit error. Final words alone cannot identify pre-store precision or prove a unique summation order. No disagreement arose.

## Handoff

`eld-owner-probe` /004 should review the integrated source, device lifetime and controls before any chair release. The chair should test held-out columns separately from the initial signature and retain unknowns and repeat differences.
