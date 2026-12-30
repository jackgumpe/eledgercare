# Which parts of the eLedgerCare repository are worth keeping locally?

**Keep all branch histories. No merge is needed to recover work at the checked tip.** The first practical storage option is a reversible reduction of five completed working copies. The second is a review of obsolete registrations for expired memory-backed checkouts. Both actions remain proposals.

## What the inventory covers

The [inventory program](inventory.py) ran with optional Git writes disabled, against only jackgumpe/eledgercare. We brought the checkpoint forward during WP-0121 because the volume was near the 10 GiB plus 256 MiB admission requirement. [The snapshot](inventory.json) records the UTC time, full integration revision, refs, reachability, worktree flags, selected sizes and content checks. Scope ends at this revision. Normal later WP-0121 publications require a final ref recheck. Other repositories, external models and machine caches are outside this inventory.

There were 217 local branches and 372 live remote heads. All had zero commits outside `coordination/bootstrap`. Every remote tracking ref matched its live counterpart. The 155 remote-only branches also had no unique commits beyond the integration branch. There were no tags and no missing objects in this check. The live default pointed at the integration branch. No open pull request appeared in the scoped GitHub query. The GitHub API returned no branch flagged as protected and no repository ruleset visible to this account. The ownership agreement still protects the integration branch, all source and report pins, historical evidence and assignments.

At this snapshot the registry contained the coordinator root, 139 existing secondary worktrees and 36 missing temporary checkouts. The existing secondary worktrees used about 2.75 GiB together. For this snapshot 599 report paths were present. Every available secondary checkout showed zero tracked changes, untracked files and ignored entries in the status scan. That observation cannot establish that no process has a file open, that an owner is finished, or that disk space is available to remove. Preserve all current worktrees and reservations while the packet is active. Do not treat a missing working directory as an abandoned branch.

## Proposed order of work

1. **Retain evidence and histories.** Keep the integration branch and all contributor branches, including remote-only refs. Independent checks resolve those revisions. There is no work to merge from the scanned tips. The largest reachable blob is an earlier diagnostic ledger of about 13.2 MiB. Rewriting it risks breaking reproducibility for little storage benefit.
2. **Offer sparse checkout to five owners.** The five worktrees below used 1,987,829,184 allocated bytes in aggregate, about 1.85 GiB. That figure is an upper bound on the savings. Before making changes, confirm ownership, inactivity, clean and ignored-file state, the exact ref on the server and reachability again. Limit any approved change to the named worktrees. Retain their branch, reports and commits. An owner can expand an individual checkout later.
3. **Inspect expired registrations.** The 36 entries under `/dev/shm` had no corresponding checkout. Each recorded tip was published and merged. The dry run listed exactly 36. Their administrative folders occupied about 93 MiB on disk. A separate read-only check compared all 36 saved indexes with their recorded tips using GIT_INDEX_FILE and git diff-index --cached --quiet. Each matched. The 80 distinct nonzero old and new commit IDs in the 36 HEAD logs were reachable from the snapshot. We found no worktree lock marker or file under a worktree-local refs directory. Verify these observations and check for private state and stashes again before any approved removal. Expired RAM files themselves would release no space now. Never apply a blanket prune.
4. **Defer branch deletion and history changes.** Space used by stale administrative metadata and checked-out content is separate from the object store. No case for a history rewrite or branch consolidation was identified.

| Checkout | Branch | Verified tip |
| --- | --- | --- |
| w065-claude | review/wp-0065-runtime | `6f39e4e83c2528e18d1ebca48203117284cd8e07` |
| w065-fable | research/wp-0065-cache | `decc763ced9ed97c64b93f98b73f4d053669b90f` |
| w065-gemini | review/wp-0065-math | `be43f97e6c802c2c42585d893ee6e99fecd7a5f7` |
| w066-gemini | review/wp-0066-replay | `3b27f477fa46b3004d5813735b1fd3d919f634c9` |
| w067-gemini | review/wp-0067-replay | `0fc26c5fffc0b5312aca85076550cd67f1950a9c` |

## Integrity and limits

The 22 coordination manifests for WP-0099 through WP-0120 covered 3,308 entries. WP-0099 resolves its paths under `research/workspace-lla`. All passed. The 14 manifests named `offline-inputs.sha256` through WP-0121 also passed across 2,515 entries. Counts include repeated paths across packets. This tests bytes covered by those lists. Some older material is outside their coverage. A non-merge history scan found one modification to a canonical report, the prepublication reconciliation of WP-0120 /006 at `50ad29a296635ddbdbe6fea3218e4b31e00014fb`. The ledger records the reconciled version as the publication. We found no evidence in that check of a later alteration to the published version.

Read-only checks included `git fsck --full --no-dangling`, `git worktree prune --dry-run --verbose`, `git count-objects -vH`, `git ls-remote --symref origin HEAD`, the inventory program, checksums, a scoped open PR search and GETs for the protected-branch list and repository rulesets. These observations are point-in-time. No cleanup, sparse conversion of old worktrees, branch deletion, ref pruning, history rewriting or unrelated project access occurred. Review any proposed change with Jack and the owners first.
