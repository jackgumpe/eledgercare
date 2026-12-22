# Offline observations at the frozen check

Chair ran the following from the repository root at `23fac3c3383e7b21df272a288172b399fc40d32e` in the existing Linux environments. [Transcript of the numeric output](cpu.txt). The standard-library command prints the same output except for the last line. Both exited successfully. The default check on Python 3.12.3 requires only this repository. The optional command uses the existing WP-0066 Python 3.12.10 environment and a private scratch home. It makes no network or model requests.

```sh
python3 -I -B docs/research/WP-0075/check.py
v66="$HOME/eLedgerCare-Speed/WP-0066/venv"
private="$HOME/eLedgerCare-Speed/WP-0075"
CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HOME="$private/chair" "$v66/bin/python" -I -B docs/research/WP-0075/check.py --torch-cpu
```

[Check source](../../research/WP-0075/check.py). The Python code verifies the two source digests, the summary, the evidence inventory and the 24 cached traces it reads. It recomputes elapsed differences using event endpoints. Each of the six detailed traces has 16 sampled steps and each of those has 12 layer visits. The same ordinary cached controls are used for both profiles of one input.

The optional check compiles the pinned files to retrieve function bodies without executing module initialization. It observes the original sort as it runs, passes through both outputs and compares the value tensor with the input. The constructed rows have shape [1,1,n] before selection. Fifteen fixtures at each width from 1 through 33 include ties, mixed signs of zero, no remote block, clamped score limits, nonfinite inputs before sanitization, fallback and eight seeded random rows with masks. Four more masks surround the two page changes on invented zero scores. This yields 499 comparisons. No native weights, recorded query tensors, model invocation, candidate implementation or speed measurement are involved.

## Retrospective check on the earlier stock trace

The runtime opening raised the possibility that the wait for expert counts might pay for unfinished selection work. To test that mechanism in the available recorded activity window the chair froze [trace.py](../../research/WP-0075/trace.py) at `c4fdf5ea1fa313bd9439adee7dda42cf3176f361`, then ran `python3 -I -B docs/research/WP-0075/trace.py` under Python 3.12.3. [Observed counts](trace.txt). This is a secondary analysis of WP-0069 data at `9c81388b487016a45bddcc6d08a6322ff9db8073`. It uses the same positions, boundaries and launch ID as the [original check](../../research/WP-0069/launches.py). No new trace or device activity.

The 26,816 launch correlations matched exactly once each. In 96 selection spans 11 of 5,280 kernels ended strictly after the next boundary, in three spans. For preparation 19 of 5,184 did so, in two spans. No such kernel finished after the next entry to the expert count read. The earlier worker ran stock under heavy tracing on a different input. This check concerns only recorded kernel end times on that run. It cannot rule out waiting, prove the absence of deferred work elsewhere, or assign cost to Entmax on the later cached runs.
