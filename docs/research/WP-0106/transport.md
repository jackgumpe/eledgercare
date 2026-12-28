# Can Triton move the weights and leave every dot product native?

**Test direct copies from the original expert tensors against a packed Triton copy and the existing gather.** The first option could eliminate the 420 MiB duplicate bank at one layer. A second decision is whether to retain selected weights across calls. The saved route sequence gives a reason to test retention separately by width.

In [trial 6](../WP-0105/evidence/trial-6.json) the width-one gather matched all seven stages on 2,070 real rounds and 16 forced cases. The [custom grid](../WP-0105/slot.py) already changed the first forced singleton at gate slot 2, coordinate 71, from BF16 word 0xbd31 to 0xbd30. Addressing and arithmetic both remain suspects. [Trial 7](../WP-0105/evidence/trial-7.json) contains no grid timing. Its four timed natural pairs had no common experts.

## What stays identical?

These are **hybrid transport kernels**. Triton selects and copies weights. The [native-width calls](../WP-0105/resident.py) still compute every projection, SiLU and product. For row r of R ∈ {1,2} and original slot j from 0 through 5 let q = 6r + j and e be its gate-selected ID in 0…63. For each gate, up and down matrix W let (N,K) be (896,1280), (896,1280) and (1280,896) respectively. Stage the exact 16-bit word W[e,n,k] at offset

    (q N + n) K + k,    0 ≤ n < N,    0 ≤ k < K.

This covers each address once by quotient and remainder. One input row x feeds both gate and up projections. For native width-one BF16 linear operation L, evaluate g = L(Gₑ,x), u = L(Uₑ,x), h = SiLU(g), p = h ⊙ u and d = L(Dₑ,p), with a BF16 result at every boundary. Preserve the original FP32 slot weighting, reduction, cast back and separate shared expert addition [exactly as specified](../../coordination/WP-0105/plan.md). Equal words and matching call shapes imply equal results only under identical numerical behavior. Alignment or a library path change could defeat that assumption.

## Three ways to supply L

1. **Packed copy.** Replace only index_select. For each projection launch fixed Triton tiles over slots and matrix coordinates. Load from offset (e N + n) K + k in a contiguous bank. Use integer views for both ends, no arithmetic on the payload. Keep one projection's staging space live at once, 13.125 MiB for six slots or 26.25 for twelve. This isolates copy implementation from matrix arithmetic.
2. **Direct copy.** Bind eight ordinary read-only matrix tensor arguments per kernel and launch eight such groups per projection. A program reads its slot ID on device. Only group floor(e/8) writes, selecting argument e mod 8 by a uniform branch within that program. The matrix offset is nK + k. Unique group ownership gives the same output without a packed bank or device-supplied addresses. All 24 launches remain fixed per graph replay. Inspect emitted loads. Speculatively fetching all eight matrices would defeat the traffic model.
3. **Retain matching experts.** Add a private six-entry cache per physical row, layer and graph width to direct copy. Store all three matrices and one expert tag per entry. On device match the row's new distinct IDs to old tags. Keep matches in place. Assign remaining logical slots in order to unused physical slots in order. This gives a bijection because each match claims one unique old slot. Fill misses, then publish new tags in a separate ordered kernel after all writes. Run native projections in physical order on the current input. Invert the mapping for all five stage outputs before weighting or comparison. Retain weights only. The two widths require 39.375 and 78.75 MiB respectively plus metadata and other scratch.

For old tags (5,3,7,8,0,1) and new IDs (9,4,6,2,3,5), the logical-to-physical permutation is (2,3,4,5,1,0). Two experts survive even though no slot agrees. Forgetting the inverse returns expert 5 for slot zero instead of 9. Publishing a tag before its down matrix is ready can silently mix two experts.

## Which choices can reverse?

The recorded packing cost was 1,387.395 microseconds. If direct copy costs an extra 4 microseconds per call versus packed copy, with that one setup saving and everything else equal, direct wins for 173 calls and loses for 1,897. The crossover is 346.85 calls per bank lifetime. Existing resident banks remove that setup credit. The 4 microseconds are hypothetical.

I replayed [short](../WP-0105/evidence/routes-w09.json) and [dense](../WP-0105/evidence/routes-w02.json) predictive routes at layer 1 in generation order, resetting caches per window. Compare each row with its previous occurrence at the same width and row number. Include discards and the first-row stop. Cold entries miss.

| Window and width | Calls | Slot visits | Same slot hits | Hits after permutation |
| --- | ---: | ---: | ---: | ---: |
| Short singleton | 100 | 600 | 14 | 32 |
| Short pair | 73 | 876 | 82 | 190 |
| Dense singleton | 571 | 3,426 | 86 | 208 |
| Dense pair | 1,326 | 15,912 | 683 | 2,067 |

Let H count retained sets over M calls. If each skipped transfer saves c microseconds of exposed work and mapping adds a microseconds per call, retention saves Hc − Ma before differential setup. At illustrative c = 10 and a = 15, dense pairs save 780 microseconds but dense singletons lose 6,485. Sixteen repetitions of one singleton from cold instead give 90 hits and a 660 microsecond win. **Repeating one input could select the wrong cache policy.** Neither replay measures device time or serial routes.

## What would decide it?

Use one isolated layer. Validate original signed IDs, range and per-row uniqueness on device before narrowing. Substitute a distinct safe row on invalidity, reject at the validity fence before use and reset all affected tags. Retain immutable contiguous tensors through the last graph consumer. Serialize replay on its owner stream. Discard graphs and invalidate tags on weight, device or storage changes. Test a moved expert, changed input under unchanged IDs, disjoint rows and an invalid record followed by a valid one.

Compare staged words with nonuniform source coordinates, then require every original stage bit and split replay check, including discards. Stop on any mismatch. Inspect diagnostic graph nodes, allocator peaks and transfer traces against expected copies. A full refill writes 6R × 6,881,280 weight bytes. Check for stack, clone, contiguous conversion, implicit dtype changes and additional device copies. The [old observer](../WP-0105/challenge105.py) constructs a bank unconditionally. Measure direct storage separately after releasing all bank and reference graph owners. Logical counts cannot identify actual memory traffic.

For exact survivors rotate eight paired blocks of identical changing route sequences from empty caches, recording first-use costs separately. Time device inputs through synchronized routed output including validation, scatter and preservation. Require all eight wins and median paired saving above both within-arm ranges against gather and the simpler parent to prefer extra complexity for speed. Otherwise retain gather unless a measured memory constraint favors direct copy. Report each width and window separately. Incomplete controls withhold timing. No integration or device run is released.

[Author checks and pins](../../agent-reports/eld-rd-carbon/WP-0106/001_2026-12-28_research_eld-rd-carbon.md)
