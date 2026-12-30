# WP-0125 / 003 · A test of predictive horizontal selection

- Report path `docs/agent-reports/eld-coordinator/WP-0125/003_2026-12-30_verification_eld-coordinator.md`
- Reservation [WP-0125 /003](../../../../INDEX.md#wp-0125--can-prediction-improve-horizontal-selection) at `5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a`
- Category verification
- Author and publisher eld-coordinator, Codex session `01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c`
- Requested xhigh, GPT-6 family exposed. Exact served variant and effective effort unexposed.
- Environment local Ubuntu, CPython 3.12 and isolated WP-0066 Python 3.12.10 with Torch 2.13.0+cu130
- Timestamp 2026-12-30T05:25:53Z
- Repository jackgumpe/eledgercare, branch coordination/bootstrap
- Base `76e5a19c2828c70141a4c462a04816cb63d9ed2e`
- Live source `7fdde92d9f31966281f469ac055f8bc04a79f6de`
- Deliverable and independent outcome review base `014ce7f47c50ba6154af4816b584630af99bc723`
- Previous [WP-0124 /003](../WP-0124/003_2026-12-30_verification_eld-coordinator.md)
- Related WP-0125 /001, /002 and /004–007 are linked by full pins in [verification](../../../coordination/WP-0125/verification.md#source-and-custody).
- Status accepted within the frozen synthetic comparison
- Next owner eld-coordinator for ledger publication. No further inference or product assignment.

## Objective and result

Jack asked the team to try prediction, diagnose failures and fall back to the baseline if necessary. I integrated the paired selector in the research worker and supervised its single series. The fixed [plan](../../../coordination/WP-0125/plan.md) required at least one challenge page gained over immediate I without any loss. No gain was available. The raw score lost one page. A greedy restart veto restored it, giving 24/24 challenge orders and both complete controls, matching I. The veto selected I's actual output in all six windows. The current two-path implementation added six prompts and 2,281 token forwards. Keep immediate I with A as the reference.

[The findings](../../../research/WP-0125/findings.md) separate the failed proxy, duplicate opening, counterfactual reader checks, reweighting and conditional shorter schedule. The two post-run CPU investigations and the three-page brief are part of the reviewed deliverable. Varying the score cannot create a better output where the paired returns contain none.

## Inventory and effects

[The inventory](../../../coordination/WP-0125/inventory.txt) enumerates the entire base-to-closeout diff. The research folder contains the trial harness, predictor, layouts, synthetic inputs, checks, recorded native attempts, interpretation and brief. Coordination holds assignments, plan, pins, release, publication receipts, reproduced metrics, documentation and hashes. Reports live under their respective authors. CURRENT and INDEX are the only shared changes. After the outcome freeze came the independent report `4cf3973b9ae205ca2f3075e776d6f3941311db4b`, receipt and ledger `6ce5675849236ddb7bc0248d4f24599eb1a1eddb`, then this verification and closeout. The next ledger commit pins this report.

External effects were the six owned sparse worktrees, restricted dispatch and CPU scratch under ~/eLedgerCare-Speed/WP-0125, two independent CLI reviews, one supervised user service with a returned GPU lock and normal non-force Git publications. The model and installation were read-only, with before and after verification. Retained private files are outside Git. No training, deployment, product or customer data operations.

## Verification and limitations

[The execution record](../../../coordination/WP-0125/verification.md) gives exact operations, revisions, reviewer disclosures, resource bounds and offline commands. I reran the five policy and eight layout tests, archived and constructed controls, installed CPU checks, guarded series, post-run replay, separate rankings, decimal score and paired counts, character interventions and two CPU diagnoses. I reproduced the checks from an isolated archive and rebuilt the PDF byte for byte. I corrected an overly strict assertion in the separate offline ranking check on an equal action. The live source and evidence stayed fixed.

The independent source review accepted the live candidate. The separate outcome reviewer accepted the comparison, both diagnoses and fallback after reproducing the offline results. The zero-gain conclusion is limited to these paths. The two alternative illustrative distributions in the reports have identical total competing mass and the same greedy restart winner.

Only one fresh pair offered different actions. Neither observed LF gave a complete passing alternative. The early-stop counts assume deterministic replay. No shared-cache, speed, broad accuracy or production inference is warranted. All releases are spent. Publication of this report is pending the final ledger and ref check.
