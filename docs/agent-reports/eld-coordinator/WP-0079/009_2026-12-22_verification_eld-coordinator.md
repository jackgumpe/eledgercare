# WP-0079 / 009 · Chair verification of the Linux priority review

- **Report** `docs/agent-reports/eld-coordinator/WP-0079/009_2026-12-22_verification_eld-coordinator.md` · verification · [reservation](../../../../INDEX.md#wp-0079--linux-history-copies-and-expert-dispatch) at `8eb38467a0f574e21244eeda8ee6b8e80deeb77b`
- **Author and publisher** eld-coordinator · Ubuntu Codex `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` · OpenAI gpt-6.3-astra max as recorded in CURRENT · 2026-12-22T18:49:47Z
- **Repository** jackgumpe/eledgercare · coordination/bootstrap · /home/eledgercare/dev/eledgercare
- **Base** `41017ec05faed29cee993fcd5ab3fa50bbeded82` · [prior verification](../WP-0078/004_2026-12-22_verification_eld-coordinator.md)
- **Reviewed proposal** [experiment and mathematical argument](../../../research/WP-0079/proposal.md) `4a6f7a69a7344ce077a261c1c9fe7c9ad5517f26`
- **Deliverable** [findings](../../../research/WP-0079/findings.md) and [receipts](../../../coordination/WP-0079/receipts.json) `4a8946b583c0ddfc208acafeddcee520badc745c`
- **Status** accepted for prioritization · next owner Jack

## Objective and separation of roles

Jack asked the Linux team to convene after the Entmax validation. I treated the question as whether to retain the original order of history copies and expert dispatch, and which single comparison to recommend. The [assignment](../../../coordination/WP-0079/assignment.md) required independent openings, a frozen proposal, one challenge round and a reconciliation against saved evidence. This is chair verification of my own offline checks and synthesis. The reviewers examined the proposal in separate checkouts.

I froze my [opening](../../../coordination/WP-0079/chair-opening.md) at `5d388f2d7dd0bd9f8e707974d5d175727f3aff04` before reading submissions. The four opening reports have the reservation as parent. All four reviews have the same proposal as parent. I published each author's unchanged bytes on the assigned branch, verified the remote tip and integrated each by a merge commit. The receipts record assigned role, actual session, requested settings, available metering, start revision, report hash and full publication ID. Initial reports remained attributed to their original authors throughout the exchange.

## Review map

| Contributor | Opening | Review |
| --- | --- | --- |
| Fable · mechanisms | [001](../../eld-fixture-fable/WP-0079/001_2026-12-22_research_eld-fixture-fable.md) `9ba7a8c76832dc84787889e2abcfcd9fdc67ef02` | [005](../../eld-fixture-fable/WP-0079/005_2026-12-22_review_eld-fixture-fable.md) `7dfc01f2c20d99620d1812e15e2597e21c76434a` |
| Opus · runtime | [002](../../eld-owner-probe/WP-0079/002_2026-12-22_research_eld-owner-probe.md) `d9d64ea0e9c294cff6864fd8fe6f10f3a82d997d` | [006](../../eld-owner-probe/WP-0079/006_2026-12-22_review_eld-owner-probe.md) `510a4bf3231332c478e490d8831f732c47f5e81d` |
| Neon · evidence | [003](../../eld-math-reviewer/WP-0079/003_2026-12-22_research_eld-math-reviewer.md) `f891d40783694a45b4d611c1780775b861eee4c9` | [007](../../eld-math-reviewer/WP-0079/007_2026-12-22_review_eld-math-reviewer.md) `fd4a3f1c368eabf87ce9a0a98b1772cd5f41e0eb` |
| Astra · design | [004](../../eld-rd-carbon/WP-0079/004_2026-12-22_research_eld-rd-carbon.md) `cd334e2441786de163adcbba78e0acc49a3afe08` | [008](../../eld-rd-carbon/WP-0079/008_2026-12-22_review_eld-rd-carbon.md) `ecc3bd8c54622378943a55042b62eb66f6d58440` |

The historical ID eld-rd-carbon belongs here to the continuing native Astra contributor `01a29d68-7959-7411-94af-ce2cf24a337a`, requested gpt-6.3-astra max. The native session supplied no separate meter. Claude Code reported claude-fable-5-2 and claude-opus-5-5 with high effort requested. Antigravity received the Gemini 4 Neon xhigh request and returned usage and sessions without separate model or effort confirmation. No provider settings changed.

Fable's follow-up addressed the newly reconstructed stock kernel completions and the failed gap comparison. That exchange removed a proposed preliminary profile at the measured lengths and challenged automatic promotion of a router buffer. The two reported nominal Fable costs were USD 0.920373 and 0.878191. The receipts contain the token counts. These figures do not establish actual billing.

## Checks and results

I repeated the following offline checks on the frozen proposal using CPython 3.12.3 on Ubuntu. Inputs came from the repository.

| Operation | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0074/check.py` and `python3 -I -B docs/research/WP-0074/report.py \| cmp - docs/coordination/WP-0074/summary.json` | Prior offline checks passed and the reconstructed summary matched exactly. The [brief](../../../coordination/WP-0079/brief.md) identifies the input pins. |
| `python3 -I -B docs/research/WP-0079/check.py` frozen at `c049f0d163be4614dc5b3cf71a3f39ea00b8478f` | Recovered all six detailed host samples and matched controls, checked source, configuration and events, enumerated 720 schedules and exercised two counterexamples. |
| `python3 -I -B docs/research/WP-0079/trace.py` frozen at `e25f86504c17173f79e8ad601323ed79d6da1c17` | Matched all 26,816 kernel launches to completions and located 88 count transfers in the earlier instrumented stock window. |
| Both WP-0079 commands in order followed by `cmp` to the saved record | [Offline record](../../../coordination/WP-0079/offline.txt) `3cd5d49f9bec12cead0a6a966fe3f412e96a08cd`. Revised gaps fell short of the observed time shift on all three cases. No kernel from the matched append and conversion intervals remained outstanding at the next count read. All four reviewers report matching both checks. |
| `git show`, `git diff --name-only`, `git merge-base --is-ancestor`, `git ls-remote` and SHA-256 comparisons | Each of eight single-file report commits has the expected author and parent. The integrated bytes match the submitted and remote branch objects. The review candidate and delivered findings are on the coordinator branch. |

## Inventory and effects

| Scope | Changes |
| --- | --- |
| Repository root | `INDEX.md` and `CURRENT.md` for reservation and subsequent closeout. Repaired a literal paragraph break in the WP-0078 routing text. |
| `docs/coordination/WP-0079/` | Added `assignment.md`, `brief.md`, `chair-opening.md`, `offline.txt` and `receipts.json`. |
| `docs/research/WP-0079/` | Added `check.py`, `trace.py`, `proposal.md` and `findings.md`. |
| `docs/agent-reports/` | Added the eight exact paths in [receipts](../../../coordination/WP-0079/receipts.json) and subsequently this verification at the path above. Its publication ID follows in INDEX. |
| Local and remote | Four dedicated checkouts `w079-fable`, `w079-claude`, `w079-gemini` and `w079-astra` persist under `/home/eledgercare/dev/eledgercare-worktrees`. Private assignment and dispatch records remain at `~/eLedgerCare-Speed/WP-0079/`. The four assigned research branches and coordinator branch were published without force. |

## Reconciliation and limits

**All five positions support testing dispatch first on the measured lengths.** Start with the six-ID schedule and layout fixture, then consider eight pairs on the 222-token materials order. Preserve the read boundary, device packing, ascending expert calls, original inverse placement and native arithmetic. Keep summary reuse and ordered Entmax identical. Require exact parity and earlier complete requests. Report the three timing intervals separately. The [findings](../../../research/WP-0079/findings.md) include Astra's counterexample to attributing the entire gain to decode.

Two details in the submissions need qualification. The combined duration of the original two history intervals spans 9.188–9.967 ms across all six readings, including the order's slot 21 below the minimum quoted in /001. I summed `main_history` and `router_history` in the [reconstructed source data](../../../coordination/WP-0074/summary.json). Also, gate-order outputs sent directly to the native inverse scatter would assign contributions to the wrong slots when the gate order differs from sorted order. The [worked example](../../../research/WP-0079/findings.md#what-changed-during-review) resolves that remark in /006. Neither affects the selected proposal.

Astra favors advancing the router-key buffer after a valid miss. Opus favors considering a wider dispatch change. Fable and Neon caution that an unresolved result cannot rank either. My disposition is to stop after the one contrast, retain the native schedule on a miss, and defer the choice between retained packing and history to Jack if it arises. For materially longer prefixes first distinguish main cache updates, conversions, router keys and other growing work. No direction here establishes a speedup, a quality gain or a crossover length.

The offline examples exercised integer schedules and arithmetic only. No new tensor fixture implementation, live timing, GPU acquisition, OCR execution, training, installation, Windows activity, product edits or deployment. No prior report or evidence was rewritten. The reviewed proposal and the findings are published on the coordinator branch. The ledger records this report's subsequent publication. Next owner Jack for the research decision.
