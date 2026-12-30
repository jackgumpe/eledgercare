# Reproducing the nine-window syntax trial

Read the [decision and measurements](../../research/WP-0118/findings.md), [protocol](plan.md), [selector proof](../../research/WP-0118/policy.md), [geometry model](../../research/WP-0118/layout.md) and [adversarial controls](../../research/WP-0118/challenges.md). All evidence is synthetic. The [short review table](review-points.txt), [every box in points](boxes.tsv) and [page-level data](details.json) preserve the units and denominators, including failed pages. A start record marks an attempt. A valid record means the runtime and audit checks passed. Only the separate quality calculation awards recovery.

## Exact evidence

All revisions are in jackgumpe/eledgercare, integration branch `coordination/bootstrap`. Source, evidence and publication use distinct commits.

| Stage | Revision |
| --- | --- |
| Prior debate | `035a6414360ad6251db502ca3a546b2403883584` |
| Reservations | `d692abcc805d4d80c638c05a3ff4e017f0832bf1` |
| Integrated policy and challenges | `32964c2dbb431285d07818210b2de7652dcb584e` |
| Synthetic material and CPU test source | `090442f902089662c6809c77c4a24bd9065cab4e` |
| Independent runtime review candidate | `e8fdae85475beb32e56961d52fc38bdc2335645d` |
| Source review receipt | `8dba079bd2e24012ac2bb6f6a200c18243ebbbe4` |
| Single-use release | `35d47d09bc12a3e96bcafa9978a1c57e82fe9809` |
| Raw evidence and recount controls | `574dfb9468c9ddef02a1acb8d3c65d204452cdfa` |
| Outcomes and retrospective diagnostic source | `2b95a31dd991150964fa457cca578228b1bb4ee5` |
| Outcome freeze | `d36df0bc6a594a9efed2f44aa3ed4cd4967a4148` |
| Independent mathematics review candidate | `a316b68e3d8603e73199dcb2093d36b6b899a282` |
| Three-page presentation of the reviewed data | `6e21071850909e9541b0f2de8ec7018f297e9b1f` |
| Review disposition | `2ced82c4434217f7722fd5b81010ac7f612b616f` |

| Report and author | Source or inspected revision | Report publication |
| --- | --- | --- |
| [/001 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0118/001_2026-12-29_review_eld-owner-probe.md) | `e8fdae85475beb32e56961d52fc38bdc2335645d` | `eaddc2cfdad199a10b1af6bab103a0aeb549ee34` |
| [/002 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0118/002_2026-12-30_review_eld-math-reviewer.md) | `a316b68e3d8603e73199dcb2093d36b6b899a282` | `6bdd6e0047e64a0e96aeec6c94d201b044477671` |
| [/004 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0118/004_2026-12-29_research_eld-rd-carbon.md) | `e0992c71c69f808e65256ccb592d93e42f348d23` | `a141a7de48bcbf8d15b04e04607d9e0ca62197d1` |
| [/005 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0118/005_2026-12-29_research_eld-decoder-systems.md) | `7d4e2daebef111cb9d1a3f3a47525370a3287a44` | `049abbe6549608a7906e84752cd7e84365942e5c` |
| [/006 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0118/006_2026-12-29_research_eld-decoder-discovery.md) | `e4529b4d924e0df79c091a4f46cdeeb10ebf7284` | `cd33bed21ac28ffaf5c3784ab27b3d376b520b50` |

Ubuntu Codex coordinator `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` issued the [assignments](assignment.md) and approved one series under Jack’s approval of the WP-0117 recommendation. The native team used three continuing worktrees. The [selector report](../../agent-reports/eld-rd-carbon/WP-0118/004_2026-12-29_research_eld-rd-carbon.md) retains the historical ID. Its author corrected a draft category before the first publication. There were no changes to its scientific content. From the reserved dispatch the chair staged a separate copy for /006 with the following read-only extraction into the private edge directory.

