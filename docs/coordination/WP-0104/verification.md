# Reconstruction and review record

The research question is how to choose between alternative two-row architectures without inferring speed from count reductions. The [study](../../research/WP-0104/README.md) and [admission replay](../../research/WP-0104/selection.md) carry the scientific argument. Read the [review disposition](decision.md) for changes in priority. There is no new device result.

## Independent authorship and review

All participants inspected the product repository `jackgumpe/eledgercare`. The [assignment](assignment.md) and [canonical ledger](../../../INDEX.md#wp-0104--competing-architectures-for-two-row-decoding) pin roles, paths and publication commits. The parent was `b76ed94986a86f0ba99654179a5bfe48362c5792`. First proposals used the same reservation revision `97e0d427aeb063af4d93aad10c3c70d5e2a8323f`. Each author received a separate question without the other current returns. The author commits and reports are unchanged. The chair owns the comparison, replay, consolidation and communication.

| Return | Branch and worktree | Source or result |
| --- | --- | --- |
| [/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0104/001_2026-12-28_research_eld-rd-carbon.md) | `research/wp-0104-grouping` in `w104-team` | `49c4cdae32a33d3605bbd2ef7438b6cc7c5c105e` |
| [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0104/002_2026-12-28_research_eld-decoder-systems.md) | `research/wp-0104-device` in `w104-systems` | `2bab32aad992bdfb304cdb2eafb7875c3ba86a14` |
| [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0104/003_2026-12-28_research_eld-decoder-discovery.md) | `research/wp-0104-independent` in `w104-discovery` | `66499320ef2d9c6ad3254ff2e415c48e47162771` |
| [/004 eld-fixture-fable](../../agent-reports/eld-fixture-fable/WP-0104/004_2026-12-28_research_eld-fixture-fable.md) | `research/wp-0104-attribution` in `w104-fable` | `aac65dbe26a0f119c8daf9a5a1658c69ed689ac7` |
| [/005 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0104/005_2026-12-28_review_eld-owner-probe.md) | `review/wp-0104-runtime` in `w104-claude` | `4fa60cf8676ebb4eacaa973943aabc19637df623` |
| [/006 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0104/006_2026-12-28_review_eld-math-reviewer.md) | `review/wp-0104-models` in `w104-gemini` | `b51f27fa8979e2161f8b83d6fc1c28b7137fbf52` |

- Native OpenAI sessions preserved their existing roles. /001 continued `01a2b856-7997-7780-a6d6-5dd786a8932a`, /002 `01a2b856-c062-7491-9335-de649ba3919d` and /003 `01a2b856-9cc9-7900-974f-5613909de3ee`. Requested gpt-6.3-astra at max, xhigh and xhigh respectively. No separate backend or applied effort attestations.
- /004 [Claude Fable receipt](architecture.json) names `claude-fable-5-2`, high requested. Its two schedules exposed a non-identifiability issue and avoided treating a future histogram as a selection rule. The chair and reviewers restricted its bound and rejected its cross-overlap estimator. Preserve the submitted memo as evidence of that difference.
- /005 [Claude Opus receipt](runtime-review.json) names `claude-opus-5-6`, xhigh requested. Both Claude routes were separately metered under the requested model IDs. Applied effort was unexposed. The recorded list-price fields are provider estimates.
- /006 [first dispatch](math-interruption.json) exited 143 with no returned bytes, session identity or observed usage. The cause is unknown. The same isolated tree remained clean at the inspected revision. [Completed dispatch](math-review.json) used the same requested Gemini 4 Neon xhigh route via Antigravity. The CLI returned session `716ab39e-ac50-434f-a71f-17412000a616` and usage, without independent model or effort metering. There was one valid /006 report. This makes seven contributor dispatches including the interruption. The six-turn pilot in the [LLA proposal](../../../research/workspace-lla/MODULE.md) remains an offline model. No assertion of pilot conformance.
- /005 and /006 independently accepted the offline map on `601cee58589a289f58aa77ca33975b2bf5e52264`. [Decision](decision.md) at `4bbb027fc8982f8c4296b4b486167b80f5523ff5` reconciles objections, with a navigation note added to the map. The scientific source, claims as reviewed and reviews themselves remain available on their exact revisions. [Print](../../research/WP-0104/brief.pdf) and [interactive](../../research/WP-0104/map.html) editions at `cc027f3a57cc6ac51727680a81f83e58978bae8b` summarize the disposition. These are chair-verified supplements.

## Verification

Use the existing local tools from the product root. The core checks use only the Python 3.12 standard library. The optional print build points to the existing WP-0099 document tools. The Node test uses an isolated headless Chrome profile, no server and GPU acceleration disabled. Use a fresh private output directory for its profiles and screenshots. The historical chair directory was under `~/eLedgerCare-Speed/WP-0104/chair`.

```bash
set -euo pipefail
co=docs/coordination/WP-0104
rd=docs/research/WP-0104
old=docs/research/WP-0103
prior=docs/coordination/WP-0103
python3 -I -B "$old/recount.py" | diff - "$prior/summary.json"
python3 -I -B "$old/budget.py" | diff - "$prior/budget.json"
python3 -I -B "$rd/check.py" | diff - "$co/checks.txt"
python3 -I -B "$co/brief.py"
pdfinfo "$rd/brief.pdf"
pdfinfo -url "$rd/brief.pdf"
node "$co/map-test.mjs" "$HOME/eLedgerCare-Speed/WP-0104/chair"
sha256sum --check --quiet "$co/SHA256SUMS"
```

The prior two files matched byte for byte. The [new checks](checks.txt) cover all 3,088 possible starts, 14 causal walks, threshold crossings, schedule reversals, logical byte and time arithmetic, 144 small routed pairs, seven overlap levels and 3,570 tiny schedules. The additional [premise check](decision.md) passed both windows and all cutoffs. The first development invocation passed one tuple instead of its fields to the oracle loader. Corrected before freezing and reran. The initial Typst draft parsed a subtraction as a name. Added spacing and rebuilt. A link scan during drafting reached pending reviewer reservations. Checked again after all returns.

The printed file rebuilt identically under typst 0.14.9 with Typst 0.14.2, two US Letter pages and three working source targets by revision. Used `pdftoppm -png -r 88` and inspected both pages. Node 24.18.0 and Chrome 159 checked all six branch controls at widths 1,220 and 390 px, all 202 window and cost settings, every bar and winner against the CPU transcript. Desktop and mobile layouts were inspected. All cost estimates in the map are hypothetical. Files exported with common stem `~/Downloads/eLedgerCare-WP-0104-Two-Row-Architectures` match the published bytes.

[Inventory](inventory.txt) includes every changed path and both shared ledgers. [SHA256SUMS](SHA256SUMS) includes packet artifacts and reports except itself. The chair published and compared each branch tip, verified exact author attribution and kept all six new worktrees sparse. After checking clean publication and integration, the chair narrowed each new worktree to its packet and author report to return disk space. No previously existing checkout was changed by this operation. The main product tree retains all earlier material.

The prior device evidence was read offline. No new model, CUDA run, timing claim, training, installation, policy change, application work or release follows.
