# Which projection orders can still match the singleton?

**Test the native width-one dot product on five sparse output coordinates before rewriting a kernel.** A single synthetic matrix at each of the two shapes separates six fully custom Triton candidates. A mismatch eliminates a proposed order under its stated arithmetic assumptions. A match earns a harder test.

## Why both shapes matter

In [trial 6](../WP-0105/evidence/trial-6.json) my [previous grid](../WP-0105/slot.py) first disagreed at forced singleton gate slot 2, output 71 (zero-based). The [singleton reference](../WP-0105/resident.py) gave `0xbd31`, the grid `0xbd30`. The final output matched. Across 2,070 real rounds, 1,951 differed somewhere. [Trial 7](../WP-0105/evidence/trial-7.json) contains no grid timings.

Among 409 real rounds with **zero** mismatches at gate, up, SiLU and product, 290 differed at down, including 130 of 220 such singleton rounds. Only 16 of those 290 differed at the final output. Count the grid once per real case in the [observer’s](../WP-0105/challenge105.py) [stage order](../WP-0105/protocol105.py), excluding split replays. Propagation from the first four stored tensors cannot explain these 290 down failures. Wrong addresses, stale data and arithmetic are still possible. The saved words alone cannot specify the native reduction.

## Three ways to schedule the same products

For each of six slots per row, let `K` be the input width and `N` the output width. Gate and up use `(K,N)=(1280,896)`, down uses `(896,1280)`. The target is the BF16 word from width-one `F.linear` per output, with its internal order unknown. For one selected expert, weight row `w` and input `x`, define product `p[k] = FP32(w[k]) × FP32(x[k])` for zero-based `k < K`. Assume finite BF16 inputs, products exactly representable in FP32, no range exceptions, every addition rounded to nearest-even FP32 and one final nearest-even BF16 conversion. The witnesses satisfy these assumptions. A fold starts at positive zero and adds each term in turn.

- **Striped tree A.** For each lane `i < L`, fold `p[i], p[i+L], …` in increasing index. Pair adjacent lane totals, sum each pair and repeat until one remains. Test `L=32,128`. A rival A32-far pairs the lower and upper halves at each level instead. Every index has one quotient and remainder modulo `L`, so each enters exactly once. The longest dependency chain has `K/L + log₂ L` additions. The earlier grid used 128 lanes with an unspecified `tl.sum` tree. It is unsafe to ascribe either explicit tree to it.
- **Ordered stream B.** One independent accumulator per output takes `K` successive adds in index order. A program owns 128 outputs. A private bank packed as `[expert,k,output]` lets adjacent outputs read adjacent weights at fixed `k`. Verify the transpose by bits. Start the diagnostic with original strides to isolate order. Serial dependency and just 42 gate or 60 down programs per singleton may outweigh contiguous reads.
- **Chunk tree C.** Sum adjacent pairs recursively inside each contiguous group of 16 or 32 products. Fold the resulting totals in increasing group order. At width 16 this creates 80 or 56 ordered updates, each consuming a four-level tree. Each input belongs to one group.

For A and C, use 16 outputs per program, giving 336 gate or 480 down programs per singleton. Specify pairings via explicit reshape, permutation and split, then rounded adds. Inspect generated instructions and data dependencies for reassociation, contraction, flush-to-zero, conversions and spills. Fusing an exact normal product with an add alone cannot change its rounded sum. Do not generalize to exceptional inputs. Check signed zeros by bits. Reject a build that fails its own probes.

## Five output words discriminate six proposals

Feed all ones. Place these sparse weight rows at outputs 71–75, other coefficients zero. Use `a = −11/256`, `b = −2⁻¹³`, `t = −3 × 2⁻³¹`. For P(h), put `a,b,t,t` at indices `0,1,h,h+1`. Q puts `t,t,a,b` at 0–3. R puts `a,b,t,t` at 0,1,47,48.

