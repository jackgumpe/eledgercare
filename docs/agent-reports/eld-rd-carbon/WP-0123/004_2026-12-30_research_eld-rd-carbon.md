# WP-0123 / 004 · Certifying the native newline and a distinct retry

- Report path `docs/agent-reports/eld-rd-carbon/WP-0123/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/8258621f3dd279d4712c5a52c6e1cfe502f5dc2e/INDEX.md#L2896) · [Assignment](../../../coordination/WP-0123/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-30T02:50:36Z`
- `jackgumpe/eledgercare` · branch `research/wp-0123-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w123-policy`
- Base `8258621f3dd279d4712c5a52c6e1cfe502f5dc2e` over closed packet `f80bd79f4bdfcc39252c4a83d3f987641d4b94bf`
- Deliverable `6f5d8c6c5dcd89e7576a931ea9b0c07a15273f31`
- Previous [WP-0122 /004](../WP-0122/004_2026-12-30_research_eld-rd-carbon.md) at `23addc4955a6af2cdb4bb2d28345d4bba940e73f`
- Related [WP-0122 /002](../../eld-math-reviewer/WP-0122/002_2026-12-30_review_eld-math-reviewer.md) at `969ac8f136bf20dafb9f8fc5d72273ba07b286a0` and [WP-0122 /003](../../eld-coordinator/WP-0122/003_2026-12-30_verification_eld-coordinator.md) at `991faf147214314e3f443892cb611dab05a64b6e`
- Status ready-for-review · Next owners `eld-owner-probe` /001 then `eld-math-reviewer` /002 · Publisher `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

At both near conflicts the original choice remains ID 201. The next certified survivor is ID 271, two line feeds. The horizontal choice is ID 262, two spaces. These are conditional choices on archived prefixes. No near continuation was generated. This is author verification. I authored earlier WP-0118–0122 selector, byte and progress contributions and previously contributed syntax, scoring, register, boundary and expert research.

## Objective and acceptance criteria

Extend only the two retry modes when an ordinary rank-one LF follows displacement of the exact space. Verify that LF itself admits a concrete spelling under projected guards before searching. Return the original decision on uncertainty. Keep all prior edited conflicts and first decisions unchanged.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0123/select123.py` | `select` preserves previous behavior, certifies a native LF and searches for a distinct alternative |
| Added | `docs/research/WP-0123/select123_test.py` | `Archived` and `Controls` verify scores, receipts, boundaries, budget and projected exclusions |
| Added | `docs/research/WP-0123/select.md` | Decision rule, proof, cases and falsifiers |

This report is the only later metadata. No external writes, service changes, model access or shared edits.

## Decisions and rationale

The earlier `viable_native` decision establishes text viability but provides no token witness. The retry scan applies the WP-0121 spelling, budget and repeat checks even at rank one. An unavailable alternative leaves the original dictionary intact. Only a distinct certified choice earns `second_survivor` or `horizontal_survivor`. The [memo](../../../research/WP-0123/select.md) gives the scope and proof.

Each near horizontal search needs rank 15 ID 291, absent from WP-0122’s receipt. The pinned WP-0120 receipt supplies the ordinary text ` b` under the same tokenizer. All 77 shared records agree on pieces and ordinary spellings. Without ID 291 both searches stop. This avoids inferring a missing fragment from lower scores.

## Verification

