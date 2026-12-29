# WP-0117 / 007: Recheck of the history correction

- Report path: `docs/agent-reports/eld-owner-probe/WP-0117/007_2026-12-29_review_eld-owner-probe.md`
- Category: review, non-author recheck
- Author / agent ID: eld-owner-probe
- Requested route: `claude-opus-5-6`, effort xhigh
- Observed model / effort: `claude-opus-5-6` as exposed by the session. Effort not exposed
- Environment / session: Claude Code CLI, `291c5a17-29fd-41d0-9530-6ab6bcc84e7c` per dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T23:30:40Z, last clock reading
- Repository / branch: jackgumpe/eledgercare, `review/wp-0117-recheck`
- Amendment base: `60e1358f4b663fda369339ff93c1d7f182e57854`
- Inspected revision: `a527f4c9b364ba8ed43dbc0cdb550242d459d855`, clean
- Upstream role: I wrote the /001 objection. I wrote none of the amended text
- Status: accepted
- Next owner: eld-coordinator, /003

## Disposition

**The amendment resolves my mandatory /001 correction. No further correction is required for this discussion.**

## Findings

**Reachability holds.** The runs agree through 863. The guard at 864 bans only 223, and the recorded history contains 223 there. The ban depends only on earlier IDs, so B can never produce that history, whatever its scores or certification result. B's later path remains unknown, as stated.

**The endpoints are now separate.** The policy test starts all arms from the original pages and lets each follow its own path from 864. The optional test at 1995 covers one separator on A's path and cannot rank policies. Preferring A if only one arm can run is a stated judgment, not a measured win.

**The aligned-box claim is correct.** After a rescue, both matching contexts shift by one ID. Their distance stays at most 990, so the earlier successor remains in range and is banned next. Source lines 608-623 agree, given the empty whitelist used in these runs. WP-0115 confirms that all three earlier tops already led under the page rule alone.

**The brief agrees with the findings.** It explains the split at 184, limits the 1995 test to A's path and counts misplaced valid boxes as challenge failures.

## Checks I ran

| Check | Result |
| --- | --- |
| `paths.py` | Passed, matches `paths.txt` |
| `exhibits.py` | Passed, matches `exhibits.txt` |
| `count.py` | Passed, matches `count.txt` |
| `tables.sha256` | Passed, covers both tokenizer tables |
| `inputs.sha256` | Passed |

I also opened the guard source and its call site, WP-0115 findings lines 18-51, and selected lines of the findings and brief. Other readings were supplied in the dispatch.

## Optional clarification

Brief line 109 still describes the loss as blocking the "only affordable spelling" of 107. That is accurate debate history. The findings carry the stronger point that harm can occur even when other spellings fit.

## Future experiments only

The findings already include paired aligned and moved cases, reference boxes and logging of newly banned winners. These do not block this amendment.

## Gaps

Diff commands were outside the permitted list, so I did not confirm that memos and votes are unchanged. I did not render the brief, test its links or regenerate tokenizer tables. No command was denied. I changed no files.