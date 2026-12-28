# WP-0106 / 002 · Distinguishing six projection orders

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0106/002_2026-12-28_research_eld-decoder-systems.md`
- **Sequence** [INDEX /002](https://github.com/jackgumpe/eledgercare/blob/413f736c267f4614aaf9597f29f3bf8cd7c94e74/INDEX.md#L2662) and [assignment](../../../coordination/WP-0106/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Codex and session ID exposed. Actual backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library
- **Publisher** Local commits by author. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-28T09:12:26Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0106-reduction` in `/home/eledgercare/dev/eledgercare-worktrees/w106-systems`
- **Base** `413f736c267f4614aaf9597f29f3bf8cd7c94e74`
- **Deliverable** `6907b7d4935e9dc43bf5a5470bd83a5099e7e5be`
- **Previous report** None by this author in WP-0106
- **Related** [WP-0105 /002](https://github.com/jackgumpe/eledgercare/blob/b4e5351429f1b419fb6637f982fbdc7dda47370b/docs/agent-reports/eld-decoder-systems/WP-0105/002_2026-12-28_implementation_eld-decoder-systems.md), my grid, and [WP-0105 /006](https://github.com/jackgumpe/eledgercare/blob/a72024b3b49eae2c2aae133124898bcc2a6b154f/docs/agent-reports/eld-coordinator/WP-0105/006_2026-12-28_verification_eld-coordinator.md), chair evidence
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /005 and `eld-math-reviewer` /006

## Summary

Five constructed BF16 output words distinguish six possible accumulation orders at both widths. Test the singleton reference first. The original order and the cause of the failure remain unknown. I authored the prior slot design and kernel. This is author verification. I did not consult current peers.

## Objective and acceptance criteria

Compare fully custom Triton projection models, specify their operations and storage, give reproducible discriminating probes and define rejection and timing rules without running kernels.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | [docs/research/WP-0106/reduction.md](../../../research/WP-0106/reduction.md) | Striped, streaming and chunked dot products, witnesses, costs and decision |

Only the report path above follows in the metadata commit. No external resources changed.

## Decisions and rationale

In 290 real rounds down changed despite identical gate, up, SiLU and product words. Among these, only 16 showed a final difference. Separate the input widths, require all seven stages and test data addressing independently. The five probes straddle the exact same BF16 midpoint as the first recorded mismatch. They cannot reconstruct its operands.

## Verification

Executed on the clean frozen deliverable above.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES=''
sed -n '/^```python$/,/^```$/p' docs/research/WP-0106/reduction.md | sed '1d;$d' | python3 -I -B
python3 -I -B docs/research/WP-0105/crosscheck.py | diff - docs/coordination/WP-0105/crosscheck.txt
python3 -I -B - <<'PY'
import json
from pathlib import Path
path = Path("docs/research/WP-0105/evidence/trial-6.json")
data = json.loads(path.read_bytes())
real = [(r["rows"], r["variants"]["grid"][1]) for k, r in data["cases"].items()
        if k.startswith(("w09-", "w02-"))]
assert (len(real), sum(any(v) for _, v in real)) == (2070, 1951)
clean = [(n, v) for n, v in real if not any(v[:4])]
bad = [(n, v) for n, v in clean if v[4]]
assert (len(clean), len(bad), sum(v[6] > 0 for _, v in bad)) == (409, 290, 16)
assert [sum(n == 1 for n, _ in group) for group in (clean, bad)] == [220, 130]
assert data["cases"]["forced-one"]["variants"]["grid"][1] == [2,0,2,2,3,0,0]
assert data["bank_bytes"] == 420 * 2**20
assert 6 * 3 * 896 * 1280 * 2 == 39.375 * 2**20
print("trial-6 and memory checks passed")
PY
git diff --check 413f736c267f4614aaf9597f29f3bf8cd7c94e74 HEAD
git status --short --branch
```

Both widths printed `10010 11011 00000 00010 11110 11111`. Saved crosscheck diff empty. The trial and memory assertions passed. Git whitespace and status checks were clean.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/413f736c267f4614aaf9597f29f3bf8cd7c94e74...6907b7d4935e9dc43bf5a5470bd83a5099e7e5be), especially `tree`, `digit`, the probe table and the stage counts against [trial 6](../../../research/WP-0105/evidence/trial-6.json). [Trial 7](../../../research/WP-0105/evidence/trial-7.json) contains no grid timings.

## Risks, disagreements, and unfinished work

No GPU, checkpoint, compilation, model, timing or integration work. The arithmetic tests cover the stated normal products and rounding assumptions. A different tree can share the same five words. Compiler lowering, native order and actual traffic are open. No disagreement arose.

## Handoff

Reviewers should reconstruct the arithmetic and assess pairing, storage and launch assumptions on the integrated study. The chair retains all publication and release decisions.
