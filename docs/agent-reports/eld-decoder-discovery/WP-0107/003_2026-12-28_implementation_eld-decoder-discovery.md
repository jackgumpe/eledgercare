# WP-0107 / 003 · Exact address sweep for expert projections

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0107/003_2026-12-28_implementation_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /003](https://github.com/jackgumpe/eledgercare/blob/9f267ff1a7008d49f8c89f40394423a0d47ba5ae/INDEX.md#L2678) |
| Category | implementation |
| Author / agent ID | eld-decoder-discovery |
| Actual session | OpenAI native Codex `/root/lla_discovery`, thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, WP-0066 Python 3.12.10 and PyTorch 2.13.0+cu130 on CPU. CUDA visibility empty throughout. |
| Published by | Author commits local. Unchanged chair publication pending. |
| Timestamp | 2026-12-28T09:54:21Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0107-address` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w107-discovery` |
| Base revision | `9f267ff1a7008d49f8c89f40394423a0d47ba5ae` |
| Deliverable revision | `1f31f5fdc9864e822c5d3f22c30ecca86c31a8b2` |
| Previous report | None in WP-0107 |
| Related work | I authored [WP-0106 /003](https://github.com/jackgumpe/eledgercare/blob/2dba986445b31b79618a423e17a1ca89d07286e0/docs/agent-reports/eld-decoder-discovery/WP-0106/003_2026-12-28_research_eld-decoder-discovery.md) and WP-0105 /003 route fixtures. The original grid and observer are other authors' work. |
| Status | ready-for-review |
| Next owner | eld-owner-probe /004 on integration |

## Summary

The CPU check compared **412,968,960 expected words** with direct synthetic matrix indexing or dense sums across all 45 checks. All matched. Six offline tests passed, including fault injection. These are author checks. Device comparisons are pending.

## Objective and acceptance criteria

Implement the [assigned sweep](../../../coordination/WP-0107/assignment.md) for gate, up and down, including every active input column, every output, four address digits and a dense signed control. Compare each arm with an independent bit pattern, record disagreement even if the two arms agree with each other, and retain evidence after numerical failures.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0107/address107.py` | `run(device)`, signed and address probes, checksums and first differences |
| Added in deliverable | `docs/research/WP-0107/address107_test.py` | CPU tests of coverage, values, faults and reporting |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0107/003_2026-12-28_implementation_eld-decoder-discovery.md` | Checks and handoff |
| Local scratch | `~/eLedgerCare-Speed/WP-0107/discovery` | Private temporary and cache root, mode 0700. No test outputs needed for reproduction. |

No model, service, device, installation, remote or shared file changes.

## Decisions and rationale

Use [the address proof](../../../research/WP-0106/isolation.md) with the [all-column amendment](../../../coordination/WP-0106/decision.md). A substitution from column 5 to 7 survives the alternating control. The active-column test detects it. The generator shifts a flat integer address. The oracle separately forms the address from projection, expert, output and column. For a digit plus one in 1 through 128, the high 16 bits of its exact FP32 representation are the BF16 word. Multiplication by $256^u$ increases the stored exponent by $8u$, adding $1024u$ to the word. Here $u$ is the source row for gate and up and the flattened slot for down. The maximum is $2^{95}$, finite and exact. In the dense control column zero counts twice, giving alternating outputs $+1,-1$.

The three routes select 6, 12 and 12 slots, with expert 4 in each. The last pair reverses row ownership and slot order. Check counts follow from $3(2(4·1280+1)+(4·896+1))=41{,}481$ planned grid calls. The corresponding 414,810 reference calls keep shape $1\times K$. No hardware execution is claimed. A single 140 MiB bank is reused. The largest input block is $896·12·896$ BF16 values. Output comparisons are batched by at most 64 columns. A compact summary reaches the host after each route and digit.

The JSON result carries `routes` and `checks`. Each check names `projection`, `route`, `digit` (0 through 3 or `dense`), `columns`, `words` per arm and `disagree` between arms. Both `native` and `grid` carry `bad` versus oracle, `nonfinite`, and `first`, either null or [column, flattened slot, output, expected word, actual word]. Dense uses column 0. Each `checksum` entry for `oracle`, `native` and `grid` sums unsigned words weighted by one-based contiguous position within the check. Even 65,535 times the triangular number of 13,762,560 fits signed int64. Use integer parsing. Checksums can collide, so direct bit comparisons govern.

## Verification

The checkout began clean. These commands ran on the source commit with the same private environment.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$HOME/eLedgerCare-Speed/WP-0107/discovery"
export XDG_CACHE_HOME="$TMPDIR/cache" TRITON_CACHE_DIR="$TMPDIR/triton" TORCHINDUCTOR_CACHE_DIR="$TMPDIR/inductor" CUDA_CACHE_PATH="$TMPDIR/cuda" TORCH_HOME="$TMPDIR/torch"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
set -eo pipefail
base=9f267ff1a7008d49f8c89f40394423a0d47ba5ae
candidate=1f31f5fdc9864e822c5d3f22c30ecca86c31a8b2
test "$(git rev-parse HEAD)" = "$candidate"
git diff --check "$base" "$candidate"
git diff --name-status "$base" "$candidate"
"$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B docs/research/WP-0107/address107_test.py -v
git status --porcelain
"$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python" -I -B - <<'PY'
import os, sys
import torch
sys.path.insert(0, 'docs/research/WP-0107')
import address107 as p
assert os.environ["CUDA_VISIBLE_DEVICES"] == "" and not torch.cuda.is_initialized()
print(sys.version.split()[0], torch.__version__)
count = calls = native = words = 0
storage = torch.empty(64,896,1280,dtype=torch.bfloat16)
for m,(n,k) in enumerate(((896,1280),(896,1280),(1280,896))):
    bank = storage.view(64,n,k)
    for digit in (0,1,2,3,"dense"):
        p._fill(bank,m,digit)
        for rows in p._routes().values():
            ids = torch.tensor(rows)
            slots = ids.numel()
            scale = torch.tensor([256.0**(q if m==2 else q//6) for q in range(slots)])
            columns = k if digit != "dense" else 1
            for start in range(0,columns,64):
                stop = min(start+64,columns)
                want = p._expected(m,n,k,digit,ids,start,stop)
                if digit == "dense":
                    got = bank.index_select(0,ids.flatten()).sum(-1,dtype=torch.float32)[None]
                else:
                    plane = bank[:,:,start:stop].index_select(0,ids.flatten())
                    got = plane.float().permute(2,0,1) * scale[None,:,None]
                assert torch.equal(p._words(got.bfloat16().contiguous()),want)
                words += got.numel()
            count += 1
            calls += columns
            native += slots*columns
assert not torch.cuda.is_initialized()
print(count,calls,native,words)
assert (count,calls,native,words) == (45,41481,414810,412968960)
PY
```

Exit zero for both checks. The diff contained only the two source files and passed whitespace checks. All six tests passed. The second check printed `45 41481 414810 412968960`. It used CPU indexing for active columns and FP32 sums for dense controls. CUDA remained uninitialized. The checkout stayed clean.

## Review map

Inspect [the diff](https://github.com/jackgumpe/eledgercare/compare/9f267ff1a7008d49f8c89f40394423a0d47ba5ae...1f31f5fdc9864e822c5d3f22c30ecca86c31a8b2), especially `_expected`, `_sweep`, the contiguous per-slot down inputs and `_compare`. Compare both integrated source blobs before omitting the author-only HEAD check. Use the reviewer's own scratch directory.

## Risks, disagreements, and unfinished work

No GPU, Triton execution, model or timing. Actual device peak, elapsed time and outputs are unknown. CPU tests use synthetic matrices and a stand-in for the grid. The fixed routes select 12 distinct experts out of 64. The sweep cannot rule out a common input and weight permutation or every multiple fault. The frozen `slot._linear` allocates its own output. This diagnostic cannot pre-poison that internal allocation. Invalid route rejection, graph replay and crossed products belong to the separate chair checks.

## Handoff

Chair publication and remote confirmation remain pending. Bind /004 to the integrated candidate before any live release. The author does not approve this implementation.
