# Verifying the native newline and horizontal retry study

[Question and evidence](../../research/WP-0123/findings.md) · [Comparison plan](plan.md) · [Narrow replay](cross.txt) · [Pairing](claims.txt)

## Exact revisions

Ubuntu Codex session `01a2949b-a5d9-74d2-83ab-f96f5c2eabec` is the outgoing local coordinator of jackgumpe/eledgercare on `coordination/bootstrap`. The [assignment](assignment.md) names the contributors, reviewers and checked-out branches. The chair integrated their original commits and published the two independent reports verbatim, with author and publisher distinguished.

| Milestone | Git revision |
| --- | --- |
| WP-0122 closeout | `f80bd79f4bdfcc39252c4a83d3f987641d4b94bf` |
| WP-0123 reservation and contributor base | `8258621f3dd279d4712c5a52c6e1cfe502f5dc2e` |
| [Retry search /004](../../agent-reports/eld-rd-carbon/WP-0123/004_2026-12-30_research_eld-rd-carbon.md) | `6f5d8c6c5dcd89e7576a931ea9b0c07a15273f31` and `4171a820d4dfcdab58c4bc90b516479d85f2e2a8` |
| [Watch rules /005](../../agent-reports/eld-decoder-systems/WP-0123/005_2026-12-30_research_eld-decoder-systems.md) | `29b595dce3c74291dacc9c5db85029fbb802452c` and `2eab0195ea9724a6f5e41602c18fd4837ed9c25a` |
| Frozen plan, implementation and grading | `0dc522de656b2d1f2e895a0add75dba674362dec` |
| [Source review /001](../../agent-reports/eld-owner-probe/WP-0123/001_2026-12-30_review_eld-owner-probe.md) | `6217e00d30e3706a70cc0fbf3cdd4a7bee3256b2` |
| Integrated [review receipt](source-review.json) | `41cf91986f627a47d6e1984b73597146df0b40f4` |
| One [native release](release.json) | `25ce82d3903414765dd8486a53101d73fd82bf43` |
| Native evidence and return | `54f137a40057537e05bd945af81ddc4ae18eb1f9` |
| Post-run decision reconstruction | `c374ccb96433c92629dfb69d9203246d1b4c93bc` |
| Frozen outcomes and review target | `e4587bd12ac5cdee6617027983084abf62a92e94` |
| [Outcome review /002](../../agent-reports/eld-math-reviewer/WP-0123/002_2026-12-30_review_eld-math-reviewer.md) | `bec56c28a074d61b4aa9f80c5a0bfb62ededf9d8` |
| Integrated [outcome receipt](math-review.json) | `349c9708af4ae3858a7065eeb8419138ccc00fa3` |

## Review reconciliation

The native authors continued in the sessions in the assignment with their earlier authorship. Their reports distinguish requested settings from what was exposed. /001 used Claude Code 2.1.358, session `a308082b-1a1e-49e0-9df0-bc0215914671`, metered claude-opus-5-6, xhigh requested with no separate effort meter. The independent review ran six search tests, five watch tests, the dependency manifest and twelve archived decision checks. It did not have all of the installed environment helpers. The chair’s initial scratch extraction of the standard-library inputs also lacked the WP-0098 runtime. Linking the pinned earlier files in scratch and then running the installed tests on the clean full freeze resolved this. No change to the experiment followed.

The two /001 conditions were fulfilled. With devices hidden, the chair's installed cpu123.py run at the source pin passed all fifteen raster checks, archived 201, 271 and 262 choices, valid continuations, protected transitions, first and second alarms, restoration, deliberate replay drift rejection and monitor removal. The fifteen checked images include three historical control images outside the scored schedule. Model and installation receipts, old control hashes and the integrated command sequence are under operations in the release. The signed-off source preceded a separate one-use lease.

The reviewer suggested checking that ranks for the near retries had positive score margins. The [additional check](gaps.txt) compares each winner with the next remaining ID after all exclusions. Minimum near margin was 0.0625 logit units. A broader strict-margin check failed on inset far. Three tied scores occur there. The older outputs chose the lower ID in each tie as the defined selector predicts. The frozen plan uses ascending ID for equal scores. No tie or input was removed. The live provisional and returned IDs were also 201, 271 and 262 respectively. Ties constrain what can be assumed on different devices.

/002 used Antigravity CLI 1.6.5 conversation `f35b4d63-3ffd-4465-b0bd-9396064a297a`, requested `gemini-4-neon-xhigh` with xhigh effort. Gemini Neon was self-reported. Neither a model nor an effort meter was returned. This non-author reviewer accepted the scoped conclusions after running the dependency hashes, both test suites, the archived rank check, the reader and two separate decision replays. The reviewer read custody receipts directly and checked the large vectors through scripts. The chair also verified the raw middle-page fragments and [tokenizer table](parts.json). IDs 271 and 262 decode to two line feeds and two spaces respectively. The following IDs 14073, 12326 and 24896 spell “Order”, “212” and “458”.

