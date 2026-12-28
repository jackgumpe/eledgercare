# Reproducing the Triton design comparison

The [decision record](decision.md) separates findings from future tests. The [interactive tree](../../research/WP-0106/map.html) and [brief](../../research/WP-0106/brief.pdf) summarize the [full study](../../research/WP-0106/README.md). Save the HTML and open it locally in a browser. It runs on its own. External reading links point at the reviewed revision.

## Frozen inputs and publication

The native Linux coordinator worked on `coordination/bootstrap` in `jackgumpe/eledgercare`. The [assignment](assignment.md) binds the authors, worktrees, resources and responsibilities. The prior [GPU trial](../../research/WP-0105/findings.md), its [protocol](../WP-0105/plan.md) and saved synthetic records are unchanged from parent `42fab53b5948114a5dab4c5e1129ee532471e655`. The reader checks SHA-256 for trials 2, 5, 6 and 7 and both route files. No OCR, accelerator access, weight download, installation, shared workspace change or new inference is part of this packet.

| Contribution | Deliverable or inspected base | Report publication |
| --- | --- | --- |
| /001 [transport](../../research/WP-0106/transport.md) | `cc93a7d7266c45f6e532b4cc51aac9ac1ff7c104` | `88a4d39d6203f39dd2b3d92e2e133f608f1e5f11` |
| /002 [reduction](../../research/WP-0106/reduction.md) | `6907b7d4935e9dc43bf5a5470bd83a5099e7e5be` | `53cef1958457b0822a9a5aeeef9f31f63c5b0ed0` |
| /003 [isolation](../../research/WP-0106/isolation.md) | `0ddc3fe2add089ac628fbdb3eb981c75df6c5d3c` | `2dba986445b31b79618a423e17a1ca89d07286e0` |
| /004 accuracy question | `413f736c267f4614aaf9597f29f3bf8cd7c94e74` | `a41e5aedd15f42aea1774342ca6e5313bb3e2a0f` |
| /008 conditional correction | `99db69a58b7626288e50f135f7e1c882d56327ff` | `d755c3bfabfc8b3431baeb3a4fe6bae9993ba26e` |
| /005 runtime | `f921551d5ee5f71c00b9856482312e300f4aa25a` | `f47e494d9b2be9159920e8bc6e577106e66718c8` |
| /006 mathematics | `f921551d5ee5f71c00b9856482312e300f4aa25a` | `79396a24efd7c2fc32d8a848048dd4403c0de66e` |

The original assignment and native desks started from `413f736c267f4614aaf9597f29f3bf8cd7c94e74`. The chair froze the integrated study and CPU reader at `174c041b09ff1dc4e815cb6b9f1710c12ef8c23b`, then added [their results](checks.txt) for independent review at `f921551d5ee5f71c00b9856482312e300f4aa25a`. Both reviewers accepted that offline comparison. Their reservations exclude execution. The additional controls and visuals were frozen separately at `1ddaff19d41c2673ffe84bda76e92b4a8273c8c2` and checked by the chair after review.

### Attribution and external effects

