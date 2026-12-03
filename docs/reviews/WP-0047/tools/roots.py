"""Resolve WP-0047 symbolic roots from the coordinator-owned private manifest.

eld-rd-reviewer, independent. Stdlib only. The manifest stays private; this module
verifies its SHA-256 against the public commitment and relativizes host paths back to
symbols so that no absolute host path is written to public output.
"""
import hashlib
import json
from pathlib import Path, PureWindowsPath

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
REPO = REVIEW.parents[2]
COMMITMENTS = REPO / "docs" / "coordination" / "WP-0047" / "roots-commitments.json"
ROLE = "claude"
# Order matters for relativization: longest roots first.
SYMBOLS = ["@arm", "@run_root", "@source", "@worktree", "@model", "@wheelhouse", "@venv",
           "@q0_root", "@speed_root", "@repo", "@base"]


class Roots:
    def __init__(self, manifest_path):
        raw = Path(manifest_path).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        commitments = json.loads(COMMITMENTS.read_bytes())
        expected = commitments["roles"][ROLE]["manifest_sha256"]
        if digest != expected:
            raise ValueError(f"private roots manifest digest {digest} != public commitment {expected}")
        data = json.loads(raw)
        if data.get("role") != "eld-rd-reviewer" or data.get("owner") != "eld-coordinator":
            raise ValueError("manifest role/owner mismatch")
        self.digest = digest
        self.data = data
        self.map = data["roots"]
        missing = set(commitments["roles"][ROLE]["symbols"]) ^ set(self.map)
        if missing:
            raise ValueError(f"symbol set differs from commitment: {sorted(missing)}")
        self.static_intake = commitments["static_q0_intake"]

    def path(self, symbol, *parts, unit=None):
        base = self.map[symbol]
        if "{unit}" in base:
            if unit not in self.data["allowed_units"]:
                raise ValueError(f"unit {unit!r} not allowed")
            base = base.replace("{unit}", unit)
        return Path(base, *parts)

    def rel(self, value):
        """Return a symbolic form of a host path string (case-insensitive, Windows)."""
        if value is None:
            return None
        text = str(value)
        low = text.lower().replace("/", "\\")
        for sym in SYMBOLS:
            root = self.map[sym]
            if "{unit}" in root:
                continue
            r = root.lower().replace("/", "\\").rstrip("\\")
            if low == r:
                return sym
            if low.startswith(r + "\\"):
                return sym + "/" + PureWindowsPath(text[len(r) + 1:]).as_posix()
        return "<outside-roots>"
