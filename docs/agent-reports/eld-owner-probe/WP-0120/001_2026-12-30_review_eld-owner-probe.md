# WP-0120 / 001: Source and runtime review of the rule B choices

- Report path: `docs/agent-reports/eld-owner-probe/WP-0120/001_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0120 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` as reported by the environment. Effort xhigh was requested and is not exposed to me.
- Execution environment: Claude Code CLI, session `85190e76-70aa-4500-9dc6-c4095b4d22d6` as supplied by dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T01:12:10Z
- Repository / branch: jackgumpe/eledgercare · review/wp-0120-runtime · w120-claude
- Base and inspected revision: `f9da6905cfdd9fdb0e69098d986a859d3e055e22`
- Status: changes-requested, one text correction
- Next owner: eld-coordinator

## Decision

**I accept the offline measurements.** I accept the ranking as a proposal once `choices.md` discloses the known loss below. I authored none of the reviewed work.

## Required correction

The first experiment keeps B's original uncertainty rule but leaves out the earlier moved layout (WP-0118 slot 8). There, that rule stops at rank 9, before two spaces at rank 37. On that saved history the proposed rule would therefore abstain and repeat B's 4/6 orders. A retained 6/6 on the same layout.

State this beside the experiment. Then either include the layout as an expected loss or test the byte proof as a separate arm.

## Does the experiment overpromise?

Its wording is careful, but its reach is narrow.

- A already scored 6/6, 6/6 and 66/66 on the three chosen cases. Horizontal B can tie A there but cannot beat it.
- On the 66-order register both B rules choose ID 262 at the only edit. A deterministic run would repeat the archive, so it is a regression control.
- Only the two wide continuations add new evidence.

The strongest engineering alternative is to keep A and look for a case where its restored space causes a copied payload or lost row. No retained case shows that.

## Source findings

- **Horizontal filter.** It skips line breaks and stops at unknowns, controls and missing certificates. `rank120.py` also applies the byte proof in this mode, so no mode runs the exact proposed rule. The result is the same on the three chosen cases, where no unknown precedes 262.
- **One veto.** Both searches stop at the page marker at rank 3. Zero of two is correct.
- **Masks and bytes.** Both mask digests, the ranks and the budgets reproduce. ID 227 is excluded only at a closed boundary.
- **Separate reading.** The view is built without the answer key and leaves the raw failures intact. The constructed stale top and copied payload both parse cleanly, so it must stay diagnostic.

## Rollback

Fable's equivalence holds only with exact state restoration, which the pinned code does not provide.

- The streamer emits a token before the next forward pass (model source, line 1184), so an alarm arrives too late to withdraw it.
- The cache carries its own page counter (line 517), and the page guard's scan position only advances (line 588). A one-token swap of ordinary IDs leaves both counts right. Longer horizons or a page marker may not.
- The cache still needs a one-entry crop, and the recorder rejects a shortened history (`probe118.py:191`).

These points support ranking retry second.

## Verification

| Operation performed by me | Result |
| --- | --- |
| Status and HEAD | Clean, expected revision |
| `sha256sum` on the offline inputs | Pass, no output |
| `progress120.py`, `watch120.py`, `alternatives120.py` | Pass |
| `rank120.py`, `independent.py` | Pass, output matches the supplied results |
| `test120.py` | 6 tests pass |

I read all four packet programs, three design memos, the byte classifier, parser, strict reader, recorder and decode loop. I also searched five records in `pieces.json`. The selector, `rank120.py`, `independent.py` and /007 came as supplied readings.

## Limits, not blockers

- Token spellings between newline and two spaces rest on the chair's tokenizer receipt. I could not check them against the tokenizer.
- The input manifest has no WP-0120 entries, so only the commit binds `pieces.json`. Add its hash at closeout.
- I did not verify the count of five excluded prefixes, cache cropping, tie behavior or timing.
- No denials occurred.

## Handoff

eld-coordinator corrects `choices.md`, then adds the verification link and PDF. An amendment check can be limited to that text.