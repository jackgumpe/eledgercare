# Verification of the four repetition guard decisions

The [study](../../research/WP-0114/findings.md) tests whether excluding an ID changed a greedy choice in a matched Stock replay, with the page rule held fixed. See the [assignment](assignment.md) and [predeclared experiment](plan.md). The absence of saved original logits and the dependence of subsequent choices on earlier emissions limit the inference to four local choices in this replay. Neither Eleven nor an alternate decoder ran.

## Evidence and authorship

| Stage | Revision |
| --- | --- |
| WP-0113 close | `15936fdcba20b00dc8e2f185255138a2e3d423a9` |
| Assignment and reservations | `820e055ddd995d921778cc3d40912f262eb16fd4` |
| Observer, controls, worker, supervisor and plan | `287b4004675320835419963fd8f1ae9eb66a3cfc` |
| /001 independent boundary reconstruction | `01321fa12d12d619ad193944163ca31235866f97` |
| /001 publication | `65c8aa5de7976e5b2c4e49b6a2fadb802ec3d6e4` |
| Integrated branch | `6d75e3395f32fd6fdb599870d7bfe4b2cede0abc` |
| Frozen candidate and archived suffix counts | `da83b84b9e2345c6ca5c41f90d5042dced4cc8f6` |
| /002 runtime review | `71d9e26a6d04b8b8873ce315f30cf046ab78cbad` |
| CPU evidence and acceptance | `9bcbd54d7df7e55beeb8f34dc359008cecdcc4f3` |
| Exact one-series release | `dcc1d94ce7363059b63bc1a7f89a0d0ac46759e3` |
| Capture and retirement archive | `02f48b65352ddc80e4a24f54c405b73083dc03ce` |
| Score and return readers | `202fb202262c6d36dac9dbde122909c7178e5b75` |
| Derived records and fault checks | `b323f202c14dc9391c23ca2b748c2973fe0b0de2` |
| /003 inspected findings | `21c88c1c76e70f28a9b0430590b75669e1b2fc81` |
| Two-page brief and viewer | `a2d58a8b542eec93b9a903fbe00cf9856d275e2e` |
| /003 review publication | `64e0da7661073390c35955d3e63fb507eb43116b` |
| Review receipt | `2c05d9c4351bf9275d05c1fb6f8365b76fc0e13c` |

