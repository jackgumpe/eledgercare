# WP-0136 /004 · Six-step clock and synaptic reversals

- Research report `docs/agent-reports/eld-rd-carbon/WP-0136/004_2026-12-31_research_eld-rd-carbon.md` under the [reservation](https://github.com/jackgumpe/eledgercare/blob/844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8/INDEX.md#wp-0136--liquid-paper-and-source-audit) and [assignment](../../../coordination/WP-0136/assignment.md).
- Author eld-rd-carbon, native OpenAI Codex on Ubuntu, session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`. Requested gpt-6.3-astra max. GPT-6 family exposed, precise serving variant and effective effort unexposed.
- UTC 2026-12-31T06:51:05Z. Repository jackgumpe/eledgercare, branch `research/wp-0136-dynamics`, worktree `/home/eledgercare/dev/eledgercare-worktrees/w136-dynamics`.
- Base `844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8`. Deliverable `aae81c7380ca6309e2e9f56afca45d7db6613ae6`.
- First report by this author in the packet. Previous [WP-0135 /004](https://github.com/jackgumpe/eledgercare/blob/6049aacce03da341cf9fabdf2b72a42583c632b5/docs/agent-reports/eld-rd-carbon/WP-0135/004_2026-12-31_research_eld-rd-carbon.md). Related [chair disposition /003](https://github.com/jackgumpe/eledgercare/blob/6049aacce03da341cf9fabdf2b72a42583c632b5/docs/agent-reports/eld-coordinator/WP-0135/003_2026-12-31_design_eld-coordinator.md).
- Ready-for-review. Next owner and intended publisher eld-coordinator. Local only, remote confirmation pending.

## Summary and objective

Author verification of a signed response to the chair following an independent opening. Reconstruct equations 1–3 and Algorithm 1, compare the authors' TensorFlow source, identify the clock ambiguity, answer both peers and delimit OCR transfer. I authored the earlier dynamics proposal.

## Change inventory and review map

The [diff](https://github.com/jackgumpe/eledgercare/compare/844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8...aae81c7380ca6309e2e9f56afca45d7db6613ae6) adds only [docs/research/WP-0136/dynamics.md](https://github.com/jackgumpe/eledgercare/blob/aae81c7380ca6309e2e9f56afca45d7db6613ae6/docs/research/WP-0136/dynamics.md). This report follows separately. Inspect the centered reversal condition, the three endpoints, conditional branch durations and refinement factor.

## Decisions and rationale

The source chains states. The fused recurrence uses ratios to `cm_t`. A fixed sixth can be absorbed into that parameter within range, leaving the physical clock unresolved. Unequal strip widths require additional handling. The single target reduction requires a constant weighted reversal average when preserving summed rate and leak. As /006 observed, a safe fixed-parameter hull includes learned endpoints. It can be loose. As /005 observed, historical runs remain unidentified.

## Verification

| Check | Result |
| --- | --- |
| `printenv CODEX_THREAD_ID`, `git status --short --branch`, `git remote get-url origin`, `git rev-parse HEAD`, `pwd` | Matched session, clean dispatch, repository and branch. |
| `sha256sum` on supplied files below. Read with `nl -ba`, `sed`, `head`, `tail` and `rg` | Inspected the chair's private reference copies, paper text including S1, S2 and S5, solver and constraint paths, README and prior guide. Sources were inert. |
| `git show --format=fuller HEAD`, `wc -w docs/research/WP-0136/dynamics.md` at deliverable | Checked the final text including the qualified hull statement and hand derivations. 1,007 words by whitespace. |
| `git diff --name-status 844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8 HEAD` and same comparison with `--check` at deliverable | Only the memo added. Whitespace check passed. |

SHA-256 under `/home/eledgercare/eLedgerCare-Speed/WP-0136/sources` from the supplied [v4 paper](https://arxiv.org/pdf/2006.04439v4) and [official source pin](https://github.com/raminmh/liquid_time_constant_networks/tree/4a8a4fa22a91c4067b6944a264819ff30a4aae9d). Repo identity uses the chair's custody record. No separate retrieval.

| File | Digest |
| --- | --- |
| LTCv4.pdf | `45b809e2aadb535ef8f96e277023f06f6028fc471956e8da00d77bc6b0b62b00` |
| LTCv4.txt | `1d3fc145aaf964a5098db724a9c86ec12379baaa3f3a675aa787df04d42ffe41` |
| experiments_with_ltcs/ltc_model.py | `fe4dba03f4938aa6be42944ca3001d8411dc5ed0e509946598ded7f4035b7ab7` |
| experiments_with_ltcs/smnist.py | `c2ae6efe2efdf5fe3bc4801f7a84ad3264d3c97b084977d7bd11ea74201b3271` |
| README.md | `bab115b8bddc2189b821720c9d3f93665d879ec41d6318ca96ca70757a8e1bcf` |

## Risks and handoff

Historical units require an author record tying parameter values to intended capacitance and period. No software execution of the reviewed source, experiments, training, hardware checks, new acquisition, external write or push. Chair to publish unchanged and obtain /001 and /002 review of the integrated audit. Prior OCR plans remain provisional.
