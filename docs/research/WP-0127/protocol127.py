"""A single qualification, then four fresh 192-page passes. No trained changes."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"WP-0111"))
sys.path.insert(0,str(HERE.parent/"WP-0113"))
from protocol111 import (STAGES, WIDTH, legal, index_rounds, check, BANK, LAYERS, HISTORY,
                         LIMIT, bank_check, conforms, SCHEDULE as PRIOR, FIRST)
sys.path.insert(0,str(HERE))
ORDER = ("stock","all","all","stock")
CASES = tuple(f"w{i:02d}" for i in range(1,65))
DENSE = ("w02","w23","w42","w62")
EXPANDED = tuple(CASES[i] for i in range(64) if i%16 in (0,15))
ADMIT = FIRST
FIRST += len(DENSE)
MAX_EVENTS = 160
SCHEDULE = PRIOR[:ADMIT]+[[c,"dense",None] for c in DENSE]+[[c,a,None] for a in ORDER for c in CASES]
SLOTS = len(SCHEDULE)
POLICIES = "S"
GROUPS = {"S":list(range(SLOTS))}
SUITE = 9600
check(ADMIT==22 and FIRST==26 and SLOTS==282 and LAYERS==tuple(range(1,12)), "design")


# Keep the exact historic document counts, identity and comparison checks.
from protocol113 import lengths, counts, projection_check, assemble
def references():
    from audit import sha, ROOT
    plan = ROOT/"docs/coordination/WP-0127"
    paths = [plan/k for k in ("assignment.md","plan.md","offline-inputs.sha256")]
    paths += sorted(HERE.glob("*.py"))
    return {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths}
