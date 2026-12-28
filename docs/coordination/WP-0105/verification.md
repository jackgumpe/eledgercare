# What did the GPU scheduling test establish?

**Accept the gather design as an exact isolated scheduling result on the tested Linux inputs. Reject the grid for numerical use.** The CPU still submits work and checks validity. The two shadow arms never participated in generation, and there is no evidence of whole-window speedup. The [full study](../../research/WP-0105/findings.md) gives the denominators and null results. The [design](plan.md) and [ledger](../../../INDEX.md#wp-0105--gpu-scheduling-capability-test) separate the hypothesis from the release.

## Revisions

| Step | Exact commit | Scope |
| --- | --- | --- |
| Parent | `c6d8ef247b412d50704d35e0c134404a88adccd1` | Reviewed WP-0104 design comparison |
| Reservation | `6f88915c7f76997014fe562efaa991ce95303530` | Six assignments, one GPU question |
| Chair implementation | `9242a5363a796d18b08c85042e5c3c57858a367e` | Control windows, supervision and trial design |
| Tagged control | `46f19b0c96f68782a81adf27c3398d80c65ed3fe` | Separate exact marker arena |
| Gather | `5a75f686266f9af72d49221892c97c3aae9d7496` | Device-indexed matrices, width-one reference and tests |
| Grid | `e9acb0e17fc594c70431a7eb26fd310b0556b083` | Triton projections, offline compilation and CPU interpreter |
| Fixtures | `25127214076152d74bc26d5875c44aa56e8adf6b` | Overlap, invalid IDs, reorder and stale data checks |
| Integrated candidate | `c9e0a9f56840d1c48da2a7089395061e192d796b` | Frozen source and protocol accepted by /004 |
| Source acceptance | `134c7c0c7ad5e31328ee5257fe1bc8ac05689f76` | CPU transcript, digests and review receipt |
| Live release | `674b8f1f1b587fd39f4e78b793106db29f665cd3` | One series with eight slots |
| Evidence | `c767bfe10bd7079b31201b02243064927adbf488` | Original records and two offline readers |
| Reviewed study | `1967171486f4d82b7c8c3296b6cd5dcee1114a7c` | Results, clocks and recommendations examined by /005 |
| Printable supplement | `96e6f19d12fcce427dfaf2180799cc2ee5af6450` | Two-page brief and rebuild source |
| Verification controls | `6d7963b025a94286d0c4b260ba312ce40a46a44c` | Negative tests on in-memory copies |
| Results acceptance | `58ffb1922b060d2c48bbf54c2e3e3a8e92c80973` | /005 receipt and negative transcript |

## Authors and independent dispositions

[/001 eld-rd-carbon](../../agent-reports/eld-rd-carbon/WP-0105/001_2026-12-28_implementation_eld-rd-carbon.md) · [/002 eld-decoder-systems](../../agent-reports/eld-decoder-systems/WP-0105/002_2026-12-28_implementation_eld-decoder-systems.md) · [/003 eld-decoder-discovery](../../agent-reports/eld-decoder-discovery/WP-0105/003_2026-12-28_research_eld-decoder-discovery.md) · [/004 eld-owner-probe](../../agent-reports/eld-owner-probe/WP-0105/004_2026-12-28_review_eld-owner-probe.md) · [/005 eld-math-reviewer](../../agent-reports/eld-math-reviewer/WP-0105/005_2026-12-28_review_eld-math-reviewer.md)

The three authors resumed the existing, disjoint native sessions in the [assignment](assignment.md). The stable carbon role belongs to the OpenAI seat. Cross-model effort labels are requested settings unless exposed by the provider. The chair integrated unchanged publications on their own branches. Reviewers authored none of the evaluated implementations. The private CLI returns are byte-identical to the published reports.

- [Source receipt](source-review.json). Claude Code 2.1.358 returned metered claude-opus-5-6 with xhigh requested. The explicit invocation session and provider session field agree. A path noted by the reviewer contained a different identifier of unknown significance. /004 accepted a single bounded run. We applied the review condition to withhold conclusions on failed paired counts. Those counts matched every eligible control. A successful service exit on its own would have been insufficient.
- [Outcome receipt](math-review.json). Antigravity CLI 1.6.4 on the requested gemini-4-neon-xhigh route, xhigh requested. The author reported Gemini Neon. The returned usage did not independently name the metered backend or applied effort. /005 accepted the reconstruction, including both the negative grid result and the narrower timing claim. The reviewer independently checked raw blocks and the single-row counterexample. The marker test does not validate every coordinate address under general inputs. The standard native endpoint check and the separate per-slot intermediate reference have different scopes.
- The numerical result supersedes the initial preference to do fixed feed-forward work first. The order now worth testing is serial gather at one routed layer, then a new comparison against that stronger serial baseline if it survives. Reconsider the independent fixed-network proposal if the gain disappears. No follow-up execution is authorized by this disposition.

## Execution and return

At the exact reviewed candidate the [offline transcript](cpu.txt) and [source hashes](cpu.sha256) cover six fixture tests, five gather tests, three grid tests, integrated marker and bit-flip tests, and the earlier window reconstruction. The initial interpreter test in /002 required an import-mode correction. It was fixed and rerun before source review. At admission the package inventory, checkpoint, notices, model preflight and synthetic inputs matched the previous pins. There was no compute client. One admitted device had 15,025 MiB available. The volume had 11,234,635,776 bytes available.

[Release operations](release.json) record literal Bash bindings, CPU checks, before and after material verification, sole user-service launch, PID observation and return checks. These are historical commands tied to a spent release. Never replay them as a new lease. The worker and supervisor were observed under one invocation. The output and [termination](../../research/WP-0105/evidence/terminal.json) were complete. The exact submitted service was inactive, the observed processes had retired, no compute job remained and the file lock was reacquired and returned. All package, model, raster and code checks still matched. [Return receipt](../../research/WP-0105/evidence/return.json).

The peak Torch reservation in this run was 8,274 MiB. Peak sampled device memory attributed to the worker was 8,022 MiB. These use different accounting and sampling intervals. The prior WP-0103 suite reached 9,154 MiB. The 2 MiB hypothetical headroom in the study uses the smaller 7,666 MiB reservation of this run's dense predictive capture alone. It is not an admission estimate. Do not presume eleven packed banks would fit.

## Offline reproduction

Run from the project root with Python 3.12. None of these reader checks accesses the GPU. The saved tensor digests support offline consistency checks. The live tensor comparisons would need a fresh controlled run to reproduce from scratch.

```sh
python3 -I -B docs/research/WP-0105/fixtures_test.py
python3 -I -B docs/research/WP-0105/check.py
python3 -I -B docs/research/WP-0105/recount.py | diff - docs/coordination/WP-0105/summary.json
python3 -I -B docs/research/WP-0105/crosscheck.py | diff - docs/coordination/WP-0105/crosscheck.txt
python3 -I -B docs/coordination/WP-0105/negative.py | diff - docs/coordination/WP-0105/negative.txt
sha256sum --check --quiet docs/coordination/WP-0105/cpu.sha256
sha256sum --check --quiet docs/coordination/WP-0105/SHA256SUMS
```

The [additional challenges](negative.py) rejected ten in-memory mutations, including a false grid admission, missing return, incorrect control, damaged route and unbalanced timing records. These are chair checks added after the study freeze. The independent review covers the study revision. The printable supplement was built twice with the existing Typst environment and compared by hash, rendered for page inspection and checked for readable text and links. The [two pages](../../research/WP-0105/brief.pdf) were copied unchanged to `/home/eledgercare/Downloads/eLedgerCare-WP-0105-GPU-Scheduling.pdf`.

All working directories and private files are within the owned locations in the assignment. The review worktrees were created sparse and narrowed to the current packet after verifying their clean, published and merged tips. No original report, prior code, model, package, persistent service, production integration, provider setting or unrelated project was changed.