The sum `m = a + b = −353/8192` is exactly halfway between the two observed words. One FP32 step here is `2⁻²⁸`. Adding `t` moves just 3/8 of a step, so repeated single additions leave `m` unchanged. The final tie rounds to even `0xbd30` (digit 0). Grouping both small terms first moves 3/4 of a step, rounding to one step below `m` and then `0xbd31` (digit 1). For P(32), A32 loses one small term at `a` and retains the other at `b`. Their sum rounds back to `m`. A128 combines the two small terms first. Q makes B combine them first too. R splits them across consecutive C16 groups but keeps them together in one C32 group. This constructs the same word pair without reconstructing the actual failure.

| Digit per output | P(2) | P(32) | P(128) | Q | R |
| --- | --- | --- | --- | --- | --- |
| A32 | 1 | 0 | 0 | 1 | 0 |
| A128 | 1 | 1 | 0 | 1 | 1 |
| A32-far | 0 | 0 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 1 | 0 |
| C16 | 1 | 1 | 1 | 1 | 0 |
| C32 | 1 | 1 | 1 | 1 | 1 |

```python
import struct
from functools import reduce

def add(a, b):
    return struct.unpack(">f", struct.pack(">f", a + b))[0]

def fold(v):
    return reduce(add, v, 0.0)

def tree(v, far=False):
    while len(v) > 1:
        half = len(v) // 2
        u, w = (v[:half], v[half:]) if far else (v[::2], v[1::2])
        v = list(map(add, u, w))
    return v[0]

def digit(x):
    u = struct.unpack(">I", struct.pack(">f", x))[0]
    word = (u + 32767 + ((u >> 16) & 1)) >> 16
    assert word in (0xbd30, 0xbd31)
    return str(word & 1)

a, b, t = -11/256, -2**-13, -3 * 2**-31
probes = [{0:a, 1:b, h:t, h+1:t} for h in (2, 32, 128)]
probes += [{0:t, 1:t, 2:a, 3:b}, {0:a, 1:b, 47:t, 48:t}]
for k in (1280, 896):
    columns = []
    for probe in probes:
        p = [probe.get(i, 0.0) for i in range(k)]
        striped = [tree([fold(p[i::n]) for i in range(n)], far)
                   for n, far in ((32, False), (128, False), (32, True))]
        chunks = [fold(tree(p[i:i+n]) for i in range(0, k, n)) for n in (16, 32)]
        columns.append(list(map(digit, [*striped, fold(p), *chunks])))
    signatures = ["".join(row) for row in zip(*columns)]
    assert signatures == ["10010", "11011", "00000", "00010", "11110", "11111"]
    print(k, *signatures)
```

## Decision and cost

Keep [WP-0105’s boundaries and timing rule](../../coordination/WP-0105/plan.md) at base `413f736c267f4614aaf9597f29f3bf8cd7c94e74`. Each candidate computes all three projections directly. For zero-based row `r` and position `j` from 0 to 5, read the clamped device ID at slot `6r+j` on each replay, reject invalid original routes at the fence and keep row `r` for gate/up and slot `6r+j` for down. Use width-one native SiLU, separate BF16 product, ordered weighting and shared addition. Check all seven stages and split pairs. Any differing bit, invalid acceptance or incomplete audit withholds timing.

One singleton selects `6 × 3 × 896 × 1280 × 2` = 39.375 MiB of logical weights. With program-local accumulators the direct kernels avoid that much gather staging and its reread. Actual traffic is unknown. Budget one private 420 MiB bank for one layer, repacking between designs if needed. Fence and retire captured graphs before repacking. Report packing, compilation, graph setup and peak allocation separately. On the singleton cases w09-1 and w02-1 compare synchronized routed microseconds per call against gather, charging copies and fences. Require eight positive matched block savings per case with median exceeding the larger within-arm range, 16 calls per block. Failure on either case defeats a consistent gain.

**Smallest decision.** First obtain the five native words at each exact shape with fixed alignment and standalone down inputs. Include exact single-term controls of both signs in the same matrix to challenge constant outputs. Select orders separately by shape. Repeat with shifted rows, changed alignment and nonuniform exact operand checks since all ones hide input permutations. If a signature falls outside the table, stop fitting these six orders for that shape and retain gather. Even a unique match here leaves other trees possible. Confirm a survivor against held-out probes and the full [prior audit](../WP-0105/findings.md) before timing. These are proposed tests only.
