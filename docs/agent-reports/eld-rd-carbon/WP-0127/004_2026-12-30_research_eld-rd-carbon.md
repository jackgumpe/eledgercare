# WP-0127 / 004 · Immediate spacing on the register

- Report path `docs/agent-reports/eld-rd-carbon/WP-0127/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/INDEX.md#L2968) · [Assignment](../../../coordination/WP-0127/assignment.md)
- Category research · Author `eld-rd-carbon` · Unchanged publication assigned to `eld-coordinator`
- Native OpenAI Codex based on GPT-6 · Session `01a2c4fb-828a-7561-8a70-fc50c53c5c94` from `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. Actual serving variant and effective effort unexposed.
- Linux Bash · CPython 3.12.3 standard library · CPU · `2026-12-30T17:47:46Z`
- `jackgumpe/eledgercare` · `research/wp-0127-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w127-policy`
- Base `a2541c6052074c649d51a3cf9d0286cc1013af78`
- Deliverable `3fa553aad10591a83be8af6c4c12e2a6c3b685e6`
- Previous [WP-0126 /006](https://github.com/jackgumpe/eledgercare/blob/3849e8eeadbe1a7d7d388fbba37822abff207f3e/docs/agent-reports/eld-rd-carbon/WP-0126/006_2026-12-30_research_eld-rd-carbon.md) · Related [WP-0124 /003](https://github.com/jackgumpe/eledgercare/blob/756a40dffd824c8985a326417ad1ac7c21c61c02/docs/agent-reports/eld-coordinator/WP-0124/003_2026-12-30_verification_eld-coordinator.md)
- Status ready-for-review · Next owners `eld-coordinator` /003 for integration, `eld-owner-probe` /001 for independent source review and `eld-math-reviewer` /002 for results

## Summary

The adapter returns the original I object and reuses the exact verifier code on real register names. Seven offline tests passed. I authored the prior immediate decision and this binding. This is author verification.

## Objective and acceptance criteria

Preserve the original guards, prompt observation, event budget, snapshot and verdict. Require the worker's exact six trace fields and a matching w01 through w64 output. Exercise archived choices, path restoration and rejection of inconsistent evidence on CPU.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0127/spacing127.py` | Source binding, KEYS, Pieces, capture and verify |
| Added | `docs/research/WP-0127/spacing127_test.py` | Register, probe identity and adversarial checks |
| Added | `docs/research/WP-0127/spacing.md` | Invariant, example and evidence limits |

Only this report follows in the metadata commit. No persistent external effects.

## Decisions and rationale

The original verifier reads a global schedule for admission. A private function binding supplies the register schedule to the original code object without editing any shared schedule or case. The adapter adds the fixed I arm and empty discard list on a copy. Its source digest covers 15 files, including the separately loaded selector dependencies.

## Verification

At the deliverable above, `git status --short --branch` was clean. `git diff --check a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD` passed and `git diff --name-status a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD` showed exactly the three additions.

| Command | Actual result |
| --- | --- |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0127/spacing127_test.py` | Seven passed. All 64 historical stock names admitted. Empty event lists failed on the four dense histories. Replayed w02 at 236 and w62 at 864 and 865. All six WP-0124 I traces passed under their original names in the original verifier and failed register admission. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/immediate124_test.py` | Supplemental predecessor check initially failed four archived subcases because the sparse checkout omits WP-0123 scores. The following read-only rerun supplied exactly those Git blobs. All eight tests passed including the original digest checks. |

```sh
CUDA_VISIBLE_DEVICES='' python3 -I -B - <<'PY'
import runpy, subprocess
from pathlib import Path
from unittest.mock import patch
files = {Path(f"docs/research/WP-0123/evidence/scores-{i}.json").resolve() for i in (2,5,9,12)}
read = Path.read_bytes
def sparse(p):
    if p in files:
        return subprocess.check_output(["git","show","HEAD:"+str(p.relative_to(Path.cwd()))])
    return read(p)
with patch.object(Path,"read_bytes",sparse):
    runpy.run_path("docs/research/WP-0124/immediate124_test.py",run_name="__main__")
PY
```

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/a2541c6052074c649d51a3cf9d0286cc1013af78...3fa553aad10591a83be8af6c4c12e2a6c3b685e6), [original Immediate and verify](../../../research/WP-0124/probe124.py), [binding](../../../research/WP-0127/spacing127.py), [tests](../../../research/WP-0127/spacing127_test.py) and [argument](../../../research/WP-0127/spacing.md).

## Risks, disagreements, and unfinished work

Without tokenizer access the replay relies on recorded piece tables. The guard smoke test uses a synthetic caller and no tensor. Register test snapshots use constructed metadata. No device, model, installed dependencies or new inference were used. Actual prompt, native masks, spellings, memory, grades and time remain for separate checks.

## Handoff

Chair to publish unchanged, integrate and route the exact source freeze to /001 before any release. Remote confirmation pending. No accuracy or speed claim.
