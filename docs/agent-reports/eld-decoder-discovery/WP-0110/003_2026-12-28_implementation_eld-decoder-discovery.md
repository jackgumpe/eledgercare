# WP-0110 / 003 · Down product identity and complete stores

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0110/003_2026-12-28_implementation_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/b9ff093ece8f9535a89f081b002c1fc7584578db/INDEX.md#L2718) |
| Category | implementation |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` and `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, WP-0066 Python 3.12.10 and PyTorch 2.13.0+cu130 on CPU |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T18:24:06Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0110-slots` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w110-discovery` |
| Base revision | `b9ff093ece8f9535a89f081b002c1fc7584578db` |
| Deliverable revision | `399a283c0571c783c8edbc6ec305789231181ecd` |
| Previous report | None in WP-0110 |
| Related work | I authored [WP-0108 /003 stores](https://github.com/jackgumpe/eledgercare/blob/d1fc2174c6b1a16f4497a1fab72e76b660d9ef4d/docs/agent-reports/eld-decoder-discovery/WP-0108/003_2026-12-28_implementation_eld-decoder-discovery.md), [WP-0109 /003 clock](https://github.com/jackgumpe/eledgercare/blob/d67bdb4a0c59d8478c4f748a9733a2998523d3e1/docs/agent-reports/eld-decoder-discovery/WP-0109/003_2026-12-28_implementation_eld-decoder-discovery.md) and WP-0105 through WP-0107 /003. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 after integration |

## Summary

The CPU substitute passed all 38,534 launches. Substituting one product from the same expert in another row produced 2,560 differences at the intended destination. A separate CPU matrix-vector check matched all 138,240 selected words. These are author checks. Device execution remains pending.

## Objective and acceptance criteria

Implement the [assigned down diagnostics](../../../coordination/WP-0110/assignment.md) with distinct product inputs per slot, full column and output coverage on 12 experts at each row count, spot checks across all 64 experts, guard checks, first differences, a standard-library verifier and fault tests. Targets are under 180 seconds, 1 GiB transient memory and 400 KiB evidence.

## Change inventory

| Action | Exact path or external resource | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0110/stores110.py` | `run(device, launch)`, `verify(record)`, slot probes and guard accounting |
| Added in deliverable | `docs/research/WP-0110/stores110_test.py` | CPU substitute, address and overwrite faults, rejection and coverage checks |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0110/003_2026-12-28_implementation_eld-decoder-discovery.md` | Verification and handoff |
| Local scratch | `~/eLedgerCare-Speed/WP-0110/discovery` | Private temporary and cache root, mode 0700. No required output files. |

No model, GPU, service, installation, shared ledger or remote changes.

## Decisions and rationale

The earlier gate shares inputs across six slots. Here row $r$ and slot $s$ select product index $q=6r+s$. For expert $e$, output $n$ and column $c$ use zero-based address $a=(1280e+n)896+c$. All addresses are below $128^4$. Pass $d=0,1,2,3$ stores $1+(\lfloor a/128^d\rfloor\bmod128)$. Any fixed address substitution changes at least one pass. Each slot activates column $c$ with value $v_q=\sigma(-256)^q$ for layout sign $\sigma$ equal to +1 or −1. Result magnitudes lie in $[256^q,128·256^q]$. These intervals are disjoint. All products through $2^{95}$ are BF16 exact. A dense input repeats $v_q$ across all columns. Weights alternate as $(-1)^{n+c}$ with column zero doubled. The 896 original terms cancel, leaving $(-1)^n v_q$.

Two singletons, two disjoint-row orders and one shifted shared-expert layout cover all 896 columns. In the shared layout expert 4 occurs at $q=2$ and $q=7$. Even with the correct expert, substituting slot 2's vector at slot 7 changes the result. Another 22 layouts sample 15 columns at both widths. Each layout also gets the dense test. The 395 batches include 471,444,480 output words and 2,466,176 guard words.

Each input receives two launches into distinct aligned regions initialized with different poison words. A 32-word guard protects each side. Compare all raw words at each batch boundary of at most 64 columns. A changed guard ends the sweep after the affected batch. Other numerical mismatches remain recorded and runtime errors propagate. The summary includes `bad` output words, `poison` retained words, `paired` coordinates retaining both initialization patterns and `guards` changed guard words. A paired signature supports an omitted store. The first output fault includes row, slot, flattened index, expert and output. Each batch retains a SHA-256 digest, counts and the first differing word. Verification reconstructs the expected bytes and checks order, counts, coordinates and digest agreement. One changed word permits a full digest reconstruction. With multiple changes, the reader can validate consistency but cannot recover the remaining actual words.

## Verification

The checkout began clean. The following commands ran against the source commit. Reviewers should use their own temporary roots and confirm integrated source blobs before adapting the HEAD check.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0110/discovery"
export XDG_CACHE_HOME="$TMPDIR/cache" TRITON_CACHE_DIR="$TMPDIR/triton" TORCHINDUCTOR_CACHE_DIR="$TMPDIR/inductor" CUDA_CACHE_PATH="$TMPDIR/cuda" TORCH_HOME="$TMPDIR/torch"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
time "$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B docs/research/WP-0110/stores110_test.py -v
set -e
base=b9ff093ece8f9535a89f081b002c1fc7584578db
candidate=399a283c0571c783c8edbc6ec305789231181ecd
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
import hashlib, json, resource, sys
sys.path.insert(0, 'docs/research/WP-0110')
import stores110 as s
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
print('peak KiB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
PY
git status --porcelain
"$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B - <<'PY'
import resource, sys, torch
sys.path.insert(0, 'docs/research/WP-0110')
import stores110 as s
bank = torch.empty((64, 1280, 896), dtype=torch.bfloat16)
words = checks = 0
for digit in (0, 1, 2, 3, 'dense'):
    s._fill(torch, bank, digit)
    p = next(x for x in s._plan() if x.name == 'shared' and x.digit == digit)
    x, ids = s._inputs(torch, p, 'cpu')
    for q in range(12):
        r, t = divmod(q, 6)
        value = (-256.0)**q
        base = x[:, r, t]
        if digit == 'dense':
            assert (base == value).all()
        else:
            assert (base.diagonal() == value).all() and int(base.count_nonzero()) == 896
        for c in ((0,) if digit == 'dense' else (5, 895)):
            batch = p._replace(cols=(c,))
            data = torch.frombuffer(bytearray(s._expected(batch)),dtype=torch.bfloat16)
            start = 32 + q * 1280
            actual = torch.mv(bank[ids[r,t]].float(), base[c].float()).bfloat16()
            assert torch.equal(actual, data[start:start+1280])
            checks += 1
            words += actual.numel()
assert not torch.cuda.is_initialized()
print(checks, words, 'peak KiB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
PY
```

Eight tests passed in 11.631 seconds. The CPU substitute checked shape, dtype, alignment, disjoint storage, gathered active columns and dense sums. The shared product substitution changed 1,280 outputs twice with zero poison or guard errors. A column 5 to 7 substitution changed two words. An omitted store also changed two but retained both poisons. Two damaged guards stopped execution after 128 launches. An injected launch exception propagated.

The separate standard-library check verified a 75,311-byte pass record and a one-guard stop, then rejected an altered witness. Peak process memory was 33,952 KiB. The additional CPU check inspected every slot's product tensor and computed 108 explicit matrix-vector products over columns 5 and 895 and dense inputs. All 138,240 words matched. Its peak process memory was 761,800 KiB. CUDA remained uninitialized. Source whitespace and status checks passed, with only the two named files in the diff.

## Review map

Inspect [the pinned diff](https://github.com/jackgumpe/eledgercare/compare/b9ff093ece8f9535a89f081b002c1fc7584578db...399a283c0571c783c8edbc6ec305789231181ecd), especially `_scales`, `_inputs`, `_expected`, aligned output views, the shared-slot substitution and `_check` bounds on the earliest differing word.

## Risks, disagreements, and unfinished work

The bank occupies 140 MiB. The largest input block is under 19 MiB and the guarded arena under 4 MiB. Device runtime and peak memory require measurement. Guards can expose nearby final damage only. A common column permutation in both operands may survive. The spot routes do not exhaust every expert and column combination. No kernel or model execution occurred.

## Handoff

Chair publication and remote confirmation remain pending. Send the exact integrated source to /004 before any device release.
