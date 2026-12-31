# Did an arm recover the right identifier on the right line?

A repeated identifier can be read twice on one line and missed elsewhere.
A line-by-line comparison preserves the distinct source occurrences. The
baseline is the selected reference arm a on the same supplied rows. Compare
another arm b on those rows before aggregating across pages. These counts
evaluate parsed ID decisions only. They give no credit for merely proposing
a crop and make no claim about transcription of the surrounding words.

## Input and ownership

[`summarize(rows)` and `paired(rows, a, b)`](score133.py) require a nonempty
list in source order. A row contains exactly `page`, `line`, `target` and
`pred`. Starting at (1,1), advance one line on the current page or advance
one page and restart at line 1. Indices are positive integers. Each target
is three ASCII digits or None. Each prediction dictionary contains the same
nonempty set of string arm names. Its values are three ASCII digits, None
(no return) or `?` (explicit abstention). Leading zeros matter. Invalid
input fails before scoring. Missing predictions require explicit values.
No text normalization, parser, retries, cross-line reassignment or value
deduplication occur.

Every accepted row has a unique source coordinate by the progression rule.
The rule cannot detect omitted trailing pages or lines, invented targets
or a subset renumbered as the whole document. The caller owns completeness,
subset renumbering, grammar, split isolation and repeated-source analysis.

## Counting rule and invariants

For each arm, count every supplied line, page, positive target (`ids`) and
negative target (`negatives`). The following table gives increments in
addition to these denominators.

| Target | Prediction | Increment | Line exact |
| --- | --- | --- | --- |
| ID | same ID | correct | yes |
| ID | different ID | wrong | no |
| ID | None | missed | no |
| ID | ? | missed and abstained | no |
| None | ID | false | no |
| None | None | correct_negative | yes |
| None | ? | abstained | no |

The rows are disjoint and exhaustive. Hence ids = correct + wrong + missed.
Negative abstentions equal negatives − correct_negative − false. Subtract
those from abstained to recover positive abstentions, already included in
missed. Adding all abstentions to the error total would double count some
misses. A denominator of zero makes a corresponding rate undefined. The
API returns integer counts only.

A page is exact iff every line's prediction equals its target. Initialize
`exact_pages` to the last page number and subtract one on the first mismatch
of each failing page. Ordered contiguous rows ensure no page is revisited,
so remembering only the most recent failing page suffices. Pages containing
only negatives are included. Exact pages here concern IDs and absences.

For the set P of true ID row positions, let A and B be the subsets correct
under arms a and b. The four pair counts partition P.

    gained = |B minus A|          lost = |A minus B|
    both   = |A intersect B|      neither = |P minus (A union B)|

Therefore correct(b) − correct(a) = gained − lost by cancellation of the
shared successes. No independence between appearances is assumed. With N
rows and K arms, both APIs validate all NK values. With ordinary dictionary
lookups and bounded key lengths the cost is O(NK) time. The summary stores
O(K) results. The paired calculation takes constant extra space. No device
or fitted state is required.

## Worked checks and limits

The executable's five-page example has six IDs and five negatives. Arm A
gets two IDs right and B gets three. Their pair counts are two gains, one
loss, one shared success and two shared failures. Both get two exact pages.
On page 2 arm A swaps 007 and 008. A multiset of those two returns would
match, but both source lines are wrong. The 007 on page 1 is a separate
success. On that page B abstains on a negative and loses the page despite
getting the ID. This disproves any inference of a page gain from an ID gain.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0133/score133.py`.
The controls enumerate targets None or 007 and two arms each returning
None, ?, 007 or 701. Compare the two APIs to independent set counts over
32 × 32 two-row cases both within and across pages. This checks the finite
alphabet of equality and error categories. It does not evaluate OCR.

For the chair's frozen matched comparison, compare exact IDs over all
positive appearances, false returns over all negatives, abstentions over
all lines and exact pages over all pages. A hypothesis of strictly more
correct IDs requires gained > lost. A rise in false returns or a drop in
exact pages defeats a claim of improvement without those regressions.
Keep these observations distinct from the chair's prespecified selection
decision. The [assignment](../../coordination/WP-0133/assignment.md) is at
`d22fd37a561c78d859f28120102eba9b3a4d30f3`.
