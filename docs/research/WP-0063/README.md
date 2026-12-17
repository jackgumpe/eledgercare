# How much page time can the CPU save?

[Read the research paper](host.pdf) · [Editable Typst source](host.typ) · [Input identities](../../coordination/WP-0063/inputs.json)

**Question.** Can a resident, ordinary-depth, batch-one Windows Baidu worker finish the same ledger page earlier? The measured difference between five stock reads and a sixth is 7.068 s. The first-to-last streamer span accounts for 7.063 s. Both groups used the same path. The archived clocks do not identify a positive recoverable saving.

**Design proposal.** Test whether progress already occurs while the host needs the next token. Move an equal delay across the existing integer read at matched positions. A response to that test could narrow the next decision. Triggering work at the conversion itself, carryover or unknown measurement error could leave it unresolved. Preserve the exact output veto. The last three pages give the design, falsifiers, assumptions and evidence limits. No experiment, implementation or hardware access is released here.

## Reproduce offline

From the repository root with Python 3.12 and Git, run

```text
python -I -B docs/research/WP-0063/replay.py
```

An existing local clone must contain `287db652faf967524798ed21b44e5fc6cc62688f`. The script reads archived objects only. It checks the manifest, previously recorded IDs and bytes, six nested clocks, timing bounds, the profiled timeline under each calibration, matched bracket sums and synthetic counterexamples. The output consists of JSON written to standard output. The timing cases are algebraic, with no actual sleeps or model calls. The small-grid verification checks 3,692 feasible and infeasible inputs. To typeset, compile `host.typ` with Typst 0.14.9 and its built-in fonts.

## Scope of comparison

The supplied Cloud Codex v0.1 is preserved externally. Its input, paper, code and output digests are recorded in the input register. This paper restates the necessary derivations. The chair's code uses the archived Git objects directly and does not depend on the external folder. Source inspection and arithmetic do not establish byte equivalence of a future replay, actual mask execution, readiness independent of request, or the speed of any other page.
