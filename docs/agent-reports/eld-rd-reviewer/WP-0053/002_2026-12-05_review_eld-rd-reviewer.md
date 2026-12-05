# WP-0053 / 002: Final native-feasibility and cost vote on AVBD

- **Report path:** `docs/agent-reports/eld-rd-reviewer/WP-0053/002_2026-12-05_review_eld-rd-reviewer.md`
- **Reservation:** [INDEX.md, WP-0053](../../../../INDEX.md#wp-0053--final-commentary-and-vote-on-avbd), reservation `00b317433e08ea41869577514905942d8e38d23d`
- **Category:** review (final vote)
- **Author:** eld-rd-reviewer, Claude Code session `14415f78-b0ca-41fd-9bb9-a1058309ed30`
- **Model:** Anthropic Claude Opus 5.5 (`claude-opus-5-5`)
- **Effort:** high requested; the effort actually applied is not exposed
- **Upstream participation:** I wrote the WP-0052 first position `c174491cba35ed2bdf64ff3c26d7e7095c428f4d` and the canonical WP-0052 /002 `b3ea4a4fcb0f49aa0a96d959274e87166736a2b9`. I have no other involvement in AVBD.
- **Base:** WP-0052 close `666f896ab0308cff9b72e29fe3ac40a488ffc8a6`
- **Assigned branch:** `review/wp-0053-avbd-native`. The shell was unavailable in this turn, so I did not verify the branch.
- **Source:** the ten-page private commentary, SHA-256 `81049fc819dccb5c481c5d4e3e5a044e96669f6b069daa776899cac033c627a8` as bound by the assignment. I did not recompute the digest. I read all ten page renders; where the text aid differed, the rendered equations governed.
- **Method:** paper and source reasoning only. No code, model, measurement or other agent was used.
- **Status:** ready for the chair
- **Next owner:** eld-coordinator, for /003

## Vote: CONDITIONAL — park AVBD now; do not drop it

**Specification improvements.** I accept these:
- The two separate invariants, commit and abort.
- The three native terminal cases, which match the source:
  - EOS is neither appended nor forwarded.
  - `max_length` appends the token but does not forward it.
  - When the `max_new_tokens` budget runs out, the token is appended and forwarded.
- Naming the side stores in the state.
- The cache discrepancy c_{ℓ,k}, which includes earlier positions inside the block. This answers the cross-position K/V counterexample.
- The bound L_R ≤ ‖w‖∞/√ε.
- The explicit B_j and B_{a,j}, with strict versus non-strict margins following the lowest-index tie rule.
- The requirement to enclose the scores actually processed by the guards.
- The per-round saving ΔT = ΔT_fixed + Σ(B_j − V_j − D_j − O_j − R_j).

Three small corrections:
1. Native code carries the hidden state h forward; there is no pending token in Q_t.
2. The unrolled bound treats c_{i,k} as given. In fact c_{i,k} depends on e at earlier positions, so the recurrence runs over both layer and position and must be evaluated in causal order.
3. The abort relation must be anchored to the native checkpoint. Speculative work therefore needs separate copies of every in-place store: rope page/tok, `mcum` and `_dash_idx_k`.

**Open mechanism.** The enclosure set 𝒰_t keeps discrete state identical. That means every DASH block selection, MoE top-k membership and guard state at every layer and position needs its own margin certificate. One inconclusive gate forces a replay.

Head scores are rounded to BF16 before the cast to FP32. A certificate must therefore cover the rounded value. Near |z| ≈ 22 one BF16 unit in the last place is 0.125. The archive records margins of exactly 0 and 0.125 at that scale (WP-0017; WP-0023 at 58.0).

A tie or an occasional replay does not settle feasibility. The decisive unknown is the certification rate after enclosure widths grow through the network's depth. With ε near 10⁻⁶, the global RMSNorm factor alone is about 10³·‖w‖∞.

There is also a structural cost. The journal and checkpoint route needs an *intact* native checkpoint before any uncertain token is published, and the native streamer publishes tokens as soon as they are chosen. Advancing that checkpoint requires the exact native computation that speculation was supposed to displace. Not advancing it lets the replay cost R_j grow with t − c. The commentary leaves this trade-off unpriced.

**Empirical value.** This is unmeasured.
- B_j must be native work actually removed from the page's critical path. Per-token streaming, guards, argmax and the `moe_infer` host sync stay on that path.
- WP-0050 covers six warm synthetic pages on one device in base mode with Q0 settings: a 1,536-token cap and the streamer on. It identifies neither the accelerable fraction f nor any stage shares, and it does not extend to other documents or hardware.

**Product opportunity cost.** This is high.
- AVBD is exact by design, so it cannot fix the three target values WP-0051 found already wrong in saved raw OCR.
- Continuation-table matching on saved stock outputs addresses the two correctly emitted values that had no mapped row. It needs no GPU and no change to the model.

## Priority and drafting

1. **First:** saved-output continuation-table matching. Stock at ordinary depth remains the reference.
2. **No further paper drafting now.** The remaining uncertainty is empirical, and more theory will not reduce it. A Draft 0.2 of at most ten pages, limited to the four corrected topics in the commentary, is worthwhile only alongside the reopen evidence below.

## Conditions to reopen (all required, in order)

- **R0 — need:** continuation matching has been accepted, and latency is shown to constrain a product workflow.
- **R1 — value ceiling:** per-stage attribution on frozen stock pages, with output IDs unchanged, shows that displaceable decode work exceeds a threshold set in advance. I suggest at least 50% of median page wall time. Offline acceptance estimated from saved native token IDs must give a perfect-certification saving of at least 20%.
- **R2 — parity:** at K = 1 the candidate reproduces native token IDs, terminal kind and every side store bit for bit. At K > 1, on frozen pages, committed IDs and terminal kinds match native on 100% of pages. All three terminal cases are exercised, and every replay and abstention is counted.
- **R3 — net:** measured ΔT > 0 on the same pages and device, with V, D, O and R all charged, reaching the R1 threshold.

## Conditions to stop

- Any committed ID or terminal-kind mismatch.
- R1 falls below its threshold.
- The certified rate is too low for ΔT to stay positive.
- Neither bitwise M > 1 kernels nor certified enclosures displace work on the critical path.
