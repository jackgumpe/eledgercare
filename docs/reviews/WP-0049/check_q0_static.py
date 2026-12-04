"""Read-only static integrity & source-anchor verifier for pinned Q0 Unlimited-OCR-2 files.

Standard library only; zero torch/transformers/model imports, zero mutations, zero GPU access.
Verifies:
1. All 18 pinned files in ~/eLedgerCare-Q0/WP-0005/models/Unlimited_OCR_2_04809669 match the
   exact sizes and SHA-256 digests recorded in docs/research/WP-0041/source.json.
2. Exact static source anchors relevant to WP-0049 fitting and final-block repeat readiness
   exist in the unmodified Q0 native source files.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SOURCE_JSON = REPO_ROOT / "docs" / "research" / "WP-0041" / "source.json"
Q0_MODEL_DIR = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "models" / "Unlimited_OCR_2_04809669"

STATIC_ANCHORS: list[tuple[str, int, str]] = [
    ("modeling_unlimitedocr.py", 709, "if sam_model is not None and images is not None"),
    ("modeling_unlimitedocr.py", 721, "with torch.no_grad():"),
    ("modeling_unlimitedocr.py", 785, "inputs_embeds[idx].masked_scatter_(images_seq_mask[idx].unsqueeze(-1).cuda()"),
    ("modeling_unlimitedocr.py", 875, "_use_fused_ce = ("),
    ("modeling_unlimitedocr.py", 1154, "dash_state = configure_dash_inference(self.model, True, topm=dash_topm)"),
    ("modeling_unlimitedocr.py", 1167, "logits = self.lm_head(h).float()[0, -1]"),
    ("modeling_deepseekv2.py", 59, "_CKPT_SP = {}"),
    ("modeling_deepseekv2.py", 296, "def configure_dash_inference("),
    ("modeling_deepseekv2.py", 484, "def _dash_decode_forward("),
    ("modeling_deepseekv2.py", 503, "coords = self._main_rope_coords(q_len, past_kv)"),
    ("modeling_deepseekv2.py", 509, "k_all, v_all = past_kv.update(k, v, self.layer_idx)"),
    ("modeling_deepseekv2.py", 516, "idx_k = torch.cat([past_kv._dash_idx_k[self.layer_idx], idx_k_new], dim=1)"),
    ("_sparse_base_impl.py", 734, "if self.training:"),
    ("_sparse_base_impl.py", 743, "y = AddAuxiliaryLoss.apply(y, aux_loss)"),
    ("_sparse_base_impl.py", 1451, "def _main_rope_coords(self, q_len, past_kv):"),
    ("_sparse_base_impl.py", 1488, "st['tok'] = torch.where(is_pg, pg_start, st['tok'] + 1)"),
    ("_sparse_base_impl.py", 3693, "residual = hidden_states"),
    ("_sparse_base_impl.py", 4043, "hidden_states = self.norm(hidden_states)"),
    ("dash_attention.py", 963, "def _persist_router_cfg(self):"),
    ("dash_attention.py", 1281, "_KS.advance(self._sched_id, self.training)"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(8 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    source_spec = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    files_spec = source_spec["files"]

    checked_files = 0
    total_bytes = 0
    mismatches: list[str] = []

    for name, info in sorted(files_spec.items()):
        fpath = Q0_MODEL_DIR / name
        if not fpath.is_file():
            mismatches.append(f"MISSING: {name}")
            continue
        sz = fpath.stat().st_size
        if sz != info["bytes"]:
            mismatches.append(f"SIZE_MISMATCH: {name} ({sz} != {info['bytes']})")
            continue
        digest = sha256_file(fpath)
        if digest != info["sha256"]:
            mismatches.append(f"SHA256_MISMATCH: {name}")
            continue
        checked_files += 1
        total_bytes += sz

    anchor_failures: list[str] = []
    file_lines_cache: dict[str, list[str]] = {}
    for fname, lineno, expected_sub in STATIC_ANCHORS:
        if fname not in file_lines_cache:
            file_lines_cache[fname] = (Q0_MODEL_DIR / fname).read_text(encoding="utf-8").splitlines()
        lines = file_lines_cache[fname]
        if lineno < 1 or lineno > len(lines) or expected_sub not in lines[lineno - 1]:
            anchor_failures.append(f"{fname}:{lineno} missing {expected_sub!r}")

    ok = len(mismatches) == 0 and len(anchor_failures) == 0 and checked_files == len(files_spec)
    out = {
        "schema": "wp49-q0-static-check/1",
        "model_revision": source_spec["model"],
        "model_dir": str(Q0_MODEL_DIR),
        "files_verified": checked_files,
        "files_expected": len(files_spec),
        "total_bytes_verified": total_bytes,
        "anchors_verified": len(STATIC_ANCHORS) - len(anchor_failures),
        "anchors_expected": len(STATIC_ANCHORS),
        "status": "PASS" if ok else "FAIL",
        "mismatches": mismatches,
        "anchor_failures": anchor_failures,
    }
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