```bash
git archive e0992c71c69f808e65256ccb592d93e42f348d23 docs/research/WP-0118/policy118.py | tar -x -C "$HOME/eLedgerCare-Speed/WP-0118/edge" --strip-components 3
```

The content digest was `412c31449219b6bc99639886186ac5ac19ebaf28d9bf12efc4f19d509e03fca9`. That suite found 44 passing cases across 132 calls and verified 32 proposed intervention completions. The chair repeated the tests after integration. All contributors' reports were committed in their own worktrees. The chair pushed unchanged, verified exact remote heads and merged without squashing.

## Independent review and limits

[Opus receipt](source-review.json) establishes Claude Code 2.1.358, request `--model claude-opus-5-6 --effort xhigh` and matching metered model. The session ID passed on dispatch and returned in the provider JSON was `57e2b443-42dd-4c8a-a915-2eaa531c3ba1`. The reviewer noted a different identifier in a tool-output path. We used the direct session field. Its relationship to the tool path is unknown. The CLI provided no independent effort meter. Opus accepted the bounded source, stressed that a failure before return would lose the partial sequence and requested the dense boxes be listed. The box file includes every retained strict box. A missing group has index zero. The text and registration flags are page judgments. The final two columns give a descriptive dense right-edge estimate and signed difference on accepted pages. Added after seeing A’s output, these use the paired fixture’s nominal Helvetica advances. They cannot change any score or certify ink coverage. Neither the synthetic tolerances nor the independent review guarantees that an arbitrary valid page is correct.

[Gemini receipt](math-review.json) records Antigravity CLI 1.6.5, request `gemini-4-neon-xhigh` at xhigh, session `7a46d87d-96cb-4cd9-85f1-34fa0580c5d4`. The reviewer identified Gemini Neon. No model or effort metering was exposed. The review accepted the nine outcomes, verified the complete recalculation, identified the missing closing link at the candidate and requested that the retrospective byte work explicitly retain incomplete Unicode prefixes as an open problem. The findings now link to this verification, describe the diagnostic as exploratory and show why `C2 A0` matters. The other serious explanation remains visible. Both active challenges favored changing the following coordinate. On B’s path a change of one grid step prevented the second conflict. It did not cause B’s first decision. No score, selector or evaluation rule changed after review.

## Operations and custody

Preflight free space was 10,911,502,336 bytes against the 11,005,853,696-byte admission requirement. For the chair's two inactive, published and merged eLedgerCare review worktrees, the previous reversible sparse procedure reduced the checked-out files. We verified clean tracked, ignored and untracked state, branch, remote tip and ancestry before changing the worktree settings. `w066-claude` stayed on `c7e55caf9fc55037f9128ca2d43f9b732ce19157` and `w067-claude` on `a466ea5a6649b93652e8b0965a0af6c4b55452ee`. Free space rose to 11,705,405,440 bytes before new desks. No branches, commits or reports were deleted. Each worktree can be restored with `git sparse-checkout disable` when there is sufficient space.

The [policy owner](../../agent-reports/eld-rd-carbon/WP-0118/004_2026-12-29_research_eld-rd-carbon.md) and the [independent challenge author](../../agent-reports/eld-decoder-discovery/WP-0118/006_2026-12-29_research_eld-decoder-discovery.md) separately tested the selector on CPU. The integrated candidate used only the prior Linux installation. With CUDA hidden the chair generated the new input and compared the unchanged synthetic render against its earlier record. [Frozen CPU output](cpu.txt) covers independent selectors, integrated tests, real CPU tensors on saved one-step scores, the private reader, prompt and native monitor restoration. [The release](release.json) holds the exact shell bindings, environment checks before and after, service command, process observation and independent return procedure. These historical operations are evidence of the spent lease and must not be rerun as a GPU release.

```bash
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
rd=docs/research/WP-0118
v66="$HOME/eLedgerCare-Speed/WP-0066/venv"
# Creation used prepare118.py create from 32964c2d. Verification of the retained inputs follows.
"$v66/bin/python" -I -B "$rd/prepare118.py" check
"$v66/bin/python" -I -B "$rd/cpu118.py" "$rd/evidence"
```

