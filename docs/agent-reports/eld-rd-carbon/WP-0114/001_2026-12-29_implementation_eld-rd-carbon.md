# WP-0114 / 001 · Where repeated orders reach the guard

- Report path `docs/agent-reports/eld-rd-carbon/WP-0114/001_2026-12-29_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/820e055ddd995d921778cc3d40912f262eb16fd4/INDEX.md#L2774) · [Assignment](../../../coordination/WP-0114/assignment.md)
- Category implementation · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-29T14:02:00Z`
- `jackgumpe/eledgercare` · branch `research/wp-0114-boundary` · `/home/eledgercare/dev/eledgercare-worktrees/w114-team`
- Base `820e055ddd995d921778cc3d40912f262eb16fd4` over packet parent `15936fdcba20b00dc8e2f185255138a2e3d423a9`
- Deliverable `01321fa12d12d619ad193944163ca31235866f97`
- Previous [WP-0113 /001](../WP-0113/001_2026-12-29_implementation_eld-rd-carbon.md) at `7c163927ac48e4b3d96a3f7b4c2d0381421d382b`. Related [WP-0113 /006](../../eld-coordinator/WP-0113/006_2026-12-29_verification_eld-coordinator.md) at `13c5ce97c304429d27d5267c5b483fdbf4e7a61c`.
- Status ready-for-review · Next owners `eld-owner-probe` /002 and `eld-math-reviewer` /003 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

The 34-ID suffix reaches the coordinate on page 4 and the space before it on pages 67, 124 and 184. The repeated payload occupies 26 or 27 IDs. Page 4 shows why an earlier follower can belong to the wrong row. Seven tests passed. This is author verification. I wrote the WP-0113 register and truth and contributed earlier WP-0105 and WP-0107 through WP-0111 research code.

## Objective and acceptance criteria

Recover every first 34-ID match and follower from archived Stock emissions, account for distance, truth and markup, challenge the reconstruction and explain fixed-prefix sensitivity. Preserve the raw evidence, settings and parser.

## Change inventory

| Added path | Purpose | Symbols |
|---|---|---|
| `docs/research/WP-0114/boundary114.py` | Pin bytes, scan by distance and recover repeated payloads | `read_stream`, `matches`, `explain`, `analyze` |
| `docs/research/WP-0114/boundary114_test.py` | Alternate enumeration and fault controls | `by_prefix`, `Boundaries`, `Evidence` |
| `docs/research/WP-0114/boundary.md` | Derivation, four aligned examples and limits | Count the earlier followers, Fixed prefixes only |

This report is separate metadata. No other files changed. No scratch artifacts, installs, services, model, GPU, network or other project access.

## Decisions and rationale

I inspected the public source lines 608–623, 1091–1093 and 1155–1183 and WP-0113 `guard113.py`, findings and evidence. The scan counts consecutive ID equality at every eligible displacement. It compares all reconstructed records with the prior trace after enumeration. A second implementation compares slices directly in small exhaustive cases. Every fragment join must reproduce its full raw string.

## Verification

Executed at the deliverable above in the assigned worktree.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
git rev-parse HEAD
git diff --check 820e055ddd995d921778cc3d40912f262eb16fd4 HEAD
git diff --name-status 820e055ddd995d921778cc3d40912f262eb16fd4 HEAD
python3 -I -B --version
python3 -I -B docs/research/WP-0114/boundary114.py
python3 -I -B docs/research/WP-0114/boundary114_test.py
git status --short --branch
date -u +%FT%TZ
```

| Check | Actual result | Evidence |
|---|---|---|
| HEAD, diff and status | Exact candidate, three additions, no whitespace errors or unstaged edits | Pinned diff below |
| Reader | 64 streams, 24,565 emissions, four matching pairs (195,236), (405,447), (614,656), (822,864). Prior conflict fields matched exactly. | Reader stdout, [table](../../../research/WP-0114/boundary.md), [prior trace](../../../coordination/WP-0113/mechanism.json) |
| Test suite | 7/7 passed. Direct enumeration agreed for 18,396 binary stream, suffix and window combinations. Exact window edge, overlaps and multiple followers passed. Invalid whitelist, fragment, truth and earlier index each triggered rejection. | Test output reproducible at the pinned source |

## Review map

Inspect the [candidate diff](https://github.com/jackgumpe/eledgercare/compare/820e055ddd995d921778cc3d40912f262eb16fd4...01321fa12d12d619ad193944163ca31235866f97). Compare `matches` with the [public rule](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623). Check the raw digests, `explain` markers and truth pairs against the input commits in the memo.

## Risks, disagreements, and unfinished work

With 33 matched IDs the first exclusions conflict with recorded emissions one step earlier in all four cases. With 35 there are no archived matches. Neither result identifies a preferred next token or estimates alternate output quality. No execution with a model or alternate generation was authorized for this role. No disagreement remains over the recorded pairs.

## Handoff

Review the exact candidate above under /002 and /003. The chair owns any separately released capture, disposition and unchanged publication. Both commits are local only pending remote confirmation.
