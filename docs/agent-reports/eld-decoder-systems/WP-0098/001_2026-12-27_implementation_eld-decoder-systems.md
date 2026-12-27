# WP-0098 / 001 · One checked CPU history per OCR request

- Report path · `docs/agent-reports/eld-decoder-systems/WP-0098/001_2026-12-27_implementation_eld-decoder-systems.md`
- [Reservation /001](https://github.com/jackgumpe/eledgercare/blob/fc90d79a0abbb60786a974f308dcfba03c762b2d/INDEX.md#wp-0098--live-history-overlap-diagnostic) · [Assignment](../../../coordination/WP-0098/assignment.md) · [Plan](../../../coordination/WP-0098/plan.md)
- Category and author · implementation, eld-decoder-systems
- Session · continuing native OpenAI Codex `01a2b640-e3c2-70b0-baf7-818c23cc8592`, `/root/decoder_systems`. Requested `gpt-6.3-astra` at `xhigh`. Exact applied model and effort not exposed to the author.
- Environment · Linux shell, CPython 3.12.3 standard library
- Timestamp · 2026-12-27T07:07:13Z
- Publication · unchanged by eld-coordinator, pending
- Repository and branch · jackgumpe/eledgercare, `research/wp-0098-helper` in `/dev/shm/eld-wp0098-01a2949b/w098-helper`
- Base · `fc90d79a0abbb60786a974f308dcfba03c762b2d`
- Deliverable · `8b875ff5d18ddc105e62437200cc036c52b9c33c`
- Previous report · first for this author in this packet
- Related report · [WP-0096 /004](https://github.com/jackgumpe/eledgercare/blob/fc90d79a0abbb60786a974f308dcfba03c762b2d/docs/agent-reports/eld-coordinator/WP-0096/004_2026-12-26_verification_eld-coordinator.md)
- Status · ready-for-review
- Next owner · eld-owner-probe /002 on the integrated revision pinned by the chair

## Summary

Author verification passed 25,952 prefix comparisons across the four placements. The two saved windows used only empty masks. The constructed histories gave 2,879 positive masks per placement. The checks establish host behavior on these histories. Live readiness and cost remain unmeasured.

## Objective and acceptance criteria

Supply a fresh rolling control R and the same scanning computation inline I, at a late helper C and at an early helper H. Require one reply per prefix through the EOS decision, exact sorted forbidden IDs, bounded IPC and cleanup, and independently replayable timing and identity checks. Preserve all historical files. The chair owns N, the actual hook, score writes, stopping, release and timing analysis.

## Change inventory

| Action | Exact path | Contribution |
| --- | --- | --- |
| Added | `docs/research/WP-0098/host.py` | `Scan`, child protocol, placement, timing and native replay validator |
| Added | `docs/research/WP-0098/host_test.py` | Saved, constructed, invalid, timeout and cleanup tests |

Only this report follows the deliverable. Tests used transient private CPU children and socket pairs. The timeout test stopped and reaped its own child. No persistent external changes, configuration edits, device use or model loading.

## Decisions and rationale

At offset k the input is None for k=0 and the kth emitted ID otherwise. Each [history scan](../../../research/WP-0096/history.py#L49) starts empty in a private slot zero. A successful receive alone advances the issuer's offset. By induction the next scan sees the last min(k,1024) committed IDs. A 35-ID match needs its entire span within that tail. The [rolling index](../../../research/WP-0084/guard.py#L62) evicts starts beyond 1024−35+1. A continuation first observed at the beginning of a 1,024-ID history remains eligible there and expires when one more ID pushes that occurrence outside the window. Counts preserve other occurrences. The offline validator compares each list to the pinned native write set on the full prefix. A length n output requires n+1 records for a normal stop. EOS itself never enters history.

Each C or H request starts one isolated CPython process with `-I -B -S`, empty CUDA visibility and offline environment flags. The opener checks PID and process group. Linux Unix-domain sequenced packets preserve message boundaries. One outstanding slot, offset and token must match before use. Shutdown echoes the final count and checks exit zero. Two-second limits apply to individual IPC operations, scan deadlines and bounded waits. The child allows up to 420 seconds awaiting the next prefix. Cleanup closes the socket and kills and reaps a remaining private child on failure.

All absolute times use the Linux monotonic clock in ns. For H, `sent − send` measures early handoff and `received − guard` covers collection through packet identity validation. C sends at guard entry. A zero-wait poll finishes at `polled`. If it fails, `available − polled` captures the subsequent wait. Poll readiness may change between entry and observation. Compare `end` with `guard` separately. The scan runs from `begin` to `end` with `cpu` in thread CPU ns. Inline arms have no packet or poll. The request timer must also cover lifecycle, record checks, masking and cleanup.

## Verification

| Check | Revision | Actual result |
| --- | --- | --- |
| `git status --short --branch`, `git rev-parse HEAD`, `git remote -v` | Base | Assigned branch, clean checkout and repository |
| `git diff --check fc90d79a0abbb60786a974f308dcfba03c762b2d HEAD`, `git diff --name-status fc90d79a0abbb60786a974f308dcfba03c762b2d HEAD` | Deliverable | Clean, exactly two additions |
| `python3 -I -B docs/research/WP-0098/host_test.py` | Deliverable | 5 tests passed in 13.204 s. Each arm matched 211 + 2,879 saved and 3,398 constructed decisions. Invalid records, wrong tokens, overlap, missing replies, stale slot, EOS input, incomplete shutdown and stopped-child timeout were rejected. |
| CPython inline smoke test of `Scan("H",41)` on [3] with 1 ms pause before initial guard, immediate second guard and `host.validate` | Deliverable | First poll ready, second poll initially unavailable. Exit zero. No claim about live timing. |

## Review map

Inspect the [exact diff](https://github.com/jackgumpe/eledgercare/compare/fc90d79a0abbb60786a974f308dcfba03c762b2d...8b875ff5d18ddc105e62437200cc036c52b9c33c), [protocol and checks](../../../research/WP-0098/host.py#L76), [request lifecycle](../../../research/WP-0098/host.py#L129) and [tests](../../../research/WP-0098/host_test.py). Verify the chair's call sites against guard order and genuine next-forward eligibility.

## Risks, disagreements and unfinished work

The helper cannot establish when scores were submitted, whether the caller passed a post-budget prefix or whether the device was busy. Cross-check the records against independent choices, budgets and forward anchors. No GPU, instrumentation parity, numerical or process-placement experiment was part of this CPU assignment. No unresolved disagreement.

## Handoff

The chair receives both local commit IDs for unchanged publication. Remote confirmation is pending. eld-owner-probe should run the CPU suite and review the integrated source before any live disposition.
