# Can six selected experts run sooner?

[Read the mathematical paper](moe.pdf) · [Editable Typst source](moe.typ) · [Inputs](../../coordination/WP-0064/inputs.json) · [Prior mathematical handoff](../WP-0063/host.pdf)

**Decision under study.** The host’s choice of weight addresses is replaceable in principle. Selection, rounding and the ordered return to the decoder remain binding. The paper compares native execution A, device selection alone B, host-routed grouping or concurrency C and a combined schedule D. It recommends keeping A and requires evidence of a supported interface before a one-site exactness test of the proposed grouped consumer. The deployed dependency lock supplies no verified binding. No measured gain, device qualification or permission to execute follows from the mathematical result.

## Offline reproduction

Run these commands from a local eLedgerCare clone containing `8af6d7eb753c9826024e785523071c142093790c`. Use Python 3.12 and Git. The checks read pinned records or operate entirely on synthetic values.

```text
python -I -B docs/research/WP-0064/records.py
python -I -B docs/research/WP-0064/schedules.py
python -I -B docs/research/WP-0063/replay.py
```

The first program prints the worker and model checks, the six scored readings, all 22 routing associations, and the fixed-issue calculation as JSON. Its host intervals are nested. Its two clock calibrations apply to a single trace. The second checks permutations, arithmetic, storage, timing recurrences, interaction, queueing, break-even and a balanced randomization example. See pages 15–17 and 21 for the review amendments. The third reconstructs the attached predecessor. The prior [paper and executable argument](https://github.com/jackgumpe/eledgercare/tree/518b1ab0986653c591f9a3c8bc40de65f9c18942/docs/research/WP-0063) are retained in full and unchanged. Page 19 maps their continuing use.

Optional comparison uses the preserved external Cloud Codex script `WP0063-routing-check.py`. Its SHA-256 is recorded in the inputs. With the script in a separate advisory directory, direct its `--git . --detail` JSON output into a scratch file, then pass the file to `records.py --compare`. Use UTF-8 or Windows UTF-16 JSON. The two local programs require no external file. The chair inspected the advisory before designing the record check. The independent source and math authors worked without it until their submissions were frozen.

The original [Opus source audit](claude/source.md), [Neon reconstruction](gemini/graph.md) and [Fable memo](fable/memo.md) retain their initial claims. Pages 18 and 21 and the final reports identify corrections. Run `python -I -B docs/research/WP-0064/claude/audit.py` and `python -I -B docs/research/WP-0064/gemini/check.py` to reproduce their independent checks. The latter includes the checkout revision in its output.

Compile `moe.typ` with Typst 0.14.9 and bundled fonts. For the reviews and version history see the [packet ledger](../../../INDEX.md#wp-0064--gpu-resident-mixture-of-experts-routing-and-parallel-expert-execution).

## Reference scope

The [native source](https://github.com/jackgumpe/eledgercare/tree/8af6d7eb753c9826024e785523071c142093790c/research/astra/sources) and observed shapes govern claims about this path. The [grouped GEMM interface and reproducibility sections of cuBLAS 13.0](https://docs.nvidia.com/cuda/archive/13.0.2/cublas/index.html), [CUDA concurrency guide](https://docs.nvidia.com/cuda/archive/13.0.0/pdf/CUDA_C_Best_Practices_Guide.pdf#page=65), [RTX 5070 Ti specification](https://www.nvidia.com/en-me/geforce/graphics-cards/50-series/rtx-5070-family/) and [general top-k warning](https://docs.pytorch.org/docs/stable/generated/torch.topk.html) describe constraints and possibilities. They do not establish the actual kernel, tie policy, attainable bandwidth or performance of the archived worker. No hardware query is needed for reproduction.
