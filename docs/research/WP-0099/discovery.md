# When should a failed shortcut become a redesign?

Can a local model researcher abandon an exact optimization and still pursue the idea? A single pass or fail for the whole idea loses information. The [Linux helper](../WP-0098/findings.md) was ready at 3,088 of 3,088 decisions after prefill. One request per arm per window left speed unresolved. Preserve those two answers separately. The [verifier amendment](../WP-0097/amendment.md) adds a third question. Can a wrong guess leave the next decision intact?

## My requests, in order

1. Let one Local LLM Advancement (LLA) investigator **stop a conjecture and open one linked alternative** within a fixed offline budget. Start with three lines. What might work? Why might it fail? What is the cheapest observation that would change your mind? A sketch can stay untested. Require a prediction before spending the budget.
2. If two explanations survive, ask one frontier researcher for a case where their predictions differ. Give them the question and permitted evidence before revealing the favored answer. Stop after one attempt. Skip this request if the case is already known. A designer of the remedy joins its authors.
3. Reserve independent reconstruction for a claim someone wants to rely on. The local coordinator keeps scope, resource release, official records and adoption. The investigator cannot move a success criterion, disclose protected inputs or approve their own result. An adjacent module can import an attributed, permitted finding with its limits. It applies its own acceptance rules.

## A switch that appears twice

A toy reader starts in bank \(b=0\). A switch `T` sets \(b'=1-b\) with no output. A query `?` prints \(b\) and leaves it unchanged. The exact contract compares output and committed bank after every input.

**Exact shortcut.** Guess a switch after the first query and update the bank early. On a miss discard only the guessed output. If the tentative bank survives, the first query still printed 0, yet `??` prints 01 instead of 00. Reject the shortcut. Keeping the tentative bank separate suffices here. Start equal, commit the ordinary transition once on a hit, and on a miss apply the actual transition once to the unchanged bank. Each case restores equality of output and bank by induction. Real model state includes much more than one bit.

**Changed outputs.** Open a child question with a new target. Could a repeated switch be noise? Merge each run of switches into one. Freeze two synthetic events with identical input `TT?`. Two real switches require 0. One real switch recorded twice requires 1. Require more correct events than the original and no new errors, counting any failure or abstention as wrong on its event. The original and merger each score 1/2, with one gain and one loss. Any deterministic reader restricted to these bytes returns the same answer twice, so at most one answer can be correct. Park the merger. A reliable observation of whether the second switch was real changes the premise.

```python
def read(stream, bank=0, merge=False):
    output = ""
    for i, token in enumerate(stream):
        if token == "T":
            if not (merge and i and stream[i-1] == "T"):
                bank = 1 - bank
        else:
            assert token == "?"
            output += str(bank)
    return output, bank

first, saved = read("?")
_, tentative = read("T", saved)
assert first + read("?", tentative)[0] == "01"
second, recovered = read("?", saved)
assert (first + second, recovered) == read("??") == ("00", 0)
truth = ("0", "1")
scores = [[read("TT?", merge=m)[0] == y for y in truth] for m in (False, True)]
assert scores == [[True, False], [False, True]]
print("rollback and both changed-output cases checked")
```

## What the next investigator should find

Search by mechanism and failed assumption before repeating work. Append each claim with parent, author, comparator, input and source revisions, outcome, smallest witness, dissent and reopening condition. Distinguish a counterexample from an inconclusive test or a missing run. Keep the original verdict when a child changes the question. Exposed cases become regressions. A quality claim needs an independently checked target, fresh cases, a frozen scoring rule and a separate decision. An exact pass on a finite sample covers only that sample. Neither route establishes speed.

**Cheapest challenge.** Try one delegated decision on paper. Give an investigator the failed rollback example, the merger proposal and the two labeled streams. Withhold the merger analysis. Let them decide whether to pursue the merger with no new data. Have a fresh reader recover the original failure, the redesign's new error and the missing observation from the returned record. If any is lost or the failed exact claim becomes a success, suspend the delegation and fix the record. The cost advantage remains unknown.

Sources are pinned at eLedgerCare `1b0b9a8ec4b6bd464e0fab89e709b15983b621ac`. This is a sandbox proposal. The Linux reference and live permissions stay unchanged.
