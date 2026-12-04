"""WP-0050 constants and the pinned read-only import of WP-0049 modules. Standard library only.

The WP-0049 directory is imported in place (never copied or written). Its git tree at HEAD must equal the
tree at the WP-0050 base, 03fbf11e..., so every imported module is byte-identical to the accepted source.
WP-0049 module names (common, native, depth, gate, scorer, sidecar, receipts) are reserved; this packet's
modules use distinct names (w50, runner, located, controls).
"""
import hashlib
import json
import os
from pathlib import Path
import sys

DIR = Path(__file__).resolve().parent
REPO = DIR.parents[2]
PACKET = "WP-0050"
BASE = "597c007f9d54a3dbd41a45d6426b8838542a39fa"
RESERVATION = "ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0"
WP49_DIR = REPO / "docs/research/WP-0049"
WP49_TREE = "03fbf11e38ef471aac60760420768cee4a45ba40"   # git rev-parse 597c007f:docs/research/WP-0049

Q0 = Path("C:/Users/jackg/eLedgerCare-Q0/WP-0005")
VENV_PYTHON = Q0 / "venv/Scripts/python.exe"
PRIVATE_ROOT =Path(os.environ.get("USERPROFILE", "C:/Users/jackg")) / "eLedgerCare-Speed/WP-0050"
NATIVE_RUNS = PRIVATE_ROOT / "native-runs"
SEALED_INPUT = PRIVATE_ROOT / "sealed/input"
FITTED = {"path": "C:/Users/jackg/eLedgerCare-Speed/WP-0049/coord/fitted-checkpoints/sidecar-0008.safetensors",
          "sha256": "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"}
DEV_WARM, DEV_QUAL = "T2-p0", "T1-p0"   # exposed WP-0049 fixtures-v2 train pages (development only)

CHECKPOINTS = ("theta0", "fitted")
ARMS = ("stock", "observe", "duplicate", "repeat")
SELECTOR = "field-v1"
FIELDS = ("Reference", "Amount")
PER_UNIT_MEASURED = len(CHECKPOINTS) * len(ARMS)    # 8
PER_UNIT_PASSES = 1 + PER_UNIT_MEASURED              # one excluded warm-up + 8 measured
PACKET_PASSES = 84
PHASES = ("qualification", "primary", "recheck")
LABELS = {"qualification": "Q", "primary": "P", "recheck": "RC"}
# Device limits applied to the imported WP-0049 worker. Allocator kept at WP-0049's qualified 10 GiB
# (below the 12 GiB WP-0050 maximum); initial free relaxed to the WP-0050 11 GiB launch floor.
GIB = 1 << 30
LIMITS = {"allocator_bytes": 10 * GIB, "device_free_initial": 11 * GIB, "device_free_during": 2 * GIB}

# Williams 4x4 design over arm indices (stock, observe, duplicate, repeat): each arm appears once per
# position and each ordered adjacent pair once over the four rows.
WILLIAMS = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1))


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path, chunk=1 << 23):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf8")


def digest(obj):
    return sha256_bytes(canon(obj))


def read_json(path):
    with open(path, "rb") as f:
        return json.loads(f.read().decode("utf8"))


def write_new(path, obj):
    """Exclusive-create canonical JSON; never overwrites."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = canon(obj)
    with open(path, "xb") as f:
        f.write(data)
    return sha256_bytes(data)


def git(*args):
    import subprocess
    exe = "C:/Program Files/Git/cmd/git.exe" if Path("C:/Program Files/Git/cmd/git.exe").exists() else "git"
    return subprocess.check_output([exe, "-c", "safe.directory=" + str(REPO).replace("\\", "/"), "-C", str(REPO), *args],
                                   stderr=subprocess.DEVNULL).decode().strip()


def wp49(check_tree=True):
    """Put the pinned WP-0049 directory on sys.path (appended after this packet) and verify its tree."""
    if check_tree:
        got = git("rev-parse", "HEAD:docs/research/WP-0049")
        if got != WP49_TREE:
            raise RuntimeError(f"WP-0049 tree {got} differs from the pinned {WP49_TREE}")
        if git("status", "--porcelain", "--", "docs/research/WP-0049"):
            raise RuntimeError("WP-0049 working files differ from HEAD")
    if str(WP49_DIR) not in sys.path:
        sys.path.append(str(WP49_DIR))


def ensure_site():
    """CPU work may run under the venv's base CPython 3.12.10; append (never prepend) the read-only Q0 venv
    site-packages for NumPy/Pillow. Run with -B so no bytecode is written."""
    site = Q0 / "venv/Lib/site-packages"
    if str(site) not in sys.path and Path(sys.prefix).resolve() != (Q0 / "venv").resolve():
        sys.path.append(str(site))


def rotation(index):
    """Deterministic measured order for the unit at position `index` of the frozen pages.json order.
    Checkpoint blocks alternate (theta0 first at even index); within the first block arms follow Williams
    row index % 4 and within the second block row (index + 2) % 4. Independent of any model return."""
    first, second = (("theta0", "fitted") if index % 2 == 0 else ("fitted", "theta0"))
    out = []
    for block, ck in enumerate((first, second)):
        row = WILLIAMS[(index + 2 * block) % 4]
        out += [(ck, ARMS[a]) for a in row]
    return out
