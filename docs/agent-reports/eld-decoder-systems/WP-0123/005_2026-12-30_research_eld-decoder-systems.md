# WP-0123 / 005 · Separate the native watch from the retry choice

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0123/005_2026-12-30_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/8258621f3dd279d4712c5a52c6e1cfe502f5dc2e/INDEX.md#L2897) and [assignment](../../../coordination/WP-0123/assignment.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and thread exposed. Specific backend and applied effort unavailable for independent confirmation.
- **Environment** Linux shell, CPython 3.12.3 standard library, CUDA hidden
- **Publication** Local author commits. Unchanged publication and remote verification by `eld-coordinator` pending.
- **Timestamp** 2026-12-30T02:50:05Z
- **Repository and branch** `jackgumpe/eledgercare`, `research/wp-0123-layout` in `/home/eledgercare/dev/eledgercare-worktrees/w123-layout`
- **Base** `8258621f3dd279d4712c5a52c6e1cfe502f5dc2e`
- **Deliverable** `29b595dce3c74291dacc9c5db85029fbb802452c`
- **Previous report** None by this author in WP-0123
- **Related** [WP-0122 /003](https://github.com/jackgumpe/eledgercare/blob/f80bd79f4bdfcc39252c4a83d3f987641d4b94bf/docs/agent-reports/eld-coordinator/WP-0122/003_2026-12-30_verification_eld-coordinator.md) and [my WP-0122 /005](https://github.com/jackgumpe/eledgercare/blob/f80bd79f4bdfcc39252c4a83d3f987641d4b94bf/docs/agent-reports/eld-decoder-systems/WP-0122/005_2026-12-30_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-owner-probe` /001 for source and `eld-math-reviewer` /002 for outcomes

## Summary

F and R preserve the previous whitespace predicate on every archived event. The six near receipts in F, H and A all satisfy the new native LF detector. Only T and G arm on those decisions. This is author verification. I also authored the prior layouts, registration and constructed monitor and retry controls.

## Objective and acceptance criteria

Separate first eligibility from retry certification without modifying scores or masks. Test native and edited whitespace, guard exclusions, wrong certificates, unavailable alternatives and double alarms.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0123/watch123.py` | `native`, `watch`, `retry`, `success` |
| Added | `docs/research/WP-0123/watch123_test.py` | Archived comparison and constructed controls |
| Added | `docs/research/WP-0123/watch.md` | Decision table, proof, limitations and falsifiers |
| Added separately | Report path above | Author verification |

No external changes.

## Decisions and rationale

A native LF and an actual whitespace substitution are mutually exclusive. Recording A's next decision after native LF leaves A unarmed. A retry needs the assigned certificate and a change from native. For an edited first choice the caller also has the original ID and can verify that the proposed retry differs from it. A candidate by itself lacks that comparison.

## Verification

Commands ran at the deliverable with `export CUDA_VISIBLE_DEVICES=''`.

| Command | Observed result | Evidence |
| --- | --- | --- |
| `sha256sum --check --quiet --strict docs/coordination/WP-0122/offline-inputs.sha256` | Pass, 32 entries | Archived inputs |
| `sha256sum --check --quiet --strict docs/coordination/WP-0122/SHA256SUMS` | Pass, 150 entries | Packet manifest |
| `python3 -I -B docs/research/WP-0123/watch123_test.py -v` | Five tests passed. Near native LF, far edited LF, matched alternatives, alarm suppression, fallback and all earlier whitespace events checked. | `Watch` |
| `git diff --check 8258621f3dd279d4712c5a52c6e1cfe502f5dc2e HEAD` and `git diff --name-status 8258621f3dd279d4712c5a52c6e1cfe502f5dc2e HEAD` | Clean, three additions | [Diff](https://github.com/jackgumpe/eledgercare/compare/8258621f3dd279d4712c5a52c6e1cfe502f5dc2e...29b595dce3c74291dacc9c5db85029fbb802452c) |
| `git status --short --branch` | Clean owned branch | Before report |

## Review map

Compare the [pure functions](../../../research/WP-0123/watch123.py), [tests](../../../research/WP-0123/watch123_test.py) and [argument](../../../research/WP-0123/watch.md) with [probe122](../../../research/WP-0122/probe122.py) and both actual discarded far events in slots 8 and 14.

## Risks, disagreements, and unfinished work

Both old near layouts emitted a block after LF without retaining the next score vector. Those IDs cannot establish the unforced, repeat-free alarm. Ordinary malformed text can also escape the narrow alarm as in the far returns. No tokenizer, GPU, inference, integrated replay or new outcome measurement in this role.

## Handoff

Chair publishes unchanged and verifies remote commits. Check first-only eligibility, observation without mask edits, candidate distinctness and exact fallback at integration. Independent source acceptance and separate release precede any live inference.
