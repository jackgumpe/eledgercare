# WP-0117 / 001: Runtime challenge to the syntax and repetition debate

- Report path: `docs/agent-reports/eld-owner-probe/WP-0117/001_2026-12-29_review_eld-owner-probe.md`
- Category: review, independent and non-author
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` as exposed by the session. Effort xhigh requested, not exposed
- Environment / session: Claude Code CLI, `e209c03e-5b89-43a3-a5ed-d12e392b1f19` per dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T23:26:52Z, last clock reading
- Repository / branch: jackgumpe/eledgercare, `review/wp-0117-runtime`
- Packet base: `b77a3172918e0749cec7c9fead53d5f716feee80`
- Inspected revision: `2ea813287c65c970ec698b6dacdfed8df4ace189`, clean
- Reviewed: findings, memos /004, /005 and /006, exhibits
- Status: changes-requested, one text correction
- Next owner: eld-coordinator, /003

## Disposition

The measurements hold. A first, with B as equal comparator, is a reasonable research recommendation. The proposed test needs one correction because its shared history favors A.

## Mandatory correction

The findings say a policy run from the start "might never reach" the page 186 history. For B that is too weak. At 864 the exhibit gives B two spaces (262), while the recorded history contains one space (223). B therefore cannot produce this history. A makes the recorded choice at 864, and WP-0115 lists no other conflict in that window before 1995.

State that the test from 1994 compares one choice on A's own path. A sole clean pass there cannot rank B as a policy without a B run from its first conflict.

## Hardest objection to A first

**Proved.** Every A rescue bans the earlier successor on the next call. If the match ends at *i*, restoring the space extends it to *i+1*, which always stays inside the moving window. A correct repeated coordinate is then blocked with certainty. Greedy choice takes the runner-up, and the strict reader accepts any positive box. A can turn a visible page rejection into a silent wrong box.

This needs no budget shortage. The catalogue contains `1`, `10`, `07` and `7`, so 107 has other spellings. A's "last affordable spelling" check would miss the ordinary case.

**Measured.** In A's three successes the new coordinate already led under the page rule alone. They show neither benefit nor harm from that ban.

B avoids the ban at all four sites, but its choices trail space by 30 to 40 logits. It can act only once per header, and it can admit a copied footer.

## Source and evidence checks

- All three verification commands passed. Output matched the archived exhibits and counts.
- **Masks.** Guard lines 608-623 match the stated formula. Line 622 overwrites scores before the page rule, so any trial must save the banned values first.
- **Stops.** The forced page marker cannot be repeat-banned with a 20,000 cap and 1,024 window. EOS never enters history.
- **Ties.** B's ties on pages 67 and 124 are with ` in`, ` f` and ` on`, all impossible there. No reported choice depends on tie order.
- **Work.** Costs are unmeasured, as stated. Checks can wait until the ban set is nonempty.

## Optional clarifications

- My search of the catalogue found no fragment joining ASCII digits to whitespace or punctuation. The fused ` 107,` attack on C is constructed only. The zero objection stands.
- `count.py` hard-codes candidate IDs. It confirms ranks, not class membership.
- `inputs.sha256` omits `fragments.json` and `numeric.json`, which reviewers cannot regenerate.

## Required in any future trial

Include two short pages where a repeated order precedes boxes whose correct tops are identical, plus a matched pair where the top moves. Supply reference boxes. After each rescue, log whether the page-only winner is the newly banned ID. Count a wrong accepted box as a failure.

## Gaps

I did not run the memo examples, regenerate tokenizer tables or confirm A's cited witness at 1073. Fragment classifications rest on the moderator. No command was denied. This report is my only change.