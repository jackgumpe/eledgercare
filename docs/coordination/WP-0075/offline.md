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
