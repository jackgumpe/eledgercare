# What a faithful two-row verifier must demonstrate

[Opus /004](../../agent-reports/eld-owner-probe/WP-0097/004_2026-12-27_review_eld-owner-probe.md) found three weaknesses in the initial proposal at `1c397b5a5c4b539e00f45feec5fe387a015228ee`. We accept the corrections below. They supersede the order of tests and sufficiency of the examples in [the implementation memo](verifier/README.md), [controls](controls.md) and [discussion](discussion.md). Keep the [same decision function, prefix proof, sweep counterexample and cost inequality](README.md) and [same frozen counts](proposals/results.txt). This is a research protocol, with no changed model in use.

## Reproduce the prefix, then test both directions of a page transition

For w09 let t count emitted IDs through the last token about to enter the forward pass. Recreate state independently for a repeated control and each trial, using **only the original 827 prompt IDs for prefill**. Decode the first t−1 emitted IDs one at a time. Verify no later prefill entry. Before t=69 the main and router caches in every layer must both have 827+68=895 positions. After one input, both lengths must be 896. Only a matching, nonterminal first guess permits committing the second row and both lengths 897. A miss retains 896, emits the target correction once and must consume that correction on resumption. Validate all the tensor and callback comparisons specified in the memo. An unstable repeated control withholds inference.

| Required t | Input IDs including tentative ID | Decisions if valid | What a wrong implementation can miss |
| ---: | --- | --- | --- |
| 69 | 40673, 201 | 201, PAGE | Width changes at position 896. Both rows can use page 1, so this alone misses stale masks |
| 69 | 40673, PAGE | 201 only | Drop the speculative marker, restore state and follow the serial continuation |
| 70 | 201, PAGE | PAGE, 128828 | Marker second. Blocks 0–8 then 8–17. Require two row-specific states |
| 71 | PAGE, 128828 | 128828, 10212 | Marker first. Advancing only from the last input would miss the switch |
| 141 | 201, PAGE | PAGE, 128828 | Third marker changes permission to stop |
| 209 | 11120, 64839 | 64839, EOS | Stop without an extra append or forward |
| 210 | 64839, any text | EOS only | First-row stop discards all tentative state |

PAGE is 128827 and EOS is 1. [The saved IDs](../WP-0092/evidence/output-25.json) and [boundary check](verifier/check.py) locate these examples. Test both budget limits and repeated 35-ID sequences as additional constructed cases including positive masks, expiry, collisions with forced page choices and request resets. A shared page mask, last-input-only page update or key/value crop alone cannot satisfy these obligations. All are necessary checks. A finite pass never proves all inputs equivalent.

## A call saved can add work

For D serial decode decisions, B attempts, H useful first hits and S singleton fallback decisions, D=S+B+H. The proposed implementation evaluates S+2B=D+(B−H) rows. Here it evaluates 2,032+4,890=6,922 rows for 6,105 decisions, **13.38% more rows** despite fewer calls. Each miss adds one row. A 1.666 cost ratio is a rounded threshold. Use the exact inequality with measured overhead and costs. Excluding the dense window, 1+647/1,119 ≈ 1.578 is the corresponding zero-overhead threshold under equal serial costs. Compare one-ID lookup with the two-follower rule and repeat the study on unseen families before choosing a drafter. The repeat-last control and a single favorable hit are weak selection criteria.

## Keep the next scheduling study diagnostic

An optimized local index is already cheap. The [CPU comparison](../WP-0086/findings.md) puts the dense rolling index at 3.78 ms, compared with 935.40 ms for the original scan. A separate end-to-end timing campaign would struggle to distinguish the small remaining opportunity.

Use an instrumented block per window with a rolling control and all three matched placements I, C and H. Include the native guard as reference. For durations from the **same block**, I−H=(C−H)−(C−I). The first term measures how much elapsed time changed with early dispatch. The second is the measured premium at late dispatch. One observation in each arm cannot isolate a causal effect, remove order bias or establish a speed ranking. Ask first whether replies finish before their guard, whether communication erases the head start and whether exact behavior survives. Distinguish CPU readiness while the model is in flight from simultaneous execution of CPU work and device kernels. Require a separate matched repeated design for performance.

Opus would put the verifier ahead of a helper speed campaign. The chair retains the one live capability diagnostic requested by Jack, then the corrected verifier test. Do not start a speed campaign on the strength of this register.
