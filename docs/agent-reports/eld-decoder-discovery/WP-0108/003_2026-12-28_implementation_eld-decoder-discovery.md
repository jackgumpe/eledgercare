# WP-0108 / 003 · Gate address and complete store checks

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0108/003_2026-12-28_implementation_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/d51c70ee175d655f7e16c2907d323e2e17914294/INDEX.md#L2692) |
| Category | implementation |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` and `xhigh`. Backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, WP-0066 Python 3.12.10 and PyTorch 2.13.0+cu130 on CPU |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T16:11:45Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0108-stores` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w108-discovery` |
| Base revision | `d51c70ee175d655f7e16c2907d323e2e17914294` |
| Deliverable revision | `5b6d6c6d4da66e6d77dcbbafb7c38a0878af083b` |
| Previous report | None in WP-0108 |
| Related work | I authored [WP-0107 /003](https://github.com/jackgumpe/eledgercare/blob/7f36391a8b0ba539ada371cf36a7ec70ed374a1e/docs/agent-reports/eld-decoder-discovery/WP-0107/003_2026-12-28_implementation_eld-decoder-discovery.md), WP-0106 /003 isolation and WP-0105 /003 fixtures. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 after integration |

## Summary

A CPU substitute passed all 33,410 launches. The verifier accepted a complete 67,281-byte record and a failed guard stop. It rejected an altered witness. A column substitution and a missing store produced different signatures at the same coordinate. These are author checks. Device results remain open.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0108/assignment.md) calls for synthetic address and store checks of an injected gate on one or two rows. Test all columns and outputs on selected routes, reverse rows and slots, include signed scales, dense terms, every expert in spot checks and expert 4 in slot 2. Check overwrites and adjacent guard words. Require a standard-library reader, records below 300 KiB, runtime below 180 seconds and additional memory below 1 GiB.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0108/stores108.py` | `run(device, launch)`, `verify(record)`, planned probes and failure details |
| Added in deliverable | `docs/research/WP-0108/stores108_test.py` | CPU substitute, fault injections, coverage and malformed evidence |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0108/003_2026-12-28_implementation_eld-decoder-discovery.md` | Report and reproduction |
| Local scratch | `~/eLedgerCare-Speed/WP-0108/discovery` | Private cache and temporary root, mode 0700. No required evidence files. |

No installations, model, GPU, network, shared file or service changes.

## Decisions and rationale

For zero-based expert $e$, output $n$ and column $c$, take $a=(896e+n)1280+c$. Each pass $d=0,1,2,3$ stores $1+(\lfloor a/128^d\rfloor\bmod128)$. Since $0\le a<64·896·1280<128^4$, any fixed substitution of a different matrix address changes at least one digit. A signed one-hot input with scale $s$ in $\{1,-1,256,-256\}$ gives an exact BF16 product. The reader builds words from the high half of exact FP32 values. It exploits the multiple of 128 in the row stride to reuse higher digits within each 128-column block. For dense inputs of value $s$, alternating signs $(-1)^{n+c}$ sum to zero before doubling column zero. The resulting target is $s(-1)^n$. This control alone misses substitutions between columns 5 and 7.

Each input is launched twice into separate aligned regions after filling the output words with `0x7fc1` and `0xffd3` respectively. Both differ from every valid result. The 32 words on each side of each region carry distinct side and repeat patterns. Each 64-column batch or shorter tail goes to the host for a full byte comparison. A changed guard ends the sweep at the batch boundary. Runtime exceptions propagate. The chair will stop subsequent work on guard damage.

The record carries per-batch SHA-256 over the actual little-endian words including guards. The reader checks the planned order, expected digests, counts and first witness. A single difference allows reconstruction of the failed digest. Multiple differences leave unrecoverable bytes. The passed flag then stays false. The counter `bad` counts incorrect output words, `poison` the subset retaining their initial value, `paired` coordinates retaining both poisons, and `guards` changed guard words. A paired failure supports a missing store. A wrong finite result could reflect arithmetic or addressing.

## Verification

The branch began clean. I ran the following on the committed source. Use the reviewer's private scratch path when reproducing.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0108/discovery"
export XDG_CACHE_HOME="$TMPDIR/cache" TRITON_CACHE_DIR="$TMPDIR/triton" TORCHINDUCTOR_CACHE_DIR="$TMPDIR/inductor" CUDA_CACHE_PATH="$TMPDIR/cuda" TORCH_HOME="$TMPDIR/torch"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
time "$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B docs/research/WP-0108/stores108_test.py -v
set -e
base=d51c70ee175d655f7e16c2907d323e2e17914294
candidate=5b6d6c6d4da66e6d77dcbbafb7c38a0878af083b
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
git status --porcelain
git --version
"$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B - <<'PY'
import os, sys, torch
assert os.environ["CUDA_VISIBLE_DEVICES"] == "" and not torch.cuda.is_initialized()
print(sys.version.split()[0], torch.__version__)
PY
"$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B -S - <<'PY'
import hashlib, json, sys
sys.path.insert(0, 'docs/research/WP-0108')
import stores108 as s
checks = []
for p in s._plan():
    digest = hashlib.sha256(s._expected(p)).hexdigest()
    checks.append(dict(name=p.name, digit=p.digit, column=p.cols[0], sha256=digest,
                       bad=0, poison=0, paired=0, guards=0, witness=None))
record = dict(s._summary(checks), checks=checks)
print(len(json.dumps(record)), s.verify(record))
p = next(s._plan())
raw = bytearray(s._expected(p))
raw[0:2] = b'\x00\x00'
single = [dict(checks[0], guards=1, witness=[0,0], sha256=hashlib.sha256(raw).hexdigest())]
damage = dict(s._summary(single), checks=single)
print(s.verify(damage))
single[0]['witness'][1] = 1
damage = dict(s._summary(single), checks=single)
try:
    s.verify(damage)
except ValueError:
    print('inconsistent single-word evidence rejected')
else:
    raise AssertionError
assert 'torch' not in sys.modules
PY
git status --porcelain
```

