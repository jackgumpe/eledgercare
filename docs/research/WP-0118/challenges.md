# Can either rule change a valid choice?

The independent [CPU probes](challenge118.py) call the public selector once per arm on each fixed input. The baseline S applies the page and repetition rules. A may restore one blocked space per key. B may choose the highest certified legal survivor. Neither rule may infer the next coordinate from a reference row. The [prior argument](../WP-0117/findings.md#what-is-actually-guaranteed) supplies the trigger and the [assignment](../../coordination/WP-0118/assignment.md) binds its scope.

## Five saved score vectors and one output control

[The archived reader](../WP-0117/ranks.py) checks each raw vector, prefix and prior masks. The suite passes the finite **before** vector and a stable fragment lookup to the selector. The expected IDs below are fixed from the [earlier exhibits](../../coordination/WP-0117/exhibits.txt). Ranks start at one after both guards. Positions index generated IDs from zero.

| Page | Position | S | A | B | B rank | Next exclusion after A |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 4 | 236 | 17508 | 17508 | 17508 | 1 | None |
| 67 | 447 | 14 | 223 | 201 | 10 | 434 |
| 124 | 656 | 59799 | 223 | 262 | 6 | 638 |
| 184 | 864 | 59799 | 223 | 262 | 2 | 842 |
| 186 | 1995 | 14 | 223 | 201 | 2 | 964 |

The last column gives the excluded **text**. B has no next exclusion at these four conflicts. Space is 223, newline 201 and two spaces 262. At position 864, 262 differs from the recorded exception 223. B cannot reach that same recorded prefix at 1995. Its answer there tests a conditional decision only. At page 69 position 1996 the saved output chose 107 with 964 excluded. We test both possible leaders among those two tokens with invented scores. Both must leave 107 in place. No page 69 score vector is inferred.

## Adversarial controls

- The original [strict expression](../WP-0015/astra/formats.py#L66) accepts a completed witness for each viable synthetic append, including zero, Unicode decimal digits and fused delimiters. At left 56 an open right prefix 56 can grow to 560. Closing it with a comma makes the width zero. Top 999 leaves no larger bottom. A double comma in place of a number and a closed bottom equal to top also cannot be repaired by later tokens.
- Among tied logits smaller IDs win. A constructed 130 impossible fragments before newline tests a deep B search. One unknown above a legal survivor requires B to retain S. An unknown below that survivor does not invalidate the proof. Unknown native text prevents both interventions.
- Repetition spans pages. At generated length \(j\) an earlier follower at \(i\) matches only if its preceding 34 IDs agree and \(i-34\ge j-1024\), giving the inclusive gap 990. Padding between occurrences tests gaps 990 and 991. A spent key stays spent. Later commas, titles and repeated payload must stay native.
- Guard controls cover EOS before and on the final page, an extra marker, page lengths 19,999 and 20,000, and one remaining generation or page slot. An intentionally unreachable prefix containing an earlier EOS forces a simultaneous EOS requirement and ban. It must raise a support error. Long padding and synthetic fused slots test the interface without claiming those sequences were sampled.

## A placement counterexample

After the page 186 prefix, supply identical hypothetical next scores favoring 964 over 107 after either separator. Restoring space repeats the old match shifted by one ID, so A excludes 964 and selects 107. Newline breaks that match, so B selects 964. The strict reader admits both constructed spans 107–140 and 964–981 at horizontal coordinates 56–624. If the reference top repeats 964, A shifts it by 857. If the correct top changed to 107, B is stale by 857. The reference never enters the decision. These are constructed boxes in reader units, with no claim about later tokens or recovery rates.

Run from the checkout root after integration.

```bash
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0118/challenge118.py
```

Before integration, append `--policy "$HOME/eLedgerCare-Speed/WP-0118/edge/policy118.py"` for the chair's exact archived source. Check the printed digest against the bound revision. Every call checks the selected ID, guards, input preservation and key history, or the expected error. A discrepancy defeats that local claim. Even complete agreement leaves actual placement open. Compare independent paths from the start, including both new layouts and all failures and abstentions.
