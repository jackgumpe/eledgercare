"""Six isolated controls for the WP-0072 summary loop. No model or page inputs."""
from math import sqrt
from pathlib import Path
import sys
from time import monotonic_ns as now, thread_time_ns
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / ("WP-" + k)) for k in ("0072", "0070", "0066")]
from audit import require, sha
from incremental import Full, Append
from series import DEPTH, REFRESH, FULL, ADDED, work
import bench

ARMS = "APCSBG"
BLOCK = ["".join(ARMS[(i+j) % 6] for j in (0, 1, 5, 2, 4, 3)) for i in range(6)]
ORDERS = [ARMS] + (BLOCK + BLOCK[::-1]) * 2
WIDTHS = dict(A=FULL, P=FULL, C=[n-1 for n in FULL], S=ADDED, B=ADDED, G=[20])
DS = SimpleNamespace(_ACT_CLAMP=1.0e4)
SCALE = 1.0 / sqrt(128)
SEED = 7301


def expected(arm):
    widths = WIDTHS[arm]
    return dict(calls=DEPTH*len(widths), slots=DEPTH*sum(widths),
                per_layer=work("append") if arm == "B" else
                dict(reduced=widths, allocations=[], copied=[]))


def fixture(torch, device):
    """All inputs prepared before the first clock. No grouping across different heads."""
    bench.torch = torch
    gen = torch.Generator(device="cpu").manual_seed(SEED)
    keys = torch.randn((DEPTH, 672, 128), generator=gen, dtype=torch.float32)
    heads = torch.randn((DEPTH, 128), generator=gen).bfloat16()
    ident = dict(seed=SEED, keys=sha(keys.numpy().tobytes()),
                 heads=sha(heads.view(torch.uint8).numpy().tobytes()))
    k = keys.to(device)
    heads = heads.to(device)
    routers = [SimpleNamespace(head_cls=h) for h in heads]
    cases = {arm: [] for arm in ARMS}
    done = 0
    for p in REFRESH:
        b = p//32
        for i in range(DEPTH):
            def add(arm, chunk, n, lo, hi):
                item = SimpleNamespace(ik=chunk, width=n, router=routers[i])
                cases[arm].append((i, item, lo, hi))
            prefix = k[i:i+1, :p+1]
            add("A", prefix, b+1, 0, b)
            add("B", prefix, b+1, 0, b)
            add("P", torch.nn.functional.pad(prefix, (0, 0, 0, 32*(b+1)-p-1)), b+1, 0, b)
            add("C", prefix[:, :32*b], b, 0, b)
            add("S", prefix[:, 32*done:32*b], b-done, done, b)
            if p == REFRESH[-1]:
                add("G", prefix[:, :32*b], b, 0, b)
        done = b
    # The complete part of the last A table is the reference for all prefixes.
    refs = []
    for i, row, _, b in cases["A"][-DEPTH:]:
        means, valid = Full(DS).build(row, SCALE)
        require(i == len(refs) and valid.all().item() and means.isfinite().all().item(), "reference")
        refs.append(means[:, :b])
    return cases, refs, ident


def check_output(arm, table, ref, lo, hi):
    values, valid = table
    n = hi-lo + int(arm in "APB")
    require(values.shape == (1, n, 128) and valid.shape == (1, n)
            and valid.dtype == bench.torch.bool and valid.all().item(), "presence")
    bench.same(values[:, :hi-lo], ref[:, lo:hi], "completed bytes")
    if arm == "B":
        require(values[:, -1].count_nonzero().item() == 0, "active placeholder")


def loop(arm, rows, verify):
    factory = Append if arm == "B" else Full
    engines = [factory(DS) for _ in range(DEPTH)]
    for i, row, lo, hi in rows:
        engine = engines[i]
        engine.table = engine.build(row, SCALE)
        if verify is not None:
            check_output(arm, engine.table, verify[i], lo, hi)
    return engines


def exercise(arm, rows, refs, warm, drain):
    drain()
    start = now()
    thread = thread_time_ns()
    engines = loop(arm, rows, refs if warm else None)
    cpu = thread_time_ns() - thread
    submitted = now()
    drain()
    end = now()
    exp = expected(arm)
    require(len(rows) == exp["calls"], "row count")
    for i, (j, _, lo, hi) in enumerate(rows[-DEPTH:]):
        engine = engines[i]
        require(i == j and engine.work() == exp["per_layer"]
                and engine.builds == len(WIDTHS[arm]), "work")
        check_output(arm, engine.table, refs[i], lo, hi)
    return dict(arm=arm, start=start, submitted=submitted, end=end, loop_thread_ns=cpu,
                checked=now(), verified_calls=len(rows) if warm else DEPTH, **exp)