- Three continuing native OpenAI Codex authors worked independently. /001 requested gpt-6.3-astra max. /002 and /003 requested gpt-6.3-astra xhigh. Sessions are recorded in the assignment and reports. There was no separate model or effort attestation for those turns. The coordinator published the native commits unchanged.
- Claude Code 2.1.358 reported claude-fable-5-2 for the [research question](architect.json) and [one follow-up](correction.json), both requested at high. The first local launch guard detected a branch mismatch before provider invocation. The corrected route used the bound checkout. The accurate-sum witness changed the decision by ruling out unconditional replacement on a plausible FP32 tree. The correction withdrew the claimed fallback ranking. Keep the architect for bounded counterexamples. Capture actual joint failures before ranking a fallback. Metered list figures were USD 1.369837 and 1.3296762.
- Claude Code reported claude-opus-5-6 for [source review](source-review.json), xhigh requested, USD 1.121238 at list rates. Neither Claude route reported effective effort. Antigravity CLI 1.6.4 received a [mathematical review](math-review.json) under the gemini-4-neon-xhigh request. The return identified Gemini Neon. The CLI supplied usage without an independent model or effort field or cost. List figures are provider metadata and do not establish billed charges.
- Each CLI return was published verbatim by the chair in the author's own reservation. A byte comparison against the four private returns, Git objects and receipt hashes passed. All six research and review branches were published, checked against origin and integrated without changing the reports. Their owned worktrees remain sparse. Scratch under `~/eLedgerCare-Speed/WP-0106/` holds dispatch records, local browser profiles and page images. No transcript is needed to reproduce the CPU claims.
- The study links the consulted Triton language references for [sum](https://triton-lang.org/main/python-api/generated/triton.language.sum.html), [reduce](https://triton-lang.org/main/python-api/generated/triton.language.reduce.html), [dot](https://triton-lang.org/main/python-api/generated/triton.language.dot.html) and [load](https://triton-lang.org/main/python-api/generated/triton.language.load.html). The deployed compiler's emitted instruction order remains unobserved.

## Offline reproduction

From the repository root in a full checkout, use Bash with pipe failure propagation and CPython 3.12.3. The following comparisons passed on the frozen presentation revision.

```sh
set -euo pipefail
export CUDA_VISIBLE_DEVICES=""
python3 -I -B docs/research/WP-0105/crosscheck.py | diff - docs/coordination/WP-0105/crosscheck.txt
python3 -I -B docs/research/WP-0105/recount.py | diff - docs/coordination/WP-0105/summary.json
python3 -I -B docs/research/WP-0106/check.py | diff - docs/coordination/WP-0106/checks.txt
python3 -I -B docs/coordination/WP-0106/controls.py | diff - docs/coordination/WP-0106/controls.txt
```

The [main reader](../../research/WP-0106/check.py) verifies the seven-stage counts, candidate orders, alignment of the signatures across shapes, minimum separating subsets, cost limits and ownership checks. [Additional controls](controls.py) reproduce the reviewers’ challenges. [Results](controls.txt) include the failure to distinguish two conversions, a hidden tile-order change and the shifted probes. A passing CPU simulation establishes a counterexample or a predicted word under stated assumptions. It does not observe a GPU implementation.

### Presentation and delivery

The [browser check](browser.mjs) ran under Node 24.18.0 and local Chrome 159.0.8154.112, with the GPU disabled, an isolated profile and a local file. It needs a writable scratch directory as its sole argument. [Recorded results](browser.txt) cover all 13 choices at 320, 390, 780 and 1,220 pixels, both independent shape states, all listed signatures, single-digit changes, unexpected words and the five-probe subset. The PDF uses the [Typst source](../../research/WP-0106/brief.typ) and the existing typst 0.14.9 Python binding with engine 0.14.2 in the local WP-0099 tool directory. It is already rendered for readers without that environment.

```sh
node docs/coordination/WP-0106/browser.mjs "$HOME/eLedgerCare-Speed/WP-0106/chair"
python3 -I -B docs/coordination/WP-0106/brief.py
pdfinfo docs/research/WP-0106/brief.pdf
pdfinfo -url docs/research/WP-0106/brief.pdf
```

Rebuilding produced identical PDF bytes. Text extraction, two-page count, four pinned references and visual checks of both pages and the phone and desktop layouts passed. Both Downloads files compared byte-for-byte to their repository sources.

| Local copy in ~/Downloads | SHA-256 |
| --- | --- |
| eLedgerCare-WP-0106-Triton-Kernel-Tree.pdf | `39fa3fd0ba484b997edf106909a5c5ea15555e36deb64f28cd456024a1514d43` |
| eLedgerCare-WP-0106-Triton-Kernel-Tree.html | `9f5c1936e9148d812cc37d1334ed06af21ceade57c791db7209a94467da636b7` |

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0106/001_2026-12-28_research_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0106/002_2026-12-28_research_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0106/003_2026-12-28_research_eld-decoder-discovery.md) · [/004 eld-fixture-fable](../../agent-reports/eld-fixture-fable/WP-0106/004_2026-12-28_research_eld-fixture-fable.md) · [/005 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0106/005_2026-12-28_review_eld-owner-probe.md) · [/006 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0106/006_2026-12-28_review_eld-math-reviewer.md) · [/008 eld-fixture-fable](../../agent-reports/eld-fixture-fable/WP-0106/008_2026-12-28_research_eld-fixture-fable.md)
