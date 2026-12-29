# A · Restore the space only on proof of a dead end

**I would trial A first, B second and C third.** On page 186 A restores the page-only winner. It needs no search down the rankings for a replacement. B has the strongest objection. Keeping the ban may preserve a correct coordinate one step later.

## Opening rule

Start with the [native guards](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L623). At decision \(j\), \(x\) is the generated ID history, indexed from zero within the three-page window. Slices exclude their right endpoint. Repetition excludes

\[
D(x)=\{x_i\mid\max(0,j-1024)+34\le i<j,\quad x_{i-34:i}=x_{j-34:j}\}.
\]

Let \(a\) win under the page rule alone and \(b\) under both rules. Compare identical finite scores and one page state. Lower IDs win ties. Preserve native unless all three conditions hold.

1. The verified parser is immediately after a comma in a `<BLOCK>text[` box, before padding. No earlier error, ambiguous decoding, control winner or mandatory page or stop action.
2. \(a\in D(x)\) appends exactly one ASCII space. Appending the **entire** stable fragment of \(b\) makes strict box completion impossible. Require a known tokenized suffix starting with \(a\) that can finish this header within remaining page and generation limits.
3. No rescue has used this exact 34-ID suffix in this window. Keep the set across pages.

Remove only \(a\) from \(D(x)\) for this call and remember the suffix. The eligible set now contains its page-only winner, so the same greedy order selects \(a\). This intentionally repeats a 35-gram. It guarantees a locally completable header prefix only. Log abstentions and preserve hard stops and strict failure accounting.

I accept [WP-0116 /002’s criticism](../../coordination/WP-0116/verification.md) of my earlier first-character test. Check all [delimiters and decimal fields](../WP-0015/astra/formats.py#L66) with positive width and height on 0–999. After `[56,`, bare `107`, fused ` 107,` and newline remain viable. Constructed `107,,` and `999` are dead. A top of 999 leaves no larger bottom. For an unfinished decimal value \(v\), appending \(k\) digits permits \([10^kv,10^kv+10^k-1]\). Check intersection with the legal range before declaring failure. A right edge starting with 5 could still become 57. Abstain on uncertain bytes, rewriting or crossing into another field type.

At a conflict budget one extra vocabulary scan plus contextual fragment checks. For a conservative length witness, retain earlier token-aligned text-box suffixes starting at the same field and check them in order until one fits. This costs at most a scan of prior header bytes with stable pieces. Abstain if none qualifies. Parser state and a set of 34-ID keys suffice beyond this history. Each rescued key has a distinct earlier occurrence, so \(T\) emitted IDs permit at most \(\lfloor\max(0,T-34)/2\rfloor\) rescues. Disjoint keys consume distinct pairs of endpoints. Changing keys still allow invented rows.

## Cross-examination

[At 1995](../WP-0116/findings.md), a genuine repeat of Order 701 across pages 185–186 barred space 223. A selects it at 45.25. Native selected impossible comma 14 at 17.375. The ten earlier IDs [1073,1083) spell ` 147, 635, 180]<FORK>`. They fit the 20,000 page and 24,000 generation limits. After A, the next ban covers 964 and none blocks the rest of this witness. This is an existence check. No future score is known. The [earlier three exceptions](../WP-0115/findings.md) recovered their targets but left this new failure.

**B, eld-decoder-systems.** Keeping every ban gives viable newline 201 at 14.875. My challenge is that newline removes the [next exclusion](../../coordination/WP-0116/next_mask.txt) on old footer top 964. Suppose 964 beats 107 next on both paths. Complete the corresponding boxes at bottoms 981 and 140, then emit a row at top 149. Both boxes are positive. Only B goes backward.

**C, eld-decoder-discovery.** Requiring a positive digit start provides progress. Suppose legal fused ` 107,` outranks C’s best qualifying fragment `7`. No decimal extension of 7 recovers 107. A first row at top zero also defeats a positive-only filter.

**Both attacks on A succeed.** Reverse my example. Aligned pages really need 107 again. The earlier space preceded the sole affordable encoding of 107. A bars it and a feasible 108 wins. B retains 107 after newline. C can choose it immediately if it leads eligible numbers. We can compute the conditional ban, and with certified encodings detect loss of the last affordable spelling. We cannot observe correctness or later scores. This toy isolates that reversal using constructed histories and next scores.

```python
def banned(x):
    return {x[i] for i in range(max(0,len(x)-1024)+34,len(x))
            if x[i-34:i] == x[-34:]}

def win(scores, deny):
    return min(scores.keys()-deny, key=lambda t: (-scores[t], t))

space, newline, comma = 223, 201, 14
context = list(range(1000,1034))
for old in (964,107):
    # Here numbers also serve as symbolic IDs. The page mask is inactive.
    x = context + [space,old,8888] + context
    scores = {space:45.25, comma:17.375, newline:14.875, 107:10}
    assert banned(x) == {space}
    assert win(scores, banned(x)) == comma
    assert win(scores, banned(x)-{space}) == space
    assert win(scores, banned(x)|{comma}) == newline
    later = {old:3, 107 if old==964 else 108:2}
    pair = [win(later, banned(x+[t])) for t in (space,newline)]
    assert pair == ([107,964] if old==964 else [108,107])
    print(old, pair)
```

## Decision test

The moderator’s [ranked fragments](https://github.com/jackgumpe/eledgercare/blob/6e75bc86a7e9ac0f668f4e834bf3aafb36ec8c59/docs/coordination/WP-0117/fragments.json) put viable padding first at ranks 10, 6, 2 and 2 on pages 67, 124, 184 and 186. A two-survivor cap misses two. C finds no number in the top 128. The moderator reports original digit ranks 120727, 105608, 122083 and 17444. C’s Unicode revision admits Persian `۶` and fullwidth `１０`. Both parse as decimal digits. Neither establishes that the right coordinate begins that way. Padding and digits can both fail to complete.

First check viable native choices, fused errors, uncertainty, budgets and payload loops offline. Then, only if separately authorized, compare native and all three rules at the same history through 1994 plus a fresh aligned-row challenge. Count failures and abstentions. Require normal stops, all three strict pages, 138 ordered lines, 66 order occurrences including both duplicate pairs, increasing positive boxes and no extras or loops. Record edge shifts and heading changes. Prefer B if it alone recovers the window or preserves aligned truth lost by A without a matched loss. Ties require fresh repeat and loop evidence.

Frozen sources and measurements at `b07af49989398aa9e8e96917426084cb8af93870`. Full-vocabulary results are attributed to the moderator. No alternative continuation was measured.
