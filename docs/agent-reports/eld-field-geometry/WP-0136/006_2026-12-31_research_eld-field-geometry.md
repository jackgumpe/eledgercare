# WP-0136 / 006 · State bounds and the trajectory argument

- Report path `docs/agent-reports/eld-field-geometry/WP-0136/006_2026-12-31_research_eld-field-geometry.md`
- [INDEX reservation /006](https://github.com/jackgumpe/eledgercare/blob/844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8/INDEX.md#wp-0136--liquid-paper-and-source-audit) · [Assignment](../../../coordination/WP-0136/assignment.md)
- Research by eld-field-geometry, continuing native OpenAI Codex GPT-6 family session `01a2ca4c-8deb-7be0-b3f9-d0ce7c0f65e2`. Requested gpt-6.3-astra xhigh. Exact serving variant and effort unexposed.
- Ubuntu CLI, read-only source inspection and hand derivations. 2026-12-31T06:51:01Z. Ready-for-review, author verification.
- jackgumpe/eledgercare · `research/wp-0136-geometry` · `/home/eledgercare/dev/eledgercare-worktrees/w136-geometry`
- Base `844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8`
- Deliverable `e2df66a159ce4fb2c1effdbe11338d7a11a1641b`
- Previous [WP-0135 /006](https://github.com/jackgumpe/eledgercare/blob/3421a1564c925db149a4b4639eb38c04aa1f8ef6/docs/agent-reports/eld-field-geometry/WP-0135/006_2026-12-31_research_eld-field-geometry.md) · related WP-0136 /004 and /005 opening objections relayed by the chair
- Next owner and designated publisher eld-coordinator /003. Remote receipt pending.

## Summary and objective

Reconstruct the valid bounds in §§4–5 of the original LTC paper, test the direction of a proposed lower bound, and delimit what a latent path says about static-line reading. The memo gives conditional state guarantees, a proof gap and a worked example in which doubling projected arc length changes no linear score. No historical replication or independent approval.

## Inventory and review map

The [base-to-deliverable diff](https://github.com/jackgumpe/eledgercare/compare/844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8...e2df66a159ce4fb2c1effdbe11338d7a11a1641b) adds only [docs/research/WP-0136/geometry.md](https://github.com/jackgumpe/eledgercare/blob/e2df66a159ce4fb2c1effdbe11338d7a11a1641b/docs/research/WP-0136/geometry.md). Inspect the initial interval, source convex combination, S23, hidden width factor, S104–S118 and pooled principal components. Only this report is added in the separate metadata commit. No external changes.

## Decisions and disagreement

The chair correctly challenged the scope of a single equilibrium. The revised argument identifies why lower bounds on both a drive and the term being subtracted cannot establish the claimed sum. The equilibrium illustrates cancellation. It does not disprove the theorem under its stated distribution. I incorporated /004's multiple reversal levels and six substeps and /005's historical attribution caveat. Apparent sign or coefficient transcription issues are distinguished from missing proof obligations. The proposed spatial counterexample uses an input-dependent target, so its conclusion concerns the metric's transfer.

## Verification

Read the [earlier guide](../../../research/WP-0135/evidence.md) and inspected the chair's inert text of [LTC v4](https://arxiv.org/pdf/2006.04439v4) including §§4–5, S1–S3 and the trajectory argument around S98–S120. Inspected the repository README and [ltc_model.py](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py) in the supplied source set at `4a8a4fa22a91c4067b6944a264819ff30a4aae9d`, especially lines 25–45, 111–169 and 230–243. The chair supplied the pin association. I checked local file identities.

```sh
d=/home/eledgercare/eLedgerCare-Speed/WP-0136/sources
sha256sum "$d"/LTCv4.pdf
git hash-object --no-filters "$d"/experiments_with_ltcs/ltc_model.py
git rev-parse HEAD
git diff --check 844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8 HEAD
git diff --name-status 844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8 HEAD
git show HEAD:docs/research/WP-0136/geometry.md
wc -w docs/research/WP-0136/geometry.md
git status --short --branch
```

PDF SHA-256 `45b809e2aadb535ef8f96e277023f06f6028fc471956e8da00d77bc6b0b62b00`. TensorFlow Git blob `1647306b738a85895811fc7661de8666d5a71577`. Source identity checks preceded authorship. At the deliverable pin the whitespace check was clean. The sole addition was the 1,180-word memo, inspected in full. Worktree clean. No third-party execution, numerical experiments, training, GPU activity or prototype.

## Limitations and handoff

The random-ensemble length result remains unverified here. A justified projection and cancellation argument would change that assessment. Direct OCR benefit still requires measured unequal ink-bearing supports and paired field evidence. The chair owns synthesis and publication. Route the integrated pin to /001 and /002 for independent review. No execution is released.
