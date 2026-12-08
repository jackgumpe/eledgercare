# Replaying WP-0059

The public workload consists of the filtered WP-0058 worker timeline, scalar fences and clocks. All commands below run CPU analysis of saved files. In PowerShell, set the current directory to the repository root and choose new, empty scratch directories for the outputs.

```powershell
$study = Join-Path $PWD 'docs/research/WP-0059'
$trace = Join-Path $PWD 'docs/research/WP-0058/page/timeline.json.gz'
$protocol = Join-Path $PWD 'docs/coordination/WP-0059/protocol.md'
$chairOutput = Join-Path $env:TEMP ('eld59-chair-' + [guid]::NewGuid())
$peerOutput = Join-Path $env:TEMP ('eld59-peer-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $chairOutput, $peerOutput | Out-Null
python -B "$study/controls.py"
python -B "$study/time_join.py" "$trace" "$chairOutput"
python -I -B "$study/review/reconstruct_wp0059.py" --repo "$PWD" --protocol "$protocol" --out "$peerOutput"
Copy-Item "$study/evidence/operators.json.gz","$study/evidence/observer.json" -Destination "$chairOutput"
python -B "$study/operator_join.py" "$trace" "$chairOutput/operators.json.gz" "$chairOutput"
python -B "$study/extra_checks.py" sensitivity "$trace" "$chairOutput"
python -B "$study/reconcile.py" "$chairOutput" "$peerOutput"
```

Inspect `independent-comparison.json`. The three independent output digests are in [review-repeat.json](evidence/review-repeat.json). On Windows CPython 3.12.10 all three matched the pre-opening bytes. JSON/CSV line endings may differ with another platform. The per-field comparison is numeric. Chair gap ordinals count from the successor; peer ordinals count from the predecessor. Both predecessor and successor correlations must agree. The chair encodes an empty interval with equal endpoints. The independent CSV uses blank endpoints, an explicit empty flag and length zero.

The original Kineto export, ETL/ETLX and full decoded system trace stay in private custody. A public rerun can check source-expression matches from `operators.json.gz`; it cannot independently reconstruct the ETLX from public files. The custodian additionally ran `project_ops.py` on the original trace, `observer.py` on the same run’s tags, and `point_witnesses.py` against the original decoded worker samples. For the archived sleep control and the three long page waits, `wait_stacks.ps1` read the original ETLX, and `waits.py describe` projected the target’s frames. `kernel.ps1` and `kernel.py` used the recorded code-address image and installed matching binaries. `wait_witnesses.py` checked export aliases, operator neighbors and first-user-frame limitations. Each relevant path, clock and digest is recorded in the [protocol](../../coordination/WP-0059/protocol.md), [input inventory](../../coordination/WP-0059/inputs.json) and [supporting pins](../../coordination/WP-0059/supporting-inputs.json). The scripts require no model import.

The supplied PDF’s original standard-library program was run independently in its extracted directory with `python -I -B replay.py`. In a separate scratch copy, `witnesses.py` regenerated the CSV used by `sensitivity.py`. All three standard outputs agreed with their attachments after converting Windows CRLF to LF. The independently authored chair reconstruction and Gemini implementation both started from the trace. [Reference return](evidence/reference.json) · [Frozen-input comparisons](evidence/attachment-comparison.json)
