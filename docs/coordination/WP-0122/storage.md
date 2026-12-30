# Five reversible sparse conversions

Jack authorized exactly the five worktrees listed below after the [read-only review](../WP-0121/git-review.md). Each was a completed eLedgerCare investigation returned to the Ubuntu chair by its named owner. The closed assignments and publications are in the [ledger](../../../INDEX.md#wp-0065--native-linux-single-page-baseline-and-cache-decision), WP-0065 through WP-0067. No other project, worktree or stale registration was reduced.

| Checkout under /home/eledgercare/dev/eledgercare-worktrees | Owner | Branch |
| --- | --- | --- |
| w065-claude | eld-owner-probe | review/wp-0065-runtime |
| w065-fable | eld-fixture-fable | research/wp-0065-cache |
| w065-gemini | eld-math-reviewer | review/wp-0065-math |
| w066-gemini | eld-math-reviewer | review/wp-0066-replay |
| w067-gemini | eld-math-reviewer | review/wp-0067-replay |

The [receipt](sparse.txt) records the exact heads, clean checks, allocated sizes and filesystem observations before and after. Each path had the expected local owner and Git common directory. We verified the branch against the closed record and the live remote, the exact merge base against the integration branch, no tracked, untracked or ignored changes, no worktree lock and no open files under the checkout with lsof. The owners' reports matched the integrated files byte for byte. All checks were repeated after conversion.

For each verified checkout the chair applied `git sparse-checkout set --no-cone --stdin` in that directory. Patterns retained top-level files and the reporting guide, template and reports for the checkout's packet. Before conversion none of the five used sparse mode. The checked-out files can be restored by `git sparse-checkout disable` from the chosen directory when enough space is available. No branch, object, report, commit, tag or registration was deleted. No global Git option changed.

Free space rose from 10,942,894,080 to 12,926,418,944 bytes during the operation, about 1.85 GiB recovered. This volume measurement includes concurrent filesystem activity. The GPU admission threshold remained 11,005,853,696 bytes. The 36 obsolete registrations from the earlier assessment were outside the approval.
