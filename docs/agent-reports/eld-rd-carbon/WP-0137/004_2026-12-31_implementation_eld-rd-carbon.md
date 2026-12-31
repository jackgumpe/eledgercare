# WP-0137 /004 · Independent Decimal comparator

- Implementation report `docs/agent-reports/eld-rd-carbon/WP-0137/004_2026-12-31_implementation_eld-rd-carbon.md`, [reservation](https://github.com/jackgumpe/eledgercare/blob/dfd4803ccecbb2e1adaeca9ab6b8a4876e558812/INDEX.md#wp-0137--liquid-cpu-reference) and [assignment](../../../coordination/WP-0137/assignment.md).
- Author eld-rd-carbon, continuing native OpenAI Codex session `01a2c4fb-828a-7561-8a70-fc50c53c5c94`. Requested gpt-6.3-astra max. GPT-6 family exposed, serving variant and effective effort unexposed. Ubuntu, CPython 3.12.3 standard library. UTC 2026-12-31T13:31:01Z.
- Repository jackgumpe/eledgercare, branch `research/wp-0137-oracle`, worktree `/home/eledgercare/dev/eledgercare-worktrees/w137-oracle`.
- Base `dfd4803ccecbb2e1adaeca9ab6b8a4876e558812`. First source `23cd533e5b303d143598857fb740ccab3da87318`. Deliverable `5bc6de72019dc428c7964b998fc2a58e4f952b3f`.
- Previous [WP-0136 /004](https://github.com/jackgumpe/eledgercare/blob/efb73769d447cdaf3bc87c3f349876acf407703b/docs/agent-reports/eld-rd-carbon/WP-0136/004_2026-12-31_research_eld-rd-carbon.md). Related [WP-0136 /003](https://github.com/jackgumpe/eledgercare/blob/efb73769d447cdaf3bc87c3f349876acf407703b/docs/agent-reports/eld-coordinator/WP-0136/003_2026-12-31_design_eld-coordinator.md).
- Ready-for-review. Next owner and intended unchanged publisher eld-coordinator. Local commits only, remote checks pending.

## Outcome and criteria

The independent 96-digit implementation passed the fixed-parameter hand cases, input and shape checks and context isolation checks. A first-run assertion failed on staged rounding and was corrected before the final run. This is author verification. I authored the earlier dynamics memo and have neither inspected the chair's WP-0137 implementation nor compared against it.

## Change inventory and review map

The [complete source diff](https://github.com/jackgumpe/eledgercare/compare/dfd4803ccecbb2e1adaeca9ab6b8a4876e558812...5bc6de72019dc428c7964b998fc2a58e4f952b3f) adds only [docs/research/WP-0137/oracle137.py](https://github.com/jackgumpe/eledgercare/blob/5bc6de72019dc428c7964b998fc2a58e4f952b3f/docs/research/WP-0137/oracle137.py). This report alone follows. Review the local decimal context, input conversion, source columns in `_edges`, masses in `_incoming`, simultaneous updates in `trajectory` and direct trajectory checks in `_checks`.

## Derivation and decisions

I used the [pinned update](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L146-L169) as text and the [predecessor derivation](../../../research/WP-0136/dynamics.md). The result is a weighted mean. For one destination the vector of masses is (c, g, q₁, …), paired with the preceding state, leak level and respective reversals. Each q is the nonnegative edge weight times the logistic of slope times source minus threshold, with subtraction performed first. Positive c and g guarantee a positive denominator. Rates and c share conductance units. One step means one update at stored c. Changing step count alone changes the represented interval.

`trajectory(model, initial, samples, mode="refresh", steps=6)` returns lists indexed by observation, substep and destination. Input and state vectors have one or two entries. Floats enter via exact Decimal conversion. Holding a gate fixes its source at observation entry. The old state in the weighted mean still advances. Every destination reads the same preceding vector.

## Verification

I checked `printenv CODEX_THREAD_ID`, `git status --short --branch`, `pwd`, `git rev-parse HEAD` and `git remote get-url origin` against dispatch. `git hash-object /home/eledgercare/eLedgerCare-Speed/WP-0136/sources/experiments_with_ltcs/ltc_model.py` returned `1647306b738a85895811fc7661de8666d5a71577`, matching the [identity record](../../../research/WP-0136/source.md). I inspected that inert source with `nl -ba` and `sed`.

Both committed runs and a development check used the following shell environment and command.

```bash
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -t 30
python3 -I -B docs/research/WP-0137/oracle137.py
```

**First source, exit 1.** Exact equality against 7/36 failed in the held second step. I isolated the rounding difference with the following command under the same limits.

```bash
python3 -I -B -c 'from decimal import Decimal as D,localcontext
with localcontext(prec=96):
    target = D(7) / 36
    staged = ((D(1) / 6) / 2 + D("0.5")) / 3
    print(staged, target, staged - target)'
```

The staged value exceeded the once-rounded reference by 1E−96. I applied the existing 1E−85 absolute state tolerance to each held second coordinate and retained exact equality on entry. I also added an asymmetric two-input, two-destination check. Only tests changed. The development rerun passed.

**Deliverable, exit 0.** Actual stdout follows.

```json
{"affine": true, "derivatives_12dp": ["0.000244140625", "1.333251953125", "3.814697265625"], "isolated_context": true, "moving_both_orders": true, "opposing_six": "0.000064", "precision": 96, "rejected": 15, "rescaled_six": "0.046656", "signed_2000": true}
```

Opposing rates give (1/5)⁶ at c = 1/2 and (3/5)⁶ at c = 3. A centered perturbation of 1E−24 reproduced the [constant, held and refreshed derivatives](../../../research/WP-0136/README.md#3-the-gradient-is-a-separate-test-in-3) within 1E−42 absolute error. The two-unit test checked both coordinate orders, transposed edges, changed sampling boundaries and (7/36, 10/39) after two refreshes. Other checks exercised affine inputs, gate arguments ±2000, an outer context with every trap enabled and 15 rejected cases.

I inspected both exact source commits with `git show --format=fuller`. At the final source pin `git diff --name-status dfd4803ccecbb2e1adaeca9ab6b8a4876e558812 HEAD` listed only the oracle, `git diff --check dfd4803ccecbb2e1adaeca9ab6b8a4876e558812 HEAD` passed and the worktree was clean.

## Limits and handoff

Finite precision can still lose small differences under cancellation. These checks certify neither arbitrary error bounds nor historical benchmark parity. No upstream execution, OCR, training, hardware qualification, external effects or push. Chair to publish unchanged, run the frozen comparison and submit the combined evidence for independent /001 and /002 review.
