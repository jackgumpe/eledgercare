"""Compare the adopted AGENTS.md Fable section with the supplied addendum, patch and PDF page 7.

  python -I -B docs/research/WP-0061/claude/agents_patch_check.py REPO BUNDLE_DIR HANDOFF_TXT
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

repo, bundle, page = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])


def git(*a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True).stdout


def words(t):
    t = t.replace("’", "'").replace("Codex", "Codex ")
    return re.sub(r"\s+", " ", re.sub(r"[#*`]", "", t)).strip()


def blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


base = git("show", "8259bc93546b327966e65b1ffbffa0f7468505c0:AGENTS.md")
adopt = git("show", "492420f9:AGENTS.md")
head = (repo / "AGENTS.md").read_bytes()
add = (bundle / "AGENTS-Fable-amendment.md").read_text(encoding="utf-8")
patch = (bundle / "AGENTS-Fable.patch").read_text(encoding="utf-8")
added = "\n".join(l[1:] for l in patch.splitlines() if l.startswith("+") and not l.startswith("+++"))
p7 = page.read_text(encoding="utf-8").split("PROPOSED AGENTS.MD AMENDMENT", 1)[1].split("Application The standalone", 1)[0]


def section(md):
    s = md.decode("utf-8")
    i = s.index("## Fable research architect pilot for eLedgerCare")
    return s[i:]


print("base_blob", blob(base), "expected 548da8813482a2598d437a63501f3c82820c7daa")
print("adopted_equals_head_section", section(adopt) == section(head))
print("addendum_equals_patch_added", words(add) == words(added))
print("addendum_equals_adopted_section", words(add) == words(section(adopt)))
print("page7_equals_addendum", words(p7) == words(add))
print("base_plus_addendum_prefix", adopt.startswith(base.rstrip(b"\n")))
r = subprocess.run(["git", "-C", str(repo), "apply", "--check", "-R", str(bundle / "AGENTS-Fable.patch")], capture_output=True, text=True)
print("patch_reverse_applies_to_head_(already_adopted_exactly)", r.returncode == 0, r.stderr.strip()[:120])