The [opening](../../research/WP-0118/evidence/opening.json) recorded 14,860 MiB of free GPU memory and zero compute jobs at 23:54:49 UTC on December 29. The supervisor held the exclusive lock. One process, PID 502396, ran the stock warm-up, cutoff and device fixtures, then nine independent requests. The [terminal receipt](../../research/WP-0118/evidence/terminal.json) recorded all nine valid and returned at 00:04:28 UTC on December 30. The 280 samples observed at most 7,418 MiB owned and at least 11,581,755,392 bytes free on disk. The [return check](../../research/WP-0118/evidence/return.json) verified inactive service, absent processes, lock reacquisition and release and zero compute jobs. [CPU revalidation](post.txt) confirmed the unchanged native environment, all fragment and completion checks, images and decoded results. Elapsed lease time includes measurement and verification overhead.

The nine histories contain 10,908 emitted IDs, excluding stops. The chair copied all private record JSON files unchanged to `docs/research/WP-0118/evidence/`, checked them byte for byte and added the separate return receipt. The primary recount has a closed inventory and verifies the startup receipts and input digests. For the later [byte diagnostic](boundary118.py), the chair extracted only the relevant fragments with `"$v66/bin/python" -I -B "$co/boundary118.py" "$modeldir/tokenizer.json"`. The [receipt](byte-parts.json) and standard-library check establish the character boundary at the recorded comma. No alternate generation was performed.

## Offline reproduction

Use the repository root on a little-endian Linux host with Bash, CPython 3.12.3, standard library and GNU tools. The checks below use the archived fragment receipts, PDF bytes, truth and raw evidence. They do not load the model or require a device. The [offline manifest](offline-inputs.sha256) covers the pre-release sources and recorded inputs. The [packet digests](SHA256SUMS) include the new evidence and reports. The [inventory](inventory.txt) includes the routing edits and digest list itself. The chair checked a separate Git archive. The chair also rendered the fixtures from that archive with the pinned PDFium installation and reproduced the brief with [the existing offline Typst package](brief.py).

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
co=docs/coordination/WP-0118
rd=docs/research/WP-0118
sha256sum --check --quiet "$co/offline-inputs.sha256"
python3 -I -B "$co/boundary118.py" | cmp - "$co/boundary.txt"
python3 -I -B "$rd/policy118_test.py"
python3 -I -B "$rd/layout118_test.py"
python3 -I -B "$rd/challenge118.py"
python3 -I -B "$rd/check118.py"
python3 -I -B "$co/crosscheck.py" | cmp - "$co/outcomes.txt"
python3 -I -B "$co/independent.py" | cmp - "$co/independent.txt"
python3 -I -B "$co/inspect118.py" | cmp - "$co/review-points.txt"
python3 -I -B "$co/boxes118.py" | cmp - "$co/boxes.tsv"
sha256sum --check --quiet "$co/SHA256SUMS"
```

The [main recount](../../research/WP-0118/recount118.py) regenerates the complete result with the argument `details` or the short result without arguments. The [second calculation](independent.py) uses a separate suffix index, a full sort of every recorded vector and a separate grammar restricted to the observed markup. It compares the winning scores, observed IDs, literal lines, strict failures, identifiers and top positions against the receipts. It deliberately does not reuse the policy or grader. It cannot independently certify every unrecorded score or future vocabulary. The pinned tokenizer check above re-decodes all returned IDs and witnesses in context.

## Disposition

Both alternatives recovered all 138 lines and 66 order occurrences on original pages 184–186. Native retained 92 lines and 44 occurrences. A also recovered the new moved-order page. B preserved an invalid native decision when a higher-ranked fragment was uncertain. The aligned control returned one shared box for two separate orders in every arm, so the risk of barring a correct coordinate remains unresolved. Give A the next test, retain B as a comparator and first demonstrate separate headers with a true repeated coordinate. The lease ended. This disposition releases no further work.
