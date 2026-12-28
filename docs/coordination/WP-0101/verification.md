# Reproducing the live prediction checks

The [study](../../research/WP-0101/findings.md) makes the scientific claims. This note records how to challenge those claims and the limits of the release. All inputs were synthetic. The service has ended. Nothing in this note authorizes another launch.

## Before and after the series

The [one-use release](release.json) records the exact Bash bindings and command bodies under `operations`. The chair ran `cpu_checks` on the reviewed source in the integrated pre-release tree. It compares the previous verifier bytes, imports, traces and two saved outputs, checks the stock warm-up pin and runs the WP-0100 CPU exercise with the isolated runtime. The Python 3.12.3 standard-library tests compared 4,094 binary prefix/policy inputs, valid receipts for the full schedule and nine corruptions. The isolated 3.12.10 runtime exercised real Torch and Transformers cache objects on CPU. All passed.

Opus first hit a missing WP-0100 /005 report in its sparse review tree during the previous recount. The chair included that historical report directory in the sparse selection at the same revision. The reviewer reran it successfully. There was no source correction. The chair also checked the repeated live control flow with scripted choices and artificial twelve-layer CPU arithmetic. That exercise uses the same `probe.run` and tests branch installation, consecutive attempts, both stop positions and both levels of observation. All 24 traversals matched. The original private script is reproduced as [cpu_chain.py](cpu_chain.py). Its small CPU model has no bearing on GPU performance or OCR quality.

The CPython checks before and after the service followed `cpu_capture` and `cpu_return`. The dependency lock, installed manifest, model and notice checks and synthetic rasters were unchanged. With `unit` the chair opened one user service, with `observe_pids` bound the service to the supervisor and one worker, and with `return_check` independently observed retirement, no compute jobs and exclusive reacquisition and return of the project lock. Admission and return were checked on the released commit. The service used the existing checkpoint, a fresh writable directory, offline model settings, a 12 GiB Torch limit and no other worker. No retry.

## Observations

The controller [opened](../../research/WP-0101/evidence/opening.json) at 04:37:24 UTC on 28 December 2026 and [closed](../../research/WP-0101/evidence/terminal.json) at 04:57:52. The monotonic interval was 1228.925 s, including warm-up, audits, timings, grading and model checks. This interval is separate from the paired metric. All 20 scheduled requests finished after the stock startup. The 594 resource samples show at most 8,812 MiB of worker GPU use and at least 12,502,413,312 free filesystem bytes. The largest sampled size of the private series was 8,158,152 bytes. The service log occupied 102,878 bytes. The private packet, chair and series directories had mode 0700.

The per-request Torch reserved peak rose from 7,192 to 8,456 MiB over the 20 calls. Consecutive differences were 58 MiB except for the first dense predictor audit at slot 6, which rose 220 MiB. Each request uses a fresh stream and graph set. These observations cannot isolate the causes of the increase or bound growth for a longer service. [WP-0091](../../research/WP-0091/findings.md) provides a separate lifetime comparison.

For the short and dense requests the raw records include prefixes, choices, comparisons and monotonic endpoints. The [recount](../../research/WP-0101/recount.py) needs no model installation. The service compared the live positions before saving the trace digest, so the offline check can reconstruct and verify the digest without having the live tensors. The heavy audits retain digests in place of the floating-point vectors. Equal digests support equality of the recorded logical bytes. The light requests have no per-score or state hashes.

## Interpretation of independent review

The chair accepts [the independent review](../../agent-reports/eld-math-reviewer/WP-0101/003_2026-12-28_review_eld-math-reviewer.md) of the negative timing result. The one faster pair coincides with the longest serial short request. The record cannot say why that serial request took longer. Keep it in the comparison.

Neon’s effective-cost check is conditional on a constant serial step cost, unchanged shared time and unchanged single steps. Let $T_A$ and $T_B$ be total serial and predictive times for one window over $n$ timing pairs. Use the [study’s](../../research/WP-0101/findings.md) per-request $D,B,H,c$ and fold extra overhead into effective pair cost $q_{\mathrm{eff}}=q+u/B$. Each predictive request has $B>0$. Then $T_B-T_A=n[Bq_{\mathrm{eff}}-(B+H)c]$. Both total gaps were positive. Since nonnegative shared work gives $c\le T_A/(nD)$, substitution gives

$$
\frac{q_{\mathrm{eff}}}{c} = 1+\frac{H}{B}+\frac{T_B-T_A}{nBc}
\;\ge\; 1+\frac{H}{B}+\frac{D(T_B-T_A)}{B T_A}.
$$

The right sides are 1.747892… for short and 1.976693… for dense. The reviewer’s 1.75 and 1.98 are rounded summaries. These lower bounds assume the simplified cost model. For an apparent speedup the gap would be negative and the direction of this substitution would reverse.

Dividing each total gap by $25nB$ gives a break-even saving of 0.463 ms on short and 0.396 ms on dense per extra position read if this one change absorbs the entire gap. No per-read cost was observed. The two-row operation also calls the explicit row-cloning helper 50 times per attempt and uses two concatenations per layer plus one at embedding input. Preserve the distinction between these source counts and wall-clock attribution.

## Replay without inference

Run from the product root. Only the last command requires the existing isolated environment.

```sh
set -eo pipefail
rd=docs/research/WP-0101
co=docs/coordination/WP-0101
v66="$HOME/eLedgerCare-Speed/WP-0066/venv"
python3 -I -B "$rd/oracle.py"
python3 -I -B "$rd/check.py"
python3 -I -B docs/research/WP-0100/primed/recount.py
python3 -I -B "$rd/recount.py" | diff - "$co/summary.json"
python3 -I -B "$co/challenge.py"
CUDA_VISIBLE_DEVICES='' HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 "$v66/bin/python" -I -B "$co/cpu_chain.py"
```

The [challenge](challenge.py) changes in-memory copies of the captured dense records. Twelve stale single-layer rotary digests at 1,920 were individually detected without changing tokens. Substitution of the rejected stage at 1,920 for the accepted one at 1,921 and mislabeling the terminal discard as an ordinary miss were also detected. A simulated timing guard error triggered the machine label “difference” in both arms. As Opus noted, a failed serial timing control must be called inconclusive. Neither real arm exhibited that failure.

The chair reproduced all receipts byte for byte from the returned record directory plus the separate [return check](../../research/WP-0101/evidence/return.json). [Inventory](inventory.txt) lists the complete packet diff. From the product root, `sha256sum --check --quiet docs/coordination/WP-0101/SHA256SUMS` verifies the fixed packet paths, excluding the checksum file itself and the mutable shared ledgers.

The [brief](../../research/WP-0101/brief.pdf) was built twice with `python3 -I -B docs/coordination/WP-0101/brief.py` and the existing local typst 0.14.9 Python package (Typst 0.14.2 engine). Both builds had the same SHA-256. The chair inspected the two pages rendered by `pdftoppm -png -r 88` and verified the three links with `pdfinfo -url`.
