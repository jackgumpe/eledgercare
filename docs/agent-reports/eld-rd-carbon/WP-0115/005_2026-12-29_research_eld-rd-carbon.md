# WP-0115 / 005 · Two cross-page repetition conflicts

- Report path `docs/agent-reports/eld-rd-carbon/WP-0115/005_2026-12-29_research_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/a4689233909685fec1822300f322e93e9ffdbcfa/INDEX.md#L2790) · [Diagnosis](../../../coordination/WP-0115/diagnosis.md) · [Assignment](../../../coordination/WP-0115/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-29T18:38:36Z`
- `jackgumpe/eledgercare` · branch `research/wp-0115-conflicts` · `/home/eledgercare/dev/eledgercare-worktrees/w115-conflicts`
- Base `a4689233909685fec1822300f322e93e9ffdbcfa` · frozen evidence `02265527f23ffbf6a2a0952a0748f94c59439f96`
- Deliverable `0e1abf2ed6cb77d20810d8d2a11d4bf4c0292ebc`
- Previous [WP-0115 /001](001_2026-12-29_implementation_eld-rd-carbon.md) at `b4fb2a148b9b8234074b52c03e9c55e1101ff82c` · related [WP-0114 /001](../WP-0114/001_2026-12-29_implementation_eld-rd-carbon.md) at `65c8aa5de7976e5b2c4e49b6a2fadb802ec3d6e4`
- Status ready-for-review · Next owner `eld-math-reviewer` /003 followed by `eld-coordinator` for synthesis and unchanged publication. Remote confirmation pending.

## Summary

Two equal 34-ID runs across page boundaries led to different exclusions. For Order 466 the footer coordinate 964 was barred. Order 467 began with a valid top of 107. For Order 701 a longer payload placed the boundary before a space. The emitted second comma broke the next header and page 186 lost credit for 22 orders. The late score rankings remain unknown.

I authored the register, earlier boundary analysis, recovery scorer and components of WP-0105 and WP-0107 through WP-0111. This is a new reconstruction and author verification.

## Objective and acceptance criteria

Explain same-page and cross-page suffix conflicts on both recorded arms. Identify earlier and current positions, timing of exemptions, box metadata, the page 69 comparison and limits of fixed-prefix reasoning. Supply an executable offline check.

## Change inventory

| Action | Path or resource | Purpose |
|---|---|---|
| Added | `docs/research/WP-0115/conflicts.md` | Reconstruction, two comparisons and direct slice enumeration in `prior` |
| Temporary | `~/eLedgerCare-Speed/WP-0115/conflicts` | Reproduce the separate crosscheck with one omitted input, automatically removed |

Only this report follows as metadata. No shared edits, model, GPU, installation, service, other checkout or network access.

## Decisions and rationale

I inspected the public guard, register truth, WP-0114 and WP-0115 raw streams, token fragments, plan, score summaries and paired page records. Direct slice comparison scans every allowed follower at each decision including stop. It gives the pre-exemption set. The late match positions derive from the archived IDs. Comparing adjacent suffix lengths uses fixed prefixes only.

## Verification

The frozen memo check passed. The additional direct crosscheck failed on a missing sparse path `docs/coordination/WP-0113/mechanism.json`. The same Git revision supplied that exact blob in temporary scratch. The unchanged crosscheck then reproduced all saved output bytes. Executed commands follow.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check a4689233909685fec1822300f322e93e9ffdbcfa HEAD
git diff --name-status a4689233909685fec1822300f322e93e9ffdbcfa HEAD
python3 -I -B --version
git show HEAD:docs/research/WP-0115/conflicts.md | sed -n '/^```python$/,/^```$/p' | sed '1d;$d' | python3 -I -B -
python3 -I -B docs/coordination/WP-0115/crosscheck.py | diff -u docs/coordination/WP-0115/crosscheck.txt -
```

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
python3 -I -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys
with TemporaryDirectory(dir=Path.home()/"eLedgerCare-Speed/WP-0115/conflicts") as d:
    top=Path(d)/"docs"
    c=top/"coordination/WP-0115"
    c.mkdir(parents=True)
    for name in ("crosscheck.py","pieces.json","summary.json"):
        (c/name).write_bytes((Path("docs/coordination/WP-0115")/name).read_bytes())
    (top/"research").symlink_to(Path("docs/research").resolve())
    prior=top/"coordination/WP-0113/mechanism.json"
    prior.parent.mkdir()
    prior.write_bytes(subprocess.check_output(["git","show","HEAD:docs/coordination/WP-0113/mechanism.json"]))
    out=subprocess.check_output([sys.executable,"-I","-B",c/"crosscheck.py"])
    assert out==Path("docs/coordination/WP-0115/crosscheck.txt").read_bytes()
    print(out.decode().splitlines()[-1])
PY
git status --short --branch
date -u +%FT%TZ
```

| Check | Actual result | Evidence |
|---|---|---|
| Revision and diff | One memo added, whitespace and status clean | Pinned diff below |
| Memo code | Four Stock matches and nine new matches, three exempt. New cross-page pairs (1912,1996) and (1909,1995). Both late positions passed the 33- and 35-ID controls. | [Memo](../../../research/WP-0115/conflicts.md) |
| Separate archived check | Output matched, including 11,545 generated IDs and four stop decisions | [Crosscheck](../../../coordination/WP-0115/crosscheck.txt) |

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/a4689233909685fec1822300f322e93e9ffdbcfa...0e1abf2ed6cb77d20810d8d2a11d4bf4c0292ebc), [fragments](../../../coordination/WP-0115/pieces.json), both arms’ output records and [page scores](../../../coordination/WP-0115/recovery.json). Verify the six versus five following header IDs against the earlier footer.

## Risks, disagreements, and unfinished work

Exclusion at these later sites does not identify the winner before masking. The analysis makes no claim about the outcome of another continuation. No new generation, selection or policy change. No outstanding disagreement.

## Handoff

The exact memo and archived records are ready for /003 and chair synthesis. Both commits remain local pending unchanged publication and remote confirmation.
