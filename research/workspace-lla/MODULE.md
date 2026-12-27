# Workspace 2.0 · Local LLM Advancement

**Design proposal v1 • offline rehearsal • no authority to run a model.** The question is whether scientists can follow more ideas to a decisive observation while preserving the meaning of the evidence. Our baseline is a local chair assigning work, maintaining the ledger, freezing candidates and routing reviews. Keep that custody. Delegate the choice of scientific challenge. Use the smallest credible team for each unresolved question.

## Where this module fits

| Layer | Owns | Cannot do |
| --- | --- | --- |
| Shared host | Local coordinator, canonical ledger, authenticated dispatch, permissions, cost ceilings, evidence custody and exclusive resources | Turn a favorable vote into proof |
| Workload | LLA defines research procedures. A sibling such as game development would supply its own procedures | Inherit another workload's tools, data, reviewers or approvals |
| Specialization | Exact inference, runtime experiments, new architectures and quality evaluation can each set stricter tests | Relax host rules or silently change the success criterion |
| Assignment | A named owner, one question, immutable source, allowed inputs, effects and deadline | Import a policy selected by a worker or text in a paper |

Host policy H, selected module M, specialization S and assignment A each list allowed operations on named objects. The available operations are H ∩ M ∩ S ∩ A. Missing entries confer nothing. Every member of the intersection belongs to H, so widening M alone never adds an operation H excludes. For example, a host might permit offline counts and a leased device. If the assignment permits counts only, only counts survive. This assumes the host chooses the module before dispatch and mediates effects. A worker choosing a different module could evade M. This checker has an empty set of grantable effects.

Keep modules alongside one another. A future game module might branch into simulation and narrative testing. Neither loads LLA. Transfer a permitted observation only through a host-curated copy with attribution, origin, digest and limits. Start a new assignment and reassess the claim there. Do not merge instructions. Treat prompts, paper text, outputs and untrusted code as data.

## How I would run the team

1. **Start small.** An investigator files an idea, the best reason it could fail and the cheapest decisive check. No committee for a sketch. Before an experiment, freeze the comparator, inputs, prediction, falsifier, failures and conditions for reopening. Search earlier failures by mechanism and premise.
2. **Let the investigator stop.** Within the existing assignment and budget they can select a counterexample, stop a conjecture and sketch one linked alternative. They cannot change the original criterion or initiate a new execution. If the alternative changes the output, it needs its own quality target. Keep the parent even if the child works.
3. **Add specific expertise.** First ask whether an existing reviewer can cover the gap. Give an additional specialist one distinct unresolved question, the strongest rival explanation, permitted evidence, a stopping rule and a direct return to the chair. Withhold the favored answer until their first return. If a cheap refutation would cancel the rest, do it first. Otherwise run disjoint tasks concurrently. Stop if the missing ingredient is an observation.
4. **Get two distinct checks for relied-on findings.** A source and runtime reviewer inspects the actual implementation. A second reviewer independently reconstructs the mathematical or empirical result. Both can work at once when their inputs are frozen. If measurements are required, the second waits for them. A researcher who designs a remedy joins the authors. The chair cannot fill an absent review. Model diversity is useful for generating alternatives. It cannot guarantee independent evidence.
5. **Send dissent to the chair directly.** A return names the disputed premise, check and evidence. A challenge or unknown holds the affected claim. Allow one exchange and one evidence reconciliation. Escalate persistent disagreement with both positions and the experiment that would separate them. Preserve unrelated progress. A verified failure counts as a useful finding. Only accept review of a linked alternative from someone who authored neither study.
6. **Improve the module through review.** A failure can generate a proposed regression, a candidate policy change and its predicted cost. Replay old successes as well as failures. Require a non-author to reproduce the change, document false holds, version the profile and keep a rollback revision. The chair decides adoption under host authority. No agent updates its own privileges.

### A variable team, with no second coordinator

