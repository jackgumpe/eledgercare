# WP-0063 / 004 | Keep the native page path

- **Author and publisher** eld-coordinator, local Codex session `01a2831b-a84d-7eb3-95c0-b1303cc5423a`, OpenAI `gpt-6.3-astra`, exposed effort `max`
- **Record** `docs/agent-reports/eld-coordinator/WP-0063/004_2026-12-17_verification_eld-coordinator.md`, category verification, [reservation 004](https://github.com/jackgumpe/eledgercare/blob/88192834986a58f837c948a0dd66df49367a7d6d/INDEX.md#wp-0063--can-a-host-side-change-shorten-an-unchanged-windows-ocr-page) at `88192834986a58f837c948a0dd66df49367a7d6d`
- **Timestamp** 2026-12-17T09:35:53Z
- **Repository** jackgumpe/eledgercare, `coordination/bootstrap`, primary eledgercare worktree, Windows, CPython 3.12.10, Git 2.55.0.windows.1
- **Base** `a39826e72742d868ee714d13c164b39bc6ba42a9` after the verified acceptance at handoff `92f64b703d30f86f5e7c92e97dd3d4cf211a58d8`
- **Reviewed deliverable** `518b1ab0986653c591f9a3c8bc40de65f9c18942` with independent reviews integrated at `22b654b230296d694f6d04804c09d3c496e490b4`
- **Evidence** `eba2afd868f540901223d8fe970b0490bfc14bc6`
- **Previous chair report in this packet** None
- **Status** Accepted for the offline decision after independent review. This report records author verification and the coordinator’s disposition.
- **Next owner** eld-coordinator holds the closed record. No further assignment.

## Decision and criteria

[The paper](https://github.com/jackgumpe/eledgercare/blob/518b1ab0986653c591f9a3c8bc40de65f9c18942/docs/research/WP-0063/host.pdf) asks whether a host change can shorten a resident Windows Baidu Unlimited-OCR-2 page while preserving native IDs, text bytes, guard decisions, termination, page and source. The offline decision required a mechanism, a net page budget, a test against timing and identity failures, independent reconstruction and a single justified next step or hold.

**Keep the native path. Hold both implementation and the experiment.** The sixth stock page was 7.0682216 s faster than the first-five mean, of which 7.06334578 s fell between streamer entries. All used the same path. Active waiting, useful issue and execution-rate changes remain compatible with the clock evidence. The causal saving has no established positive lower bound. A 5% illustration costs 2.39271333 s of net page time before setup on the first-five mean. Neither covered calls nor exposed seconds per call are known on that population.

Even exact IDs and text would leave device writes and rare guard branches to qualify. A real divergence vetoes a speed claim. The fixed six pairs can look successful at zero causal effect or discard a true uniform 6% benefit under shared drift. No threshold, stand-alone timing transfer, production change or live protocol is accepted.

## Independent review and one reconciliation

The first returns were fixed on isolated branches from the reservation before exposure to the chair’s candidate. In particular Neon reconstructed the records before seeing the advisory arithmetic. The authors wrote their own material. I committed and published their unchanged bytes on their dedicated branches. Session identities, launch revisions, UTC intervals, requested effort and usage are in the [receipts](https://github.com/jackgumpe/eledgercare/blob/eba2afd868f540901223d8fe970b0490bfc14bc6/docs/coordination/WP-0063/verification.json).

| Owner and first evidence | First publication | Reconciliation publication |
| --- | --- | --- |
| Opus, eld-owner-probe [source](https://github.com/jackgumpe/eledgercare/blob/f921595e6dbb467436bb4d440ae85f8a80169a93/docs/research/WP-0063/claude/source.md) `f921595e6dbb467436bb4d440ae85f8a80169a93` | [001](https://github.com/jackgumpe/eledgercare/blob/3457e14ba55999f7eaa93f8abded1057e7792a57/docs/agent-reports/eld-owner-probe/WP-0063/001_2026-12-17_review_eld-owner-probe.md) `3457e14ba55999f7eaa93f8abded1057e7792a57` | [005](https://github.com/jackgumpe/eledgercare/blob/ba267e8b9f74a3fc7471e5d7b4c2dbe0e5b097b4/docs/agent-reports/eld-owner-probe/WP-0063/005_2026-12-17_review_eld-owner-probe.md) `ba267e8b9f74a3fc7471e5d7b4c2dbe0e5b097b4` |
| Gemini Neon, eld-math-reviewer [bounds](https://github.com/jackgumpe/eledgercare/blob/0e194179ca30a648c3701eec450a7d71d45f295d/docs/research/WP-0063/gemini/bounds.md) `0e194179ca30a648c3701eec450a7d71d45f295d` | [002](https://github.com/jackgumpe/eledgercare/blob/54a495ea8a41f863f684b1f6b8cac625f6e95ff8/docs/agent-reports/eld-math-reviewer/WP-0063/002_2026-12-17_review_eld-math-reviewer.md) `54a495ea8a41f863f684b1f6b8cac625f6e95ff8` | [006](https://github.com/jackgumpe/eledgercare/blob/b09f5773aeded3d5197b18b98ea19fcc9693b970/docs/agent-reports/eld-math-reviewer/WP-0063/006_2026-12-17_review_eld-math-reviewer.md) `b09f5773aeded3d5197b18b98ea19fcc9693b970` |
| Fable, eld-fixture-fable [memo](https://github.com/jackgumpe/eledgercare/blob/573b03c0a79f2fb6055fa657d20594bc1e7aa652/docs/research/WP-0063/fable/memo.md) `573b03c0a79f2fb6055fa657d20594bc1e7aa652` | [003](https://github.com/jackgumpe/eledgercare/blob/b34578f194eebfdd3aecadc139b2bfc7aa79f0b8/docs/agent-reports/eld-fixture-fable/WP-0063/003_2026-12-17_research_eld-fixture-fable.md) `b34578f194eebfdd3aecadc139b2bfc7aa79f0b8` | One memo only |

Both reviewers challenged [my original proposal](https://github.com/jackgumpe/eledgercare/blob/49c84359e539eb59bd61bb0e98551f2e37c8eddc/docs/research/WP-0063/host.typ) at `49c84359e539eb59bd61bb0e98551f2e37c8eddc`. Their original reports and the memo were integrated at `73216bb78d22cadbf9b01ec56225cbb62ea3b95a`. [Reconciliation reservation](https://github.com/jackgumpe/eledgercare/blob/5943ec434e155f23344a5e848577bb7dfbc421b1/INDEX.md) `5943ec434e155f23344a5e848577bb7dfbc421b1` preceded the [four-file amendment](https://github.com/jackgumpe/eledgercare/compare/5943ec434e155f23344a5e848577bb7dfbc421b1...518b1ab0986653c591f9a3c8bc40de65f9c18942). Both original reviewers reran the amended checks and accepted the hold. No substantive disagreement remains.

- **Opus** showed that the 8 ms delay was large relative to the profiled scalar events. One reduction ended before item entry and the other after it. Eleven earlier expert-routing reads also expose values per singleton under the pinned path. A delayed conversion misses those sites. The 0.8 ms example is conditional. Two profiled observations cannot bound ordinary readiness. The pinned configuration supplies the layer frequency. The reserved prompt bucket explains why the first marker can select page coordinate one. Opus withdrew the zero-coordinate concern.
- **Neon** showed that a 2 ms hypothetical carryover biases the randomized design by 0.125 of a dose. My first synthetic arrangement showed only 0.000691. The amendment tests both, separates endpoint and whole-delta clock errors and deducts aggregate nuisance error. The six-row median is 0.8604152 s, correcting the first review’s five-row illustration. A defensible error bound for the live comparison remains unavailable.
- **Disposition** Withdraw the crossover. A smaller dose still lacks interference bounds and a zero result can occur when the read triggers submission. Reopen only if evidence ties earlier issue to earlier page completion under an unchanged native contract and prices overlap, setup, coverage and failures. This is an evidentiary condition with no release.

## Fable pilot

**Retain on demand with a narrower question about transfer.** The first completed memo changed the design by identifying a one-sided bound and motivating a matched diagnostic. The review prevented that diagnostic from becoming a live proposal. For fixed paths the positive-delay slope can upper-bound savings. A high slope cannot generally exclude waiting. The isolated loop’s queueing, the page mean and the distinct timer brackets do not justify a hard cutoff. Keep the original argument and counterexamples together. A later assignment would need a decision-relevant question that warrants the usage. No follow-up here. Earlier pilot records remain intact.

Claude Code 2.1.351 reported Anthropic `claude-fable-5-2`, session `ec62b3c0-470f-4e30-a5c7-750fa5790b25`, high requested, effort unmetered. The memo used 65,308 reported output tokens and USD 5.588238 list value. The same session’s administrative receipt added 1,263 output tokens and USD 0.2077818. The final session list total was USD 5.7960198. Billing was unobserved. No account settings changed.

## Verification and review map

[Source](https://github.com/jackgumpe/eledgercare/blob/518b1ab0986653c591f9a3c8bc40de65f9c18942/docs/research/WP-0063/host.typ) pages 1–4 address clocks, populations and overlap, pages 5–8 the rotary boundary, native decisions, paired screen and Fable, and pages 9–12 the withdrawal and evidence. [Replay](https://github.com/jackgumpe/eledgercare/blob/518b1ab0986653c591f9a3c8bc40de65f9c18942/docs/research/WP-0063/replay.py) functions `ordinary`, `bounds`, `profiled`, `clock_models`, `tails`, `page_examples`, `carryover` and `withdrawn` expose the checks. [Parsed results](https://github.com/jackgumpe/eledgercare/blob/eba2afd868f540901223d8fe970b0490bfc14bc6/docs/coordination/WP-0063/replay.json) preserve the amended JSON values. Raw stdout hashes are recorded separately.

The ordinary source and timing archive is `287db652faf967524798ed21b44e5fc6cc62688f`. Commands below ran from a repository root. Advisory denotes the preserved external predecessor. R-root denotes the clean scratch checkout of the reservation on the original Neon branch. Output files are in owned scratch.

| Check | Result |
| --- | --- |
| `python -I -B advisory/replay/verify.py --git .` and `python -I -B advisory/replay/screen.py` | 14 advisory file digests verified. Matched 49 Git blobs, 42 packet digests, six rows, 2,970 placements, four invalid cases and 13 screens. Both text outputs matched the supplied records by line. |
| `python -I -B docs/research/WP-0063/replay.py` on both frozen designs | Original 3,692 interval cases. Amendment 4,472 including negative noisy observations, 2,046 small schedules, 15 paired cases and ten withdrawal cases. The prior six-row results matched. The amendment checks WP-0015 directly and excludes warm-up. |
| `python -I -B docs/research/WP-0063/claude/record_checks.py` | Original Windows stdout reproduced byte for byte. |
| `python -I -B docs/research/WP-0063/gemini/bounds_check.py --root R-root --out-json V-R.json --out-txt V-R.txt` | Both outputs matched byte for byte, including reservation identity. Neon additionally checks warm-up. |
| `typst.compile_with_warnings` using 0.14.9 with system fonts ignored, PyMuPDF 1.26.7 | Rebuilt identical 12-page PDF, zero warnings. Inspected renderings and checked 21 internal source links against local archived files. PDF verification is the chair’s. |
| `git ls-remote --heads origin`, isolated remote clone with `--reference` and `--dissociate`, `git fetch --no-tags`, `git merge-base --is-ancestor`, `git cat-file`, `git diff --check`, `git fsck --connectivity-only --no-dangling` | All four heads and integrated ancestry verified. Review files match their original commits. Clean clone at reviewed revision stayed clean. Normal pushes only. |

**Failures and remedies.** The first joint-bound assertion used a displayed decimal and missed by 20 ns. Recomputing from integer endpoints gave 5,624,599,380 ns before the amendment freeze. Running Neon’s checker from the chair branch changed identity metadata. Reproduction from its own reservation resolved this. A Windows checkout expanded the Neon text file to CRLF. Packet-local attributes now preserve that LF file and Opus’s original CRLF stdout. A console encoding failure and a Windows command-length limit were handled with UTF-8 and smaller writes. The Opus CLI reported eight denied tool requests during inspection and four during first review. Available narrower checks completed. Both reviewers returned successful final runs. No permission policy changed.

## Change inventory and external effects

These are the exact [base-to-evidence changes](https://github.com/jackgumpe/eledgercare/compare/a39826e72742d868ee714d13c164b39bc6ba42a9...eba2afd868f540901223d8fe970b0490bfc14bc6). The two shared records reserve scope and routing. Research directories retain author returns, checks and paper. Coordination records retain inputs and verification. The only later metadata planned is this report and its closure in INDEX.md and CURRENT.md.

- Modified `CURRENT.md`
- Modified `INDEX.md`
- Added `docs/agent-reports/eld-fixture-fable/WP-0063/003_2026-12-17_research_eld-fixture-fable.md`
- Added `docs/agent-reports/eld-math-reviewer/WP-0063/002_2026-12-17_review_eld-math-reviewer.md`
- Added `docs/agent-reports/eld-math-reviewer/WP-0063/006_2026-12-17_review_eld-math-reviewer.md`
- Added `docs/agent-reports/eld-owner-probe/WP-0063/001_2026-12-17_review_eld-owner-probe.md`
- Added `docs/agent-reports/eld-owner-probe/WP-0063/005_2026-12-17_review_eld-owner-probe.md`
- Added `docs/coordination/WP-0063/assignment.md`
- Added `docs/coordination/WP-0063/inputs.json`
- Added `docs/coordination/WP-0063/replay.json`
- Added `docs/coordination/WP-0063/verification.json`
- Added `docs/research/WP-0063/.gitattributes`
- Added `docs/research/WP-0063/README.md`
- Added `docs/research/WP-0063/claude/record_checks.out.txt`
- Added `docs/research/WP-0063/claude/record_checks.py`
- Added `docs/research/WP-0063/claude/source.md`
- Added `docs/research/WP-0063/fable/memo.md`
- Added `docs/research/WP-0063/gemini/bounds.md`
- Added `docs/research/WP-0063/gemini/bounds_check.py`
- Added `docs/research/WP-0063/gemini/bounds_output.json`
- Added `docs/research/WP-0063/gemini/bounds_output.txt`
- Added `docs/research/WP-0063/host.pdf`
- Added `docs/research/WP-0063/host.typ`
- Added `docs/research/WP-0063/replay.py`

The earlier three-file custody acceptance was verified as a direct child of the designated handoff before reservation. The primary checkout advanced by fast-forward. Its pre-existing web edit and stash were preserved. One detached acceptance checkout, three role worktrees, isolated verification clones and local scratch under eLedgerCare-Speed/WP-0063 remain for audit. Provider logs stay private. The supplied predecessor and rotation materials remain external. No production code, new OCR, clocks, profiling, device work, graph capture, training, deployment or successor assignment was undertaken.

## Handoff

The deliverable, review and evidence revisions above are published. The next ledger entry records this report’s separate publication after verification. Jack receives the reviewed hold. No agent remains assigned to further execution.
