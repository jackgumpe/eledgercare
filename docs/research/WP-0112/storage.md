# Can changing expert numbers save memory without moving the experts?

[Eleven](../WP-0111/findings.md) stacked 2,112 original BF16 matrices into 33 additional contiguous banks. Each matrix occupies $M=2(896)(1280)=35$ units of 64 KiB. Each bank holds 64 matrices, or 140 MiB. All eleven layers therefore duplicate 4,620 MiB. The largest Torch reservation reached 11,824 MiB against a 12,288 MiB limit. That 464 MiB margin differs from free device memory. Reclaiming payload need not reduce reservation by the same amount.

**On a fresh load, make each bank the original storage.** Let native expert e read slice e as its contiguous parameter. Populate each word once from the unchanged checkpoint before any graphs, hooks or outside references acquire addresses. Verify all native views, shared ownership, serialization and prefill. An existing worker with pinned parameter addresses cannot simply switch. Keeping the old allocations alive during replacement can reproduce the whole peak.

## If the original addresses must stay fixed

If rebuilding the original storage would displace a live reader, I favor testing whether we can **solve a matching problem before copying any weights**. This requires permission and allocator support to map an existing physical page read-only at a second virtual address. An ordinary tensor pointer provides no such guarantee. If a live allocation lacks independently mappable backing, give its pages zero credit.

Reserve a contiguous virtual bank per projection. Let G be the mapping granularity in bytes, B the aligned bank base, and $a_{pe}$ the original start of expert e for projection p. All indices start at zero. For a proposed physical position j, a byte at offset u can share its page with the original only if

$$
(a_{pe}+u)\bmod G=(B+jM+u)\bmod G.
$$

The u cancels. When residues match, count as $c_p(e,j)$ all mappable whole pages inside that matrix. Otherwise give zero. Copy every remaining destination page, including pages straddling matrices, into private backing. For one common expert permutation choose

$$
f=\arg\max_{\text{bijections }g}\sum_{e=0}^{63}\sum_{p\in\{gate,up,down\}}c_p(e,g(e)).
$$

This is a 64-by-64 maximum-weight assignment. Every credited destination page belongs to exactly one matrix. Under independently available mappings those credits add without conflict, so the assignment minimizes private pages for this policy. Three independent assignments can improve it at the cost of supplying separate IDs. The table contains expert numbers only.

Map original signed IDs only after the existing validity calculation and safe clamp. Keep original slots, routing weights and native prefill. Feed $f(e)$ to each custom projection at the same slot. A bijection fills every position once. Each whole page aliases exactly its source bytes and each private page copies the remaining bytes. Thus every matrix word at every coordinate is unchanged. Keep [the same arithmetic](../../coordination/WP-0111/plan.md), including down's separate per-slot product. Validate the permutation and every word before capture. Hold the source, backing, tables and addresses immutable until the last consumer fences and graphs retire. Replacing a backing allocation invalidates the plan even at the same address.

## A layout that reverses the choice

Take hypothetical 128 KiB pages. Each matrix spans 17½ pages and contains 17 whole pages at either half-page phase. Suppose each source starts at phase $\lfloor e/2\rfloor\bmod2$ in half-page units. Destination phase is $j\bmod2$. In each group of four the two patterns are 0011 and 0101. Identity matches only half, even if the bank shifts by half a page. Swapping the two low bits sends 0,1,2,3 to 0,2,1,3 and matches all 64.

With all interior pages available that leaves $1120-64(17)=32$ private pages, or 4 MiB per bank and **132 MiB across all layers**. Identity leaves 72 MiB per bank. Reverse the premise to alternating source phases and identity wins.

Now let only down alternate. Half the experts have conflicting demands. At most $32(3)+32(2)=160$ matrix placements per layer can match one shared permutation. The swap attains it. Private storage becomes $4+4+72=80$ MiB per layer, or **880 MiB**. Independent maps restore 132 MiB overall. Feeding down the gate map after packing it independently silently selects the wrong weights for expert 1.

Granularity can defeat the idea. At 2 MiB, starts cycle through all 32 residues in 64 KiB units because 35 and 32 are coprime. Only residues 0, 29, 30 and 31 fit a complete page inside 35 units. At most eight pages per bank qualify, leaving at least **4,092 MiB** private overall. Here I favor fresh views if reloading is possible. Include load costs separately for cold workers.

## What would change my mind?

The longer synthetic register comes first. After its clocks stop, retain a joint histogram of the three native address residues by layer, without raw addresses. Then establish actual mapping rights. Zero eligible pages ends this branch. Compare the assignment with identity before building anything.

[Recorded packing and validation](../../coordination/WP-0111/summary.json) took 92.66 and 95.73 ms over 67,155 routed calls per document. Even deleting that entire interval funds just 1.38 and 1.43 µs per call if nothing else changes. [Position reuse](../WP-0103/findings.md) still lost all four dense requests to serial. Avoid inferring document speed from fewer copies.

In a later authorized comparison require exact stages, invalid recovery and document bytes. Measure mirrored complete passes against Eleven including mapping, replay, synchronization, fallback and teardown. Count any failed setup or mismatch as failed qualification. Preserve a stock fallback without requiring another full bank. Charge a full restart if a graph owner changes. Accept a speed claim only if both passes win and mean seconds saved exceed the larger repeat spread. Track physical peak alongside allocator reservation. If another concurrent reader consumes the savings or private mappings merely escape allocator accounting, the capacity claim fails.

[Checks and source pins](../../agent-reports/eld-rd-carbon/WP-0112/001_2026-12-29_research_eld-rd-carbon.md)
