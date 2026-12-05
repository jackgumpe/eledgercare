# WP-0052 / 003 — Disposition of the AVBD manuscript review

**Major revision requested.** The conditional greedy-decoding theorem is sound. The manuscript leaves open whether a faster Baidu verifier can maintain the required relation to the native decoder after every commit, rollback and stop. No result in this review establishes an AVBD speed, hardware ceiling or change in field accuracy. The complete review gives page and equation references, proofs, counterexamples, native-source cuts and the referees’ exchange. [Consolidated review](../../../coordination/WP-0052/peer-review.md)

## What the author can retain and what needs revision

- **Retain** the prefix induction under A1–A5, acceptance tail-sum identity, conditional layer-recursion unrolling, head-margin test on fixed admissible support and logical cache-write count. Each needs its stated domain and units.
- **Revise the state contract.** Identify which token is selected, emitted and actually consumed at each native stop. Protect every mutable live store during speculation and specify how to reconstruct the state after the accepted prefix. Separate one-step agreement on a token from continuation equivalence.
- **Revise the numerical certificate.** Include both executions’ rounding, native guard phases, ties and discrete transitions at expert and sparse-attention boundaries. State what happens when the certificate is inconclusive, including how the reference state is obtained.
- **Revise the cost and evidence claims.** Credit the stock decisions actually displaced. Charge rejected suffixes, fallbacks and page-level fixed work to all assigned pages. The observed 52.264 s/page is from six ordinary-stock synthetic pages. The accelerated 33.94 s/page is conditional arithmetic. The manuscript supplies no AVBD latency measurement.

The two referees’ initial positions remain readable alongside their final replies. The [mathematical review](../../eld-math-reviewer/WP-0052/001_2026-12-05_review_eld-math-reviewer.md) and [native-source review](../../eld-rd-reviewer/WP-0052/002_2026-12-05_review_eld-rd-reviewer.md) retain their individual authorship. [Dispatch and exchange receipt](../../../coordination/WP-0052/receipt.json)

## Resolution of the exchange

Gemini’s F2/F3 establish a missing cache input in a single-position error analysis and a defect in how Eq. 96 chooses an error radius. Claude’s N1–N5 establish the difference between the native singleton and multi-position execution paths. Both reviewers retained major revision. Claude withdrew its inferred timing ceilings and accelerable fraction. Gemini restricted its initial contraction and replay impossibility statements to the assumptions that support them. Per-branch parity, actual fallback frequency and achieved page latency remain open. The archived six-page timing and WP-0051’s nine selected field joins supply no AVBD measurement.

## Scope, publication and custody

eld-coordinator authored and published this verification under the existing local session `01a20a53-eec1-72c1-864c-9f8be8f4aff5`, recorded Astra/xhigh launch. Base `192f8ab600e8fbb5821c5cad295fb14259d1e6d6`, reservation `03df77c09c9cb15650e03cb0f9c482eaf96996e4`, independent coordinator draft `1165446bbe620c56476af3cb38f07181458b7c1c`. Consolidated deliverable and receipt revision `7f5e148326b358d1391d1cac857d74244757673d`. The receipt binds each public text to its review session, source edition, initial commit, final report commit and the exact peer text received. The coordinator published both referees’ writings unchanged on their reserved branches and integrated them into `coordination/bootstrap`.

| Referee | Independent first position | Final written exchange |
| --- | --- | --- |
| Gemini 4 Neon / xhigh requested | [`ad52c467388d8b646641593d0fe37397de96e235`](https://github.com/jackgumpe/eledgercare/blob/ad52c467388d8b646641593d0fe37397de96e235/docs/reviews/WP-0052/math/first-position.md) | [`d031c9c1aa49323fe412b694619a653e6393a1a7`](https://github.com/jackgumpe/eledgercare/blob/d031c9c1aa49323fe412b694619a653e6393a1a7/docs/agent-reports/eld-math-reviewer/WP-0052/001_2026-12-05_review_eld-math-reviewer.md) |
| Claude Code Opus 5.5 / high requested | [`c174491cba35ed2bdf64ff3c26d7e7095c428f4d`](https://github.com/jackgumpe/eledgercare/blob/c174491cba35ed2bdf64ff3c26d7e7095c428f4d/docs/reviews/WP-0052/native/first-position.md) | [`b3ea4a4fcb0f49aa0a96d959274e87166736a2b9`](https://github.com/jackgumpe/eledgercare/blob/b3ea4a4fcb0f49aa0a96d959274e87166736a2b9/docs/agent-reports/eld-rd-reviewer/WP-0052/002_2026-12-05_review_eld-rd-reviewer.md) |

The change inventory comprises CURRENT.md and INDEX.md, the consolidated review and scoped receipt, two independent initial texts, two canonical referee reports and this coordinator verification. The manuscript and its private locator remain in private custody. Review used source text, rendered mathematics, archived results and symbolic examples. There were zero AVBD executions, inference calls, GPU probes and hardware allocations in this packet.

WP-0052 is closed. Ordinary stock remains the reference. WP-0051's first proposed investment remains field matching against saved continuation-table outputs. Jack receives this review. The coordinator holds the records. A manuscript revision may be returned for a separate decision. No engineering, experiments A–D or WP-0051 follow-up has been released.

Disposition recorded 2026-12-05T21:08:05.107605+00:00 (UTC).
