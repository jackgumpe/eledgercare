# Does B gain anything by writing a digit now?

**My first B comparison would require a digit at the original repeat conflict. Keep A as the provisional baseline.** This tests the proposal from [WP-0119 /002](../../agent-reports/eld-math-reviewer/WP-0119/002_2026-12-30_review_eld-math-reviewer.md) without intervening on a later unblocked decision. It can fail decisively offline. Even perfect syntax may already rule out correct placement.

The strongest rival waits after whitespace and reacts only to a restart. It preserves [B’s real success](../WP-0118/findings.md) at positions 864–865, where two spaces led to 883. Requiring a digit changes that path. But on [both newer layouts](../WP-0119/findings.md), newline at 196 led to a new block at 197 with no repeat match. Overriding that structural winner requires a new exception. A compromise allowing only horizontal spaces preserves the older choice but a restart after two spaces remains possible.

## What the extra condition buys

Retain [B’s trigger, masks, complete fragment checks and budget](../WP-0118/policy.md). Only consider a change at the first comma of an actual text box when a barred single space led and the native ordinary winner is provably dead. Keep forced, viable, ambiguous or control winners. Order eligible IDs by descending finite score, smaller ID first on ties. Stop at an unresolved candidate or control. Skip proved impossibilities. Also skip **certified whitespace-only** fragments under the proposed restriction, recording these separately because they are legal.

Require a stable whole addition matching `^\s*\d` at its start and admitting the full positive rectangle certificate through `<FORK>`. Check the contextual token spelling and both length reserves. On missing certification or exhaustion abstain to native. This gives the highest ranked certified immediate digit if every earlier exclusion is justified. Every higher candidate was either impossible or in the excluded spacing class. A fused ` 172,` may pass, whereas `107,5,` fixes right 5 below left 55. A single digit followed by a restart still leaves two block markers for one parsed box.

## A stronger falsifier than rank

For an unterminated top prefix with integer value $v$, appending $k$ decimal digits can produce exactly the integers from $10^k v$ to $10^k(v+1)-1$, since all suffixes including padded zeros are available as text. Intersect each interval with 0–998 and take their union for $k=0,1,2,3$. A positive prefix times 10,000 already exceeds 998. After zero, three suffice for every allowed value. A comma instead fixes one value. This is an optimistic bound before token availability, masks, remaining length or future logits.

Consider synthetic survivors in this order with adequate spelling and budget.

| Piece | Consequence after `<BLOCK>text[55,` |
| --- | --- |
| ` (` | Dead |
| newline | B accepts spacing |
| `107,5,` | Dead despite the digit |
| Persian `۶` | Immediate rule accepts six |
| ` 172,` | Already outranked |

Six can reach 6, 60–69 or 600–699. None lands within 8 points of either printed top, 212.4 or 392.4 points, using $y(t)=1224t/999$ rounded to three decimals for grid value $t$. Fullwidth `１０` also misses both. Conversely `0` consumes a digit while leaving all 999 values possible. Use the bands **after** selection for diagnosis only. Disjointness proves failure of that box under any faithful completion. Overlap proves no recovery.

## An incomplete scalar can already be impossible here

Use the [byte test](../WP-0119/bytes.md) first. Assume exact ordinary bytes, a verified closed boundary and untransformed UTF-8. For a repairable partial scalar at the end of a token, split off its nonempty incomplete bytes $u$. Use this refinement only if the preceding decoded addition matches `\s*\d*` and numeric conversion has room. Otherwise retain uncertainty.

Enumerate every non-ASCII Unicode scalar. Index each proper nonempty prefix of its encoding by possible whitespace or decimal values 0–9 under the reader. UTF-8 fixes the pending width, so every repair must finish one indexed scalar before any other text.

- Before digits, the next character must be whitespace or decimal. Hex `C3` has neither. `C2` can yield nonbreaking space. Even `F0 9F` can begin a segmented digit.
- After digits of value $v$, the next character can only be decimal or ASCII comma. A pending multibyte scalar cannot yield comma. Some indexed digit $d$ must satisfy $10v+d\le998$. Thus `100` plus hex `D9` is dead, while `99` plus `EF BC` admits fullwidth eight.

An empty intersection proves impossibility. Otherwise the character can be followed by a legal tail, using top 1 if absent and right and bottom 999. Keep this **unknown** for token choice. No available tokenization or budget follows. Missing bytes, replacement glyphs alone, an open boundary and uncertain structural identity give no exclusion.

## Decision and cost

Count certified choices and abstentions on each pair separately at 196 and on actual B histories at 197. Never join the two vectors. Fail the immediate proposal on this pair for either abstention, unreachable placement or disruption of viable A controls. A delayed response needs explicit authority at the structural winner. Measure ranks, score gaps, decoded bytes and time. B retains its vocabulary sort and may inspect many more candidates. The scalar table needs one Unicode scan per version. Each stored prefix has at most eleven tags. A partial fragment adds one lookup after decoding. Neither test requires extra model calls.

Before preferring any successor to A, fresh independent histories would need to retain the earlier register, both valid layouts, all ordered occurrences, placements and normal stops without new loops. Count each rejected or missing page as lost. These are future acceptance criteria. No inference is authorized here.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0120/progress120.py`. The [constructed controls](progress120.py) use Python 3.12, Unicode 15.0 and the reader, completion and byte routines at `411725508bacac3a407bc06f890e4edad21159fe`. The chair owns all archived ranking measurements.
