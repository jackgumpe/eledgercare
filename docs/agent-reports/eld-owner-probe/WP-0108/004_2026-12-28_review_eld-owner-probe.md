# WP-0108 / 004 · Source and runtime review of the native-order gate

- Report path `docs/agent-reports/eld-owner-probe/WP-0108/004_2026-12-28_review_eld-owner-probe.md`
- Reservation INDEX.md WP-0108 row 004
- Category review · Author `eld-owner-probe`
- Route Claude Code CLI, requested `claude-opus-5-6` at `xhigh`. The session reports `claude-opus-5-6`. Applied effort is not exposed.
- Session `5f98ee96-eecc-4328-81d1-4922c8fb7262` · 2026-12-28T16:25:44Z
- `jackgumpe/eledgercare` · `review/wp-0108-runtime` · worktree `w108-claude`
- Inspected base `6123c2f05256d2c3843350cd1a54f34e77b2772e`
- Reviewed reports WP-0108 / 001, 002, 003
- Publisher `eld-coordinator`, receipt pending
- Status **accepted** · Next owner `eld-coordinator`

## Disposition

I accept this revision for one supervised, isolated series. I found no release blocker and require no source change. I authored none of the reviewed code. Native equality and speed remain unmeasured.

## Checks performed

| Operation | Result |
| --- | --- |
| `git status`, `git rev-parse HEAD` | Clean at the assigned base before and after |
| `python3 -I -B docs/research/WP-0108/precheck108.py` | Passed. 40 products, 44 additions, 4,096 fresh triples with 2,678 distinguishing the old order, 33,410 store launches |
| Direct reading | Both page scripts, `cpu.py`, `gate108_test.py`, `experiment107.py`, `challenge105.py`, `resident.py`, both older protocols |
| Match-only searches of `compiled.json` | Address arithmetic, shuffles, conversion and store. The one-line file was not opened. |

The dispatch supplied the kernel, probes, stores, experiment, protocol and plan.

## Findings

**Arithmetic.** The PTX clamps the signed 64-bit ID before narrowing. Its row quotient is correct for all twelve slots. Shuffle distances descend from 16 to 1, and lane zero alone stores one nearest-even BF16 word. The trace checker follows registers, so matching instruction counts alone cannot pass.

**Diagnostics.** Probe decoding matches the tile shifts and reversed second row. Agreement between two wrong arms still fails. Store arenas keep 16-byte alignment, and poison values cannot equal valid results. Guard damage stops the worker after its record is saved.

**Replacement and lifetime.** Only the gate changes. Up, SiLU, product and down keep the packed path and stage order. Each graph retains its inputs and gate output. Banks outlive their graphs, and replay uses the capture stream. Original IDs are checked before results are accepted.

**Comparison.** Any failed arm or diagnostic withholds all timing. Twelve blocks balance every position, and each timed output is checked outside the clock.

**Runtime.** The comparable WP-0107 series took about 503 seconds from first slot to terminal record. Its longest slot took 142 seconds. The limits here are 420 seconds per slot and 3,600 overall.

## Optional limitations

1. `emitted` launches both widths before inspecting the live PTX. The source clamp and offline trace bound this risk.
2. The audit does not assert that all 139 witnesses were attached. Reviewer /005 should count them.
3. Native drift or timed divergence aborts before that slot's partial record is published. Only a short reason survives.
4. Allocation tests reset the peak counter, so later `peak` fields omit earlier use. The 12 GiB allocator cap still applies.
5. A failed diagnostic takes the gate's first-fault entry. Per-case stage counts remain.

## Not run

I did not run the author unit tests, `cpu.py` or offline compilation, which were outside my authorized commands. I therefore did not regenerate `compiled.json` from source. No command was denied. I used no GPU, model, network or installation and made no edits.

## Handoff

Before release, the chair should complete the planned CPU and offline compiler reruns on this exact revision and confirm that the normalized PTX matches `compiled.json`. Any source change needs a new review. This acceptance covers one series and no generation, decoder or production use.