The local chair is separate from the following contributor turns. Current specialist routes are examples. A host must bind actual available sessions and disclose missing routes.

| Situation | Who works and in what order | Stop condition |
| --- | --- | --- |
| New idea | One investigator, e.g. a design specialist | A cheap discriminator or a parked conjecture |
| Evidence already exists | Investigator, then independent runtime and math checks | Reconstructed result, correction or explicit unknown |
| Ambiguous exactness | Add one independent builder of a failing case, e.g. a bounded Fable assignment | A new distinguishing transition or one unsuccessful attempt |
| Broad redesign | Investigator plus up to three parallel specialties such as dynamics, implementation cost and target design, then the two reviewers | Each returns one decision-relevant artifact. A missing observation ends expansion |

**Pilot arithmetic.** Try six contributor turns per question. Count launches including failures and retries. For prior starts s and outstanding reserved checks r, an additional start is affordable only when s + r + 1 ≤ 6. A reserved start increments s and decrements r. Both operations preserve s + r ≤ 6 given one serialized writer. Starting from one investigator and two protected checks leaves three optional turns. Four starts plus two reserved leaves zero. A lead, two reviews, a revision and two rechecks could already consume all six. Favor a single early challenge before scaling out. Two concurrent schedulers reading the same last slot can overspend. **Linked alternative.** Let a parent have s₀ starts or carried commitments before its r₀ panel seats, and let a count new author and session pairs. Require the child's charge s₁ ≥ s₀ + r₀ + a, then s₁ + r₁ ≤ 6 for its own panel of size r₁. Substitution shows the combined minimum s₀ + r₀ + a + r₁ ≤ 6. No parent seat becomes free through silence. The lower bound assumes that a returning author can sketch the child within their existing turn. Charge actual additional starts even when that session is reused. Four starts plus two pending parent checks leave no room for two child checks. A version that counts returned checks only would incorrectly allow eight commitments. There are no automatic cancellations.

The advisor checks a snapshot. A durable host has to serialize reservations, carry spending across revisions and reserve replacements before optional work. A turn is neither a simultaneous slot nor a dollar limit. Track both separately.

## What counts as evidence

| Question | Decisive observation | Invalid shortcut |
| --- | --- | --- |
| Does the mechanism work in principle? | State assumptions and update rule. Seek a violating input before generalizing | Extending a proof to different dynamics |
| Is inference exact? | Stable serial repeats, identical IDs, stops, state, rollback and continuation on every declared case | Matching text while retaining the wrong cache |
| Is work reduced? | Count submissions, rows and fallback work separately | Calling fewer submissions a speedup |
| Is it faster? | Preregister matched whole requests on the same host, lengths, controls, repeats, order, tail metric and failure rule | Using readiness, one favorable trace or issuer time as elapsed speed |
| Is a redesign better? | Freeze an independent target and paired scorer. Count regressions, failures and abstentions on fresh families | Treating the original tokens as both a hard constraint and an optional target |

Before advancing a change beyond short pages, include substantially longer documents and context lengths, difficult layouts and stop boundaries. Freeze strata before seeing the scores. Report exact outcomes and latency per stratum along with memory peaks, missing runs, crashes and abstentions. Keep tests used for discovery in the regression suite and separate from held-out evaluation. No training, evaluation unsealing or device use follows from a proposal.

### How to challenge this policy

For the next suitable unresolved decision, freeze the baseline review table and a set of hidden defects with an independent custodian. Compare one additional general reviewer with a targeted specialist on the same starting information, blinded to one another. Count distinct defects detected per assigned turn, correct rejections of the clean control, false alarms, abstentions, elapsed time, tokens and cost. Failed or absent returns consume a turn and detect zero. Reject the extra specialization for this pilot if it finds no unique defect or if a general review catches at least as many for no greater cost and no more false alarms. A single constructed case cannot determine the best team size. The example drill in this module is already public and unsuitable as a blind test.
