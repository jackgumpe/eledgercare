# WP-0068 / 004 Windows transfer split and Linux priority order

- Path `docs/agent-reports/eld-rd-carbon/WP-0068/004_2026-12-21_research_eld-rd-carbon.md`
- Reservation [INDEX.md](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/INDEX.md) WP-0068/004, category `research`, UTC `2026-12-21T22:31:48Z`
- Author `eld-rd-carbon` (prior Windows switch author, no self-acceptance)
- Route requested `gemini-4-carbon-high` (`high`) via Antigravity CLI, actual Gemini Carbon (High), effort unexposed, session `eb49fc60-3227-415b-b7bc-9dd6de1b0693`
- Checkout `jackgumpe/eledgercare` `research/wp-0068-transfer` at `/home/eledgercare/dev/eledgercare-worktrees/w068-carbon`
- Base and deliverable `d50abe5e3ae4c245f9b7e84b6ab919771bcb784b` (integration base `37d010a1e26eafb162f93d679a892e3668958b52`, inline return)
- Status `ready-for-review`, next owner `eld-coordinator` (remote publication pending)

## Windows split and intersections

I authored earlier Windows switches in [switches.py](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/docs/research/WP-0017/engine/switches.py) and do not self-accept them. Linux already runs a resident worker with 12-layer Triton prefill at 17.709 s median in [003_2026-12-21_verification_eld-coordinator.md](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/docs/agent-reports/eld-coordinator/WP-0067/003_2026-12-21_verification_eld-coordinator.md), while raw text misreads seal `10-7O1` as `I0-701`. Both lists repeat index setup and summary reuse because Windows S2 bundled safe buffers with lossy gather attention.

- **Transferable parts** are fixed ranges (`_blk_arange`, `_local_arange`), Entmax ranks, single-step rotary coordinates in [README.md](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/docs/research/WP-0065/README.md), and preallocated FP32 `_dash_idx_k` and BF16 K/V appends in [Singleton-speed.typ](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/docs/research/WP-0054/Singleton-speed.typ) under native `_decode_attend`. Completed `head_cls` summaries (`k_bar`) transfer only when unbundled, refreshed at block transitions, and masked live.
- **Harmful combinations** are 512-key gathered sparse decode (S2), batched `torch.bmm` decode experts (S1b), and fused gate-up weights (S1c). Each altered rounding and flipped Page 21 (`I08O1-388` to `108O1-388`), while S2 also shifted Page 37 history. Grouped prefill (S1a, -14.41 s) duplicates Triton prefill.
- **Parked items** are silent streaming (S0), eight-token bursts (S3), FP32 K/V cast shadows, the fitted checkpoint, and extra decode passes, reopening only on multi-page host bottlenecks or separate crop studies.

## Ranked Linux queue and decision rules

1. **Measure phase clocks** across render, prefill, decode DASH, decode MoE, host sync, and fsync.
2. **Reuse issuing-thread shapes, rotary coordinates, and in-place `_dash_idx_k` and BF16 K/V appends** under native kernels.
3. **Reuse completed `k_bar` summaries within query blocks** with live scoring, page filters, and boundary refreshes.
4. **Test one CPU helper** only if step 2 leaves exposed host setup slack.
5. **Explore exact-reduction decode MoE** only if step 1 shows MoE dominates decode.

**Competing choice and stop rule.** Decode MoE first is the main rival because S1b gave the sole large Windows win (+12.44 s). Reverse this order if step 1 puts DASH setup and history copies under 5% of decode time while MoE dominates. Stop on any score, tie, mask, or ID drift.

**First test and missing idea.** Test step 2 on one Linux layer across dense positions 479 to 511 and saved Page 21 and 37 prefixes for identical scores and earlier consumer completion. Both lists miss offline continuation-table header matching in [field-audit.md](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/docs/coordination/WP-0051/field-audit.md) and mandatory near-tie probes.

## Verification and handoff

Supplied embeds covered routing, WP-0068 brief, WP-0067 summary, and WP-0017 findings. I ran `git rev-parse HEAD`, `git status --short --branch` (clean), and `date -u`, and read WP-0065, `switches.py`, [hf-modeling_deepseekv2.py.txt](file:///home/eledgercare/dev/eledgercare-worktrees/w068-carbon/research/astra/sources/hf-modeling_deepseekv2.py.txt), WP-0067/003, dense output/truth JSONs, WP-0054, WP-0064/004, and WP-0049 through WP-0051. No writes, model runs, or GPU queries occurred (zero denials). Return inline to `eld-coordinator`.
