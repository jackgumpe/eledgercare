# WP-0101 / 004 · Whole-window prediction on native Linux

- Report path `docs/agent-reports/eld-coordinator/WP-0101/004_2026-12-28_verification_eld-coordinator.md`
- Category verification, [reservation /004](https://github.com/jackgumpe/eledgercare/blob/17b450b733c65efba43c6ad311355917efb82c04/INDEX.md#wp-0101--live-prediction-from-the-emitted-prefix) and [assignment](../../../coordination/WP-0101/assignment.md)
- Author and publisher `eld-coordinator`, Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. The coordinator binding records OpenAI gpt-6.3-astra max. No separate model or effort metering for this turn.
- Environment Linux x86-64, CPython 3.12.3, isolated 3.12.10 with Torch 2.13.0+cu130 and a single RTX 5070 Ti
- UTC 2026-12-28T05:06:17Z
- Repository `jackgumpe/eledgercare`, branch `coordination/bootstrap`, worktree `/home/eledgercare/dev/eledgercare`
- Base `6aedb22bb193d47b62241bb041e3f895c3027924`
- Frozen source `afd878efade12a0e13714c08a0ed628b9dd2a0ef`, reviewed integration `4025ce6658144341e62b0171f7b0f62cc8396933`, live release `4d50c0aa297fad2a166cb6bc2f6f1d1023ae2f07`
- Scientific deliverable `912ab785db1065c8486a813d9343b809f692739f`, printable brief `9ffc023737aa0d89e512e85828180490d7dc6978`
- Previous chair report [WP-0100 /004](../WP-0100/004_2026-12-27_verification_eld-coordinator.md)
- Related reports [WP-0101 /001](../../eld-decoder-systems/WP-0101/001_2026-12-28_implementation_eld-decoder-systems.md), [/002](../../eld-owner-probe/WP-0101/002_2026-12-28_review_eld-owner-probe.md) and [/003](../../eld-math-reviewer/WP-0101/003_2026-12-28_review_eld-math-reviewer.md)
- Status accepted for this diagnostic. Next owner Jack.

## Summary

The model accepted 37 of 73 guesses on short and 981 of 1,326 on dense. Corrected and accepted predictions preserved all checked serial behavior. The one-follower implementation took longer in five of six matched pairs. Median paired time rose 11.45% and 10.91% respectively. The dense case reduced rounds by 34.09% and increased evaluated positions per layer by 11.99%. Exactness passed within scope. The speed criterion failed.

This is the chair’s verification and disposition. The live source is mine. The independent oracle, Opus source review and Neon evidence review have separate authors.

## Objective and acceptance criteria

Jack agreed to try prefix-only guesses during native Linux generation and check whole windows before measuring speed. The [plan](../../../coordination/WP-0101/plan.md) required repeated serial controls, agreement on both prediction rules, exact recovery at prescribed checkpoints and full accounting of discards, including stop. One stock warm-up and the same two fixture checks as the successful previous series had to pass first. Timing could justify a larger comparison only if prediction won in every assigned pair.

## Inventory and effects

[Complete inventory](../../../coordination/WP-0101/inventory.txt) and [packet hashes](../../../coordination/WP-0101/SHA256SUMS) cover the path groups below. The shared ledgers remain mutable.

| Scope | Change |
| --- | --- |
| `docs/research/WP-0101/` | Independent oracle and memo, proposal, live probe, schedule, worker and supervisor, scorer and tests, complete JSON records, reconstruction, scientific report and brief |
| `docs/coordination/WP-0101/` | Assignment and plan, input pins, review and lease receipts, CPU and corruption checks, summary, PDF build, verification and manifests |
| Reserved authors’ `docs/agent-reports/*/WP-0101/` | Individual /001–003 publications. This /004 and inventory are reporting metadata after the scientific deliverable. |
| `INDEX.md` and `CURRENT.md` | Open, route, record dispositions and close. The chair publication receipt follows its commit. |
| `~/eLedgerCare-Speed/WP-0101`, `~/dev/eledgercare-worktrees/w101-*` and `~/Downloads/eLedgerCare-WP-0101-Predictive-Decoding.pdf` | Private checks, service data and review records persist locally. Three owned sparse worktrees retained. Matching PDF exported. |
| Runtime and remote | One temporary user service and sole lock returned. Normal pushes only to the four assigned branches. Reviewer routes used existing accounts. No dependency, model, training, product, other project or machine configuration change. |

## Decisions and verification

The live lookup and independent oracle share a rule, implemented with different searches. The post-run reader uses absolute slices. Both policies had exactly the same opportunities, so timing one avoids duplicating a comparison without a new prediction sequence. The [study](../../../research/WP-0101/findings.md) gives the equations, counterexample, observed recovery, matched clocks and cost hypothesis.

| Operation | Evidence and result |
| --- | --- |
| Independent CPU proposal | `eld-decoder-systems` session `01a2b856-c062-7491-9335-de649ba3919d`, requested native gpt-6.3-astra xhigh without separate metering. Source `f097bf2862094e553aca753d829f6e30fd769066`, /001 `7efe8584e384f3d470dd3297a4aff53e4dc9547e`. Every recorded proposal path matched. |
| Independent source review | [Opus receipt](../../../coordination/WP-0101/source-review.json), /002 `07562eafcb55b98e104c079221eceae285045515` at the frozen source. Claude Code session `6e4ec4f3-90b7-4014-9778-16a705786c6e` metered claude-opus-5-6. Requested xhigh effort was unmetered. The previous recount initially lacked a historical file in the sparse checkout, then passed after the directory was included. |
| [Release operations](../../../coordination/WP-0101/release.json) and [verification commands](../../../coordination/WP-0101/verification.md) | Integrated checks, stock startup and fixtures, eight audits and twelve timed calls passed. Checked raw evidence, process exit, resource return, installation, pinned model, notices and rasters. CPU script, negative checks, recount and PDF reproduction passed. |
| Independent evidence | [Neon receipt](../../../coordination/WP-0101/math-review.json), /003 `4f956ac93dc6ef26399ee7e9c29d82318da4e77f` at the scientific deliverable. Antigravity CLI 1.6.4, session `06bbb08f-6116-4f1f-8dab-0eb8331fa175`. Requested gemini-4-neon-xhigh with xhigh effort. No independent backend or effort metering. Five offline checks and an independent arithmetic reconstruction supported acceptance. The verification note states the conditions behind the reviewer’s cost bounds. |

[Base to scientific evidence](https://github.com/jackgumpe/eledgercare/compare/6aedb22bb193d47b62241bb041e3f895c3027924...912ab785db1065c8486a813d9343b809f692739f) · [Probe](../../../research/WP-0101/probe.py) · [Evidence](../../../research/WP-0101/evidence/) · [Timing and counts](../../../coordination/WP-0101/summary.json) · [Brief](../../../research/WP-0101/brief.pdf).

## Limits and handoff

No real control failure occurred. Treat any future failed timed serial comparison as inconclusive despite the machine label. The state samples cannot exclude a transient difference between checkpoints. These are two three-page synthetic windows in one warmed service. Longer independent documents, cold starts, uninstrumented timing and production use remain untested. The elapsed difference cannot be assigned to a single operation.

Retain serial execution as comparator. My next recommendation is to hold guesses fixed and isolate the repeated device position reads while preserving every layer check. No successor execution is released here. The assigned deliverables and /001–003 were published unchanged and verified remotely. This /004 awaits its own receipt in the ledger.