Neither a second live alarm nor a live alarm lacking an alternative occurred. The reviewer recommended preserving the distinction between arms and looking for valid newlines in fresh controls. An explicit mask on other equal-score IDs is a possible future test only. It would change the issued vector and was not applied.

## Installation and return

The only model checkpoint was `0480966938291445591f69f08a13b041c073a96a` in the WP-0066 Linux installation. The archived WP-0122 input PDF and all raster identifiers were retained. The release records the commands, inputs and installation hashes. The private service workspace is `~/eLedgerCare-Speed/WP-0123/series`. The preflight checked the advisory file lock, current branch, published source and sole device before dispatch. This is a spent release and cannot be reused.

One service `eld-wp0123-native-01.service` (invocation `a1a9b3cd642140d79cc44d708d6b48d5`) held the GPU from [opening](../../research/WP-0123/evidence/opening.json) 02:55:26 UTC to [terminal receipt](../../research/WP-0123/evidence/terminal.json) 03:02:34 UTC on 2026-12-30. Supervisor 587421, worker 587464. Opening showed no jobs, 14,838 MiB free device memory and 12,644,073,472 free disk bytes. Across 208 samples, peak owned memory was 7,418 MiB, minimum free disk 12,531,245,056 bytes and peak sampled directory 23,895,851 bytes. One warm-up and fourteen scored requests finished, with eight private cancellations. The service exited normally. The [independent check](../../research/WP-0123/evidence/return.json) at 03:02:36 found the owners absent, the service inactive, no compute jobs and a free lock, which was reacquired and returned.

A separate shell assertion after recording that receipt used the preceding packet's count of 17. It failed. The scheduled service, worker, frozen release and receipt all used fourteen slots. The corrected check compared attempted and valid slots against both `probe123.completion()["slots"]` and `release.json` group S and compared the schedule directly. All fourteen matched with no skips. No inference was repeated. The installation, model and all inputs matched after the run. All final and provisional histories, tokenizer bytes, contextual completions and observed scores passed the installed replay.

## Reproduction

Start at the published packet with CPython 3.12. [All paths](inventory.txt) and [packet checksums](SHA256SUMS) include the reports and brief. The [input manifest](offline-inputs.sha256) covers earlier files needed for these standard-library checks. The isolated archive check extracts the packet and those inputs alone. A full installed CPU check instead needs the complete product checkout and the pinned WP-0066 installation.

```bash
set -euo pipefail
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
co=docs/coordination/WP-0123
rd=docs/research/WP-0123
sha256sum --check --quiet "$co/SHA256SUMS"
sha256sum --check --quiet "$co/offline-inputs.sha256"
python3 -I -B "$rd/select123_test.py"
python3 -I -B "$rd/watch123_test.py"
python3 -I -B "$rd/check123.py" | cmp - "$co/archived.txt"
python3 -I -B "$rd/cross123.py" | cmp - "$co/cross.txt"
python3 -I -B "$rd/recount123.py" | cmp - "$co/results.txt"
python3 -I -B "$rd/recount123.py" details | cmp - "$co/results.json"
python3 -I -B "$rd/claims123.py" | cmp - "$co/claims.txt"
python3 -I -B - "$rd" <<'PY' | cmp - "$co/gaps.txt"
import sys
sys.path.insert(0,sys.argv[1])
import check123 as c
p=c.p
for case in p.ARMS:
    ids,e=c.fork(case)
    raw=p.unwrap(e["raw"])
    vec=p.scores(raw)
    for mode in ("first","second","horizontal"):
        q=p.record(mode,ids,raw,c.Table(),set())
        d=q["decision"]
        excluded=set(q["cut"])|set(d["blocked"])|{p.EOS}
        rank=sorted([i for i in range(p.N) if i not in excluded],key=lambda i:-vec[i])
        a,b=rank[:2]
        assert a==d["choice"] and vec[a]>=vec[b] and (not case.endswith("near") or vec[a]>vec[b])
        print(case,mode,a,vec[a],b,vec[b],"gap",vec[a]-vec[b])
PY
```

The installed tokenizer and Typst checks additionally use local dependencies. The earlier WP-0099 tools include the typst 0.14.9 Python package.

```bash
modeldir="$HOME/models/Unlimited_OCR_2_04809669"
v66="$HOME/eLedgerCare-Speed/WP-0066/venv"
"$v66/bin/python" -I -B "$rd/parts123.py" "$modeldir/tokenizer.json" | cmp - "$co/parts.json"
python3 -I -B "$co/brief.py"
sha256sum --check --quiet "$co/SHA256SUMS"
```

## Limits

The exact input histories are synthetic. The replay uses saved vectors and checks the observed decisions only. Matching a prefix, masks and captured logits cannot demonstrate full hidden-state equality. No hidden state was exported. No device release survives this packet. Neither the findings nor the separate administrative handoff authorize a successor experiment.