Six tests passed in 13.767 seconds. The CPU substitute used actual matrix gathers for one-hot inputs and FP32 sums for dense inputs. It checked alignment on every call. The 353 batches covered 296,948,736 outputs and 2,138,240 guard words. The test replacing column 5 with 7 at slot 2, expert 4, output 31 gave two errors and zero paired retentions. Leaving both words unwritten gave two errors and one paired retention. Two corrupted guards stopped after 128 calls. An injected launch exception propagated.

The separate standard-library check regenerated a clean transcript, verified the first-batch single guard error at word zero and rejected a changed witness. The source diff contained only the two named files, whitespace checks passed and status was clean. Both invocations exited zero.

## Review map

Inspect [the pinned diff](https://github.com/jackgumpe/eledgercare/compare/d51c70ee175d655f7e16c2907d323e2e17914294...5b6d6c6d4da66e6d77dcbbafb7c38a0878af083b). Check `_plan`, `_fill` against `_expected`, nonzero aligned offsets in `run`, `_compare` and incomplete record handling in `verify`. Confirm integrated blobs before adapting the author HEAD check.

## Risks, disagreements, and unfinished work

The bank is 140 MiB. The largest input and guarded arena are 6.25 MiB and under 2.65 MiB respectively. Generation uses one expert's worth of integer offsets at a time. Actual device peak memory and elapsed time require measurement. Neither the kernel nor GPU was exercised here. Guard words detect nearby final damage only. A common input and weight permutation may survive. Additional routes cover every expert at 15 columns per digit, with exhaustive column coverage confined to the three primary routes.

## Handoff

Chair publication and remote confirmation remain pending. Bind /004 to the exact integrated revision for independent review before any live release.
