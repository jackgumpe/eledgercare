# WP-0112 / 007 · Architecture proposals and the two challenges that changed the discussion

- Report path `docs/agent-reports/eld-coordinator/WP-0112/007_2026-12-29_verification_eld-coordinator.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/d1ce7cf62696238dbef58d4bce972023ac32baba/INDEX.md#wp-0112--architectural-brainstorming-after-eleven) · [Assignment](../../../coordination/WP-0112/assignment.md)
- Verification · author and publisher `eld-coordinator`. Ubuntu local Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec`. The handoff records GPT-6.3 Astra max. No separate backend or effort meter in the shell.
- 2026-12-29T05:30:01Z · Ubuntu Bash, Python 3.12.3, Git 2.43.0 · `jackgumpe/eledgercare` · `coordination/bootstrap` at `/home/eledgercare/dev/eledgercare`
- Base `cff46484066dddfdcb51cc731c5ad5b1f88b2308` · [deliverable](https://github.com/jackgumpe/eledgercare/compare/cff46484066dddfdcb51cc731c5ad5b1f88b2308...994a3a07d51a1314aed9079e42f7904cf618e387) `994a3a07d51a1314aed9079e42f7904cf618e387`
- [Previous WP-0111 /006](../WP-0111/006_2026-12-28_verification_eld-coordinator.md) `1362decddbd76ba135e0659883aaf210a3718227`. Related WP-0112 /001–006 and /008 linked with full revisions in the [verification record](../../../coordination/WP-0112/verification.md).
- Status accepted for discussion only. Author verification with separate reviews. Next owner Jack.

## Summary and decision

Jack asked for familiar and creative alternatives before difficulty tiers, with a longer synthetic document before new experiments. [The discussion](../../../research/WP-0112/README.md) traces each mechanism to a worked example, objection, observations and stopping condition. The leading scheduling assumption changed. Opus /005 challenged the implied payoff and proposed refill. My two reconstructions agree on 3,131 unit rounds compared to 4,389 for adjacent pairs. /008 accepted the revision. A real pair shares only a small part of a step under /003. There is no speed result here.

Neon /006 highlighted the short window's small contribution to all expert uses. In the two qualification histories the best ordered reuse is 5.17% of all uses but 76.07% of the short window's slots with perfect hindsight. This rebuts a simple inference of low route overlap. Fable's constructed duplicates and my fixed-gate reading paths show different problems with accepting a line. Agreement proves neither text correctness nor multiplicity. No design was selected or promoted.

## Change inventory and evidence

The [inventory](../../../coordination/WP-0112/inventory.txt) enumerates every path changed from the parent through closeout.

| Area | Changes and effects |
| --- | --- |
| INDEX.md and CURRENT.md | Assignment, publication and routing only. No shared workflow policy changed. |
| docs/research/WP-0112 | Three native memos, integrated discussion, standard-library example checker, printable source and PDF, offline HTML. |
| docs/coordination/WP-0112 | Assignment, input digests, results, supplemental examples, display tools, CLI receipts and verification. |
| docs/agent-reports | Seven unchanged author or reviewer reports. This /007 report, closeout inventory, checksums and ledger updates follow the deliverable. |
| Outside repository | Seven assigned sparse worktrees under /home/eledgercare/dev/eledgercare-worktrees, normal owned branch publications, private eLedgerCare-Speed/WP-0112 scratch and named PDF and HTML copies in Downloads. No installs. Existing private draft read locally. |

## Verification and limitations

The [verification record](../../../coordination/WP-0112/verification.md) gives exact revisions, commands, actual CLI returns, review map and external paths. The chair dispatched three continuing native authors, one bounded Fable memo and independent runtime and math review. One runtime exchange resolved the objection. All retained returns are unmodified. An incorrect private packet field for Fable was preserved and corrected in [architect.json](../../../coordination/WP-0112/architect.json). The dispatch and response were for this packet.

At `b16940c382cbf3d13e64cb34a08f2a3a5e089983` I ran `sha256sum --check --quiet docs/coordination/WP-0112/offline-inputs.sha256`, `python3 -I -B docs/research/WP-0112/check.py` and `python3 -I -B docs/coordination/WP-0112/coverage.py`. All 23 inputs passed and both outputs matched the saved text. Both display editions reproduced. The browser checks passed for 324 schedules, 17 path settings, six duplicate cases and 126 timing settings, with layout checks across four widths. These checks cover small cases. No test of a live model, long document, hardware timing, output quality or publication priority occurred.

## Handoff

Bring the [brief](../../../research/WP-0112/brief.pdf) and [interactive cases](../../../research/WP-0112/explorer.html) to Jack before choosing difficulty tiers. A larger synthetic checkpoint comes first in empirical work. The proposed 192 pages are illustrative. No new release. The author reports and deliverable were verified on origin. The coordinator will record this report's publication separately.