I ran these commands on the exact deliverable.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check 8258621f3dd279d4712c5a52c6e1cfe502f5dc2e HEAD
git diff --name-status 8258621f3dd279d4712c5a52c6e1cfe502f5dc2e HEAD
python3 -I -B --version
sha256sum --check --quiet docs/coordination/WP-0122/offline-inputs.sha256
sha256sum --check --quiet docs/coordination/WP-0122/SHA256SUMS
git diff --exit-code 149cfe6fc6c05672570f8957e36b56b770afe9f8 HEAD -- docs/research/WP-0122/byte122.py
python3 -I -B docs/research/WP-0123/select123_test.py
python3 -I -B docs/research/WP-0122/byte122_test.py
git status --short --branch
date -u +%FT%TZ
```

| Check | Result |
| --- | --- |
| Git and manifests | Exactly three added files, clean branch, whitespace check passed, predecessor unchanged. All 32 offline inputs and 150 packet entries verified |
| Six WP-0123 tests | Passed in 4.697 seconds. Near second ranks 10 and 9, horizontal ranks 17 and 19. Far first ranks 10 and 8, second 24 and 23, horizontal 44 and 50 match archived decisions |
| Seven WP-0122 controls | Passed in 3.182 seconds |

I also replayed all 24 recorded decisions from WP-0122 U, F and H, including the cancelled attempts. For the two near H events I selected first mode to verify the unaltered original LF. The new alternative calls there are checked separately above. All decision dictionaries and piece and spelling lookup tables matched, with 15 first, six horizontal and three second calls.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
from collections import Counter
from base64 import b64decode
from hashlib import sha256
import json, runpy, struct, zlib
d = Path("docs/research/WP-0122/evidence")
choose = runpy.run_path("docs/research/WP-0123/select123.py")["select"]
direct = {*range(33,127), *range(161,173), *range(174,256)}
inv = {chr(k):k for k in direct}
inv.update({chr(256+i):k for i,k in enumerate(sorted(set(range(256))-direct))})
count = Counter()
for i in range(17):
    t = json.loads((d/f"scores-{i}.json").read_bytes())
    if t["arm"] not in ("U","F","H"):
        continue
    for q in t["discarded"]+[t]:
        ids = q.get("ids") or json.loads((d/f"output-{i}.json").read_bytes())["token_ids"]
        for e in q["events"]:
            j = e["position"]
            assert sha256(struct.pack(f"<{j}I", *ids[:j])).hexdigest() == e["prefix"]
            raw = zlib.decompress(b64decode(e["raw"]["zlib_b64"], validate=True))
            assert sha256(raw).hexdigest() == e["raw"]["sha256"]
            mode = "second" if q["stage"] == 1 and j == q["fork"] else "first"
            if t["arm"] == "H" and e["decision"]["reason"] != "viable_native":
                mode = "horizontal"
            parts, words = {}, {}
            def piece(k):
                parts[str(k)] = e["parts"][str(k)]
                return parts[str(k)]
            def exact(k):
                s = words[str(k)] = e["spellings"][str(k)]
                return None if s is None else bytes(inv[c] for c in s)
            got = choose(mode, ids[:j], struct.unpack("<129280f",raw), piece, exact)
            assert (got,parts,words) == (e["decision"],e["parts"],e["spellings"])
            count[mode] += 1
print(count, sum(count.values()))
PY
```

I inspected the earlier guard and probe sources. No tokenizer, model, GPU, fresh scores, rollback, watch implementation or page scoring ran under this CPU assignment.

## Review map

Inspect [the frozen diff](https://github.com/jackgumpe/eledgercare/compare/8258621f3dd279d4712c5a52c6e1cfe502f5dc2e...6f5d8c6c5dcd89e7576a931ea9b0c07a15273f31), [selector](../../../research/WP-0123/select123.py), [tests](../../../research/WP-0123/select123_test.py), [WP-0122 receipt](../../../coordination/WP-0122/parts.json) and [WP-0120 supplement](../../../coordination/WP-0120/pieces.json).

## Risks, disagreements, and unfinished work

A distinct token can still be another newline sequence. A horizontal candidate can also fail. The caller must establish the alarm, restore exact state, verify contextual decoding and retain the original path if no retry is available. No recovered page, speed gain or accuracy gain follows from these ranks.

## Handoff

The chair /003 owns unchanged publication and integration. Reviewers /001 and /002 should challenge the trigger, input identity and measured outcomes at the integrated revisions. Both local commits await remote confirmation.
