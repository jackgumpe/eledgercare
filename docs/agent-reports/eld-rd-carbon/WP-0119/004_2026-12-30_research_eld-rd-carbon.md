# WP-0119 / 004 · A byte certificate for one moved-order abstention

- Report path `docs/agent-reports/eld-rd-carbon/WP-0119/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation](https://github.com/jackgumpe/eledgercare/blob/173ea4aaf97e075be9445ccff68ae3117ca7d79c/INDEX.md#L2844) · [Assignment](../../../coordination/WP-0119/assignment.md)
- Category research · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort were not exposed.
- Linux Bash · isolated CPython 3.12.3 · CPU standard library · `2026-12-30T00:30:02Z`
- `jackgumpe/eledgercare` · branch `research/wp-0119-policy` · `/home/eledgercare/dev/eledgercare-worktrees/w119-policy`
- Base `173ea4aaf97e075be9445ccff68ae3117ca7d79c` over packet base `e83d1c703f82bd9e746286d9d3dd8cfb265a4c10`
- Deliverable `ed7fdf828a78bdb495834257833f05030bfefd1b`
- Previous [WP-0118 /004](../WP-0118/004_2026-12-29_research_eld-rd-carbon.md) at `a141a7de48bcbf8d15b04e04607d9e0ca62197d1`
- Related [WP-0118 /002](../../eld-math-reviewer/WP-0118/002_2026-12-30_review_eld-math-reviewer.md) at `6bdd6e0047e64a0e96aeec6c94d201b044477671` and [WP-0118 /003](../../eld-coordinator/WP-0118/003_2026-12-30_verification_eld-coordinator.md) at `e1af01fb6ef25cce68d481f69caceeeca47dc3cd`
- Status ready-for-review · Next owners `eld-owner-probe` /001 then `eld-math-reviewer` /002 · Publisher `eld-coordinator` /003 unchanged, remote confirmation pending

## Summary

B stopped at ID 227 and kept 343 in WP-0118 slot 8. The post-run receipt establishes that 227 has byte value 0x82. It cannot start a character immediately after this verified comma. Rank 10 newline permits a legal box spelling. The model never chose it here. This is author verification. I authored the WP-0118 selector, previously advocated A and contributed to earlier syntax, scoring, register, token boundary and expert research.

## Objective and acceptance criteria

Prove when the whole token is an irreparable UTF-8 prefix, keep incomplete and unsupported inputs unresolved and recount B’s decision using the saved vector. Check the conditional spelling against the unchanged grammar, repeat rules and budget. No selector or inference changes.

## Change inventory

| Action | Exact path | Symbols and purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0119/bytes119.py` | `classify`, `frontier`, `receipt`, `witness` check validity and the archived abstention |
| Added | `docs/research/WP-0119/bytes119_test.py` | `Boundary` checks scalar encodings, proper prefixes, ambiguity and invalid sequences |
| Added | `docs/research/WP-0119/bytes.md` | Mapping, proof, counterexamples, conditional header and reproduction pins |

The only subsequent metadata is this report. No external files, service changes, installations or runtime state were created.

## Decisions and rationale

An illegal byte at a closed boundary remains illegal under every appended suffix. The byte ranges enforce this even for truncated surrogate starts such as `ED A0`. A legal unfinished start remains open. For example `C2` can still form nonbreaking space with `A0`. This implements the distinction identified in WP-0118 /002. Require exact mapping and positive boundary evidence separately. Encoded U+FFFD is complete UTF-8, while the replacement glyph from a lossy decoder alone provides no reliable mapping.

## Verification

I ran the following at the exact deliverable above.

```sh
set -eo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD
git diff --check 173ea4aaf97e075be9445ccff68ae3117ca7d79c HEAD
git diff --name-status 173ea4aaf97e075be9445ccff68ae3117ca7d79c HEAD
python3 -I -B --version
sha256sum --check --quiet docs/coordination/WP-0118/offline-inputs.sha256
python3 -I -B docs/research/WP-0119/bytes119.py
python3 -I -B docs/research/WP-0119/bytes119_test.py
git status --short --branch
date -u +%FT%TZ
```

| Check | Result | Evidence |
| --- | --- | --- |
| Git and manifest | Clean branch, three added files, whitespace check passed, 334 entries verified | Base-to-source diff and [input list](../../../coordination/WP-0118/offline-inputs.sha256) |
| Archived score reconstruction | Guard hashes match. IDs 343, 16, 14, 285, 260, 710, 288 and 565 fail syntax. ID 227 scored 11.75 at rank 9. ID 201 scored 11.4375 at rank 10. Issued vector remained native | `frontier`, `receipt` |
| Conditional witness | IDs 201, 19, 14, 8834, 14, 8834, 63, 128829 satisfy the reader and avoid repeat bans along the constructed path. Page cost 9 of 19,931. Including reserve, total cost 24 of 23,804 | `witness` |
| Four tests | Passed in 1.051 s. All 1,112,064 scalar encodings and proper nonempty prefixes, all 256 single and 65,536 double bytes plus selected longer and ambiguous cases. Single-byte counts were 128 complete, 51 unknown, 77 impossible | `Boundary` |

I inspected the earlier policy, reader, probe, extractor, receipt and slot records at the revisions in [bytes.md](../../../research/WP-0119/bytes.md). I did not re-extract tokenizer data, replay the model, access a GPU or run a new policy. Those operations are outside this CPU assignment.

## Review map

Inspect [the three-file diff](https://github.com/jackgumpe/eledgercare/compare/173ea4aaf97e075be9445ccff68ae3117ca7d79c...ed7fdf828a78bdb495834257833f05030bfefd1b), [classification and recount](../../../research/WP-0119/bytes119.py), [controls](../../../research/WP-0119/bytes119_test.py) and the [post-run receipt](../../../coordination/WP-0118/byte-parts.json).

## Risks, disagreements, and unfinished work

This result relies on the pinned ByteLevel extraction and a complete boundary. A continuation can be necessary after a leading byte. An unverified special token stays unresolved. Passing a byte test alone says nothing about the next logits, header completion, faithful coordinates or a recovered page. The archived B failure still counts.

## Handoff

Reviewers /001 and /002 should check the frozen source against the independent /006 challenge, including open-boundary counterexamples. The chair /003 owns unchanged publication, confirmation and disposition. Both local commits await remote verification.
