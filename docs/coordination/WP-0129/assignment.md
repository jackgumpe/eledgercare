# Keep the optimized reader as the starting point

Jack wants the OCR redesign to start from the optimized Baidu reader and to retain it as a baseline. Preserve the [independently verified register result](../WP-0127/verification.md) and the [16 GB design study](../../research/WP-0128/README.md). This is branch setup and offline verification only.

## Ownership and scope

- Repository `jackgumpe/eledgercare` on Ubuntu. Chair `eld-coordinator`, Codex session `01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c`, requested xhigh, GPT-6 family exposed, actual variant and effort unexposed.
- Base for both new refs and this assignment is `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad` with tree `9d13b9ce00babcdddc20e76637f501f8a2486499`. This is the published closeout including the verified source, evidence and both reviews. WP-0127's inference release has ended.
- The chair owns `coordination/bootstrap` at `/home/eledgercare/dev/eledgercare` for CURRENT.md, INDEX.md, this assignment and [WP-0129 /001](../../../docs/agent-reports/eld-coordinator/WP-0129/001_2026-12-30_verification_eld-coordinator.md). The live ledger remains on the coordination branch.
- Create `baseline/baidu-ocr2-eleven-i` as a stationary reference at the exact base, without a dedicated checkout. Create `research/ocr-redesign` from that reference in `/home/eledgercare/dev/eledgercare-worktrees/w129-redesign` as a clean, separate full worktree. The chair owns setup of both branches. Publish only these new refs and normal coordination commits, without force or repository settings changes. No file edits on either new branch in this packet.
- Use Git 2.43 and standard library CPython 3.12, isolated with CUDA hidden. Preserve the external unmodified Baidu Unlimited-OCR-2 checkpoint `0480966938291445591f69f08a13b041c073a96a` by reference. No copying weights, rewriting history, model calls, device activity, product edits or training.

## Verification and next owner

Check both local and published commits and the tree, ancestry, clean checkouts, the WP-0127 and WP-0128 manifests and the exact register recount and line-start summary from the new checkout. Keep Stock with I as the output control and Eleven with I as the speed reference. The SHA above remains the reference even if a branch later moves. No change to server protection is requested.

This administrative verification preserves the existing independent reviews. The coordinator records results and the next assignment. Future changes to the reader belong on the redesign line with separate candidate identifiers and an uninvolved reviewer for substantive changes. No new experiment is released here.