The [packet ledger](../../../INDEX.md#wp-0114--four-native-repetition-guard-decisions) binds report paths and all four roles. The chair integrated the author's two commits unchanged, published each reviewer return byte for byte with author attribution and verified remote branch tips without force. The first remote check of the author's branch had a transient name resolution failure after the push. A second read verified the exact SHA before merge.

- The [boundary author](../../agent-reports/eld-rd-carbon/WP-0114/001_2026-12-29_implementation_eld-rd-carbon.md) used continuing native Codex session 01a2b856-7997-7780-a6d6-5dd786a8932a. Requested gpt-6.3-astra max, no separate applied-settings meter. This author also made the predecessor fixture. Their [analysis](../../research/WP-0114/boundary.md) independently derives the matching positions. It is not the final independent review.
- [Opus](../../agent-reports/eld-owner-probe/WP-0114/002_2026-12-29_review_eld-owner-probe.md) accepted the unmodified candidate for one replay. [Receipt](source-review.json) records Claude Code 2.1.358, session 6ece825f-f586-4165-b120-a5b248f5b084, provider model claude-opus-5-6, effort xhigh requested and unmetered. The reviewer disclosed two read-only diff commands beyond the dispatch list. Its checkout was clean and no changes resulted. The chair verified the runtime preconditions below before release.
- [Neon](../../agent-reports/eld-math-reviewer/WP-0114/003_2026-12-29_review_eld-math-reviewer.md) reviewed the findings and evidence at the pinned revision. [Receipt](math-review.json) records Antigravity 1.6.5, session 73edfab4-d5a4-447a-9455-5c504c533896, requested Gemini 4 Neon xhigh. The reviewer reported Gemini Neon. The provider JSON has no separate applied model or effort meter.
- /003 accepted the score effects, comparison, proof and limitations with no blocker. Two numerical wording clarifications for the unchanged reviewer return follow. All 129,280 logits are finite in each *pre-mask* vector only. Each subsequent vector still contains 129,280 entries, with one negative infinity after repetition and two after the page rule. On page 4 the signed gap of −17.125 is blocked minus emitted. The winning coordinate led the blocked one by positive 17.125 units. The runner-up gap was 0.75. These agree with the frozen table. The chair ran the direct byte comparisons outside the reviewer’s command list.

## Gates and capture

The [release](release.json) contains the actual Bash bindings and command blocks under `operations`. These commands document a consumed authorization. They are not a reusable launch instruction. At the frozen SHA and prior to any GPU release, the chair verified the [255 retained inputs](offline-inputs.sha256), the WP-0113 packet checksums, the [new frozen files](cpu.sha256) and [CPU evidence](cpu.txt). The 14 unit checks, independent suffix scan, prior guard reconstruction and simultaneous real CPU tensor and observer tests all passed with the GPU hidden. All 12 measured input rasters rendered correctly. Before and after execution the environment inventory, model, notices, warm inputs, earlier controls and full 192-page raster list matched their archived pins.

The chair checked the stock Python source against the checkpoint as requested by /002.

```bash
native=research/astra/sources/hf-modeling_unlimitedocr.py.txt
git rev-parse "HEAD:$native"
git hash-object "$native" "$modeldir/modeling_unlimitedocr.py"
cmp "$native" "$modeldir/modeling_unlimitedocr.py"
```

All three object IDs were `2a717b55c0509995978d0a1e78802a997c26660e`. No checkout paths were skipped. The only post-acceptance change in the release commit was release.json. Both supervisor and worker checked the release, source, review and inputs. The single supervised stock process used the existing offline WP-0066 environment, Python 3.12.10 and Torch 2.13.0+cu130 on one Linux RTX 5070 Ti. There were no competing compute jobs. The release recorded 15,005 MiB free GPU and 11,461,648,384 bytes free disk. After the pinned warm-up it rendered w02, w23, w42 and w62 from the unmodified synthetic register. Native decoding selected every token with its original guards. Monitoring tool 3 copied the vectors alongside the independent tool 4 witness. Synchronization precludes a speed comparison.

All four slots and checkpoint checks completed. The worker exited with code 0. Peak sampled worker allocation was 7,418 MiB and sampled free disk stayed at or above 11,437,072,384 bytes. The [return](../../research/WP-0114/evidence/return.json) confirms the service was inactive, processes absent, file lock independently reacquired and returned, and no remaining compute jobs. The chair copied 33 JSON records and compared every copy to its source. The [evidence](../../research/WP-0114/evidence/) includes original window records, scores, weights checks, receipt hashes and 305 resource observations.

## Offline checks and outputs

The [findings](../../research/WP-0114/findings.md#reproduction-and-scope) give the exact reconstruction commands. The [summary](summary.json) reports all four unique choices with and without the repetition constraint. The [arithmetic check](crosscheck.txt) independently derives the exclusions and selects first maxima from complete arrays. It also verifies the earlier coordinates used in the conditional argument. [29 in-memory corruptions](negative.txt) were rejected. Rebuilding a 16 MiB Git archive of WP-0114 and the 255 pinned inputs reproduced all numeric results without a model or GPU.

The chair ran these presentation checks on Ubuntu with the existing WP-0099 Python Typst 0.14.9 package, Node 24.18.0, Chrome 159.0.8154.112 and Poppler.

```bash
python3 -I -B "$co/brief.py"
pdfinfo "$rd/brief.pdf"
pdftotext -layout "$rd/brief.pdf" "$private/chair/pages.txt"
pdftoppm -r 90 -png "$rd/brief.pdf" "$private/chair/page"
python3 -I -B "$co/explorer.py"
node "$co/browser.mjs" "$private/chair" | cmp - "$co/browser.txt"
```

The chair inspected both pages and desktop and mobile views. The [browser check](browser.txt) exercised page choices, both guard settings in the visualization and all four viewport widths, 32 states. No new continuation is simulated. Rebuilt PDF and HTML bytes matched. Local byte-identical copies live in Downloads as eLedgerCare-WP-0114-Repetition-Guard.pdf and eLedgerCare-WP-0114-Repetition-Guard.html.

Persistent effects are the packet files, published eLedgerCare branches and scoped worktrees, private scratch under ~/eLedgerCare-Speed/WP-0114, the two exports and review usage. Temporary user services ended. Existing model files and earlier evidence were read without changes. No new token policy, data acquisition, dependency installation, production code, training or further lease was released.
