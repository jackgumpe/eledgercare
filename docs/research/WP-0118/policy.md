# When a repeated space precedes a box coordinate

Can a one-call space exception preserve the order and placement of real repeats? The alternative keeps the ban and chooses the best legal survivor. Run both from their own prompt histories. The [earlier comparison](../WP-0117/findings.md) explains why running B after A’s choice on page 184 would change the question.

## Interface

Call `policy118.decide(arm, ids, scores, piece, used)` at each repeat match and on the call following an intervention. Supply the generated ID list before the decision, all 129,280 finite raw scores and a callback giving the complete stable append for an ID or `None` on uncertainty. Supply literal structural markers and ensure the known token fragments compose at this boundary. Verify the returned completion by decoding the entire concatenation independently. An inconsistent append invalidates the record.

Use an empty mutable set per request, retained across page markers. Only A mutates it, on intervention. Result fields are JSON-ready.

| Field | Meaning |
|---|---|
| `free`, `native`, `choice` | Winning IDs with page rule alone, both native guards and assigned policy |
| `blocked` | Sorted repeat exclusions before page filtering or any exception |
| `reason`, `rank` | Decision and one-based post-guard rank, null rank for A restoration |
| `witness` | IDs **after** the selected ID through `<FORK>`, empty if already complete, null on unchanged decisions |
| `budget` | Before this decision, `page_left` and `total_left` count ID slots and `reserve` counts global slots set aside after the header |

## Decision

For generated history \(x\) of length \(j\) in IDs, [native repetition prevention](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L623) blocks

\[
D=\{x_i\mid\max(0,j-1024)+34\le i<j,\;x_{i-34:i}=x_{j-34:j}\}.
\]

Indices start at zero. Slices exclude their right endpoint. Count actual page IDs 128827. The page set \(P\) excludes EOS 1 before three pages, forces EOS above three, and at 20,000 IDs on the current page forces a page marker if another is required or EOS otherwise. For eligible set \(U\), \(g(U)\) is the highest-scoring ID with lower IDs winning ties. Write \(S=P\setminus D\), \(a=g(P)\), \(b=g(S)\). Empty support or corrupt scores invalidate the decision.

S always keeps \(b\). A and B also keep it unless the latest actual block on this page ends immediately after the **first** comma in a text box, its left coordinate is 0–998, \(a\in D\) appends exactly one ASCII space and the entire stable append of \(b\) makes completion impossible. The opening check covers the current block only. Unknown earlier titles do not disable it. Never override forced transitions, control winners or uncertain decisions.

- A chooses \(g(S\cup\{a\})=a\). None of the other eligible IDs outranks it. Record the exact 34-ID key and decline a second exception for that key.
- B visits \(S\) in score order and decodes lazily. Skip only proved dead ends. Select the first certified survivor. Every preceding ID was impossible, proving maximality under the original guards. Unresolved candidates, including uncertain crossings into payload, cause abstention. No rank cap applies. Every accepted nonempty addition advances past the unpadded first comma, limiting B to one intervention per header.

## Completion certificate

Apply the [strict syntax](../WP-0015/astra/formats.py#L66) and [box bounds](../WP-0086/headings.py#L27-L40). Optional whitespace precedes Unicode decimal fields. For left \(l\), top \(t\), right \(r\) and bottom \(d\), require \(0\le l<r\le999\) and \(0\le t<d\le999\). A delimiter fixes the value. For an unfinished decimal prefix \(v\), appending \(k\) digits permits \([10^kv,10^k(v+1)-1]\). Intersect the field bounds for \(k=0,1,2,3\). More digits cannot help a positive prefix, and three suffice after zero. Thus at left 56, `107,5` can still reach right 59, while `107,5,` and `107,,` are dead.

The canonical completion uses 1 for a missing top and 999 for missing right or bottom. A shortest spelling of that tail is sought in a small verified set of digit, delimiter and fork pieces. It may miss a shorter spelling or another valid tail. Missing certification retains native. For example, space or newline alone leaves `1,999,999]<FORK>`, seven IDs with the pinned pieces. Reserve one current payload ID and final EOS, plus 14 slots for each remaining page (marker, compact twelve-ID box and payload). Require the choice, tail and current payload to fit the page. Require the choice, tail and global reserve to fit the smaller of 24,000 new IDs and 131,072 total positions less the 827-ID prompt. These are length and syntax checks only. No future logits or masks are assumed. Never supply the certificate to generation.

## Boundary and measurement

At the saved page 186 decision, space beats comma by 27.875 logit units. A restores it. B selects newline at rank two. At page 67 the first verified survivor was rank ten. A’s next ban can suppress either a stale footer top or the **correct** aligned top. Neither arm certifies placement. Retain all failures, abstentions and nontriggers. Compare exact ordered text, repeated occurrences, accepted geometry, layout against the reference, new loops and normal stops on every assigned window.

The selector scans scores and history, including up to 990 earlier contexts. B additionally sorts eligible IDs before decoding them, costing \(O(V\log V)\) comparisons for \(V\) score slots. Fragment checks and caller-side decoding are extra. No timing estimate follows. Source and [prior ranking evidence](../../coordination/WP-0117/exhibits.txt) are pinned by `d692abcc805d4d80c638c05a3ff4e017f0832bf1`.
