"""Shared constants, hashing and exclusive-create JSON for WP-0049. Standard library only."""
import hashlib
import json
import os
from pathlib import Path
import sys

DIR = Path(__file__).resolve().parent
REPO = DIR.parents[2]
PACKET = "WP-0049"
BASE = "f5087544066ebc8f7aeb327772b357ade29b065e"
RESERVATION = "424e295074ca149b2898b214366769f0444343a4"

Q0 = Path("C:/Users/jackg/eLedgerCare-Q0/WP-0005")
MODEL = Q0 / "models/Unlimited_OCR_2_04809669"
VENV_PYTHON = Q0 / "venv/Scripts/python.exe"
VENV_SITE = Q0 / "venv/Lib/site-packages"
PRIVATE = Path("C:/Users/jackg/eLedgerCare-Speed/WP-0049/author")
FIXTURES = PRIVATE / "fixtures-v2"   # fixtures-v1 is a retained, provider-exposed render check; unused
RUNS = PRIVATE / "runs"
GIT = Path("C:/Program Files/Git/cmd/git.exe")
SMI = Path("C:/Windows/System32/nvidia-smi.exe")
UUID = "GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d"
MODEL_REVISION = "0480966938291445591f69f08a13b041c073a96a"
RELEASE_REF = "refs/heads/coordination/bootstrap"
RELEASE_PATH = "docs/coordination/WP-0049/device-release.json"
SOURCE_RECEIPT = "docs/research/WP-0041/source.json"  # 18 model objects + pinned distributions, read at BASE

FIELDS = ("Reference", "Amount")
PROMPT = "Multi page parsing."            # Q0/WP-0043 delegated prompt; infer() expands to <PAGE><image> + prompt
PAGE_ID, EOS_ID, IMAGE_ID = 128827, 1, 128815
# Q0 fixed kwargs (qualification/q0/harness/protocol.json at Q0 commit 9e73ef86), unchanged.
Q0_KWARGS = {"crop_mode": False, "save_results": False, "output_path": "", "temperature": 0.0,
             "max_length": 131072, "max_page_tokens": 20000, "page_count_guard": True,
             "image_size": 640, "base_size": 1024, "max_crops": 16, "no_repeat_ngram_size": 35,
             "ngram_whitelist_token_ids": None, "dash_topm": 16, "tps_interval": 0,
             "test_compress": False, "eval_mode": False}
# Per-call bounds that differ from Q0: one page, ngram_window as Q0 (128 for one page); the token cap
# is lowered from 8000 to MAX_NEW_TOKENS. An output reaching the cap is a runtime failure (truncated).
MAX_NEW_TOKENS = 1536
NGRAM_WINDOW = 128
MIB = 1 << 20
GIB = 1 << 30


def ensure_site():
    """CPU phases may run under the venv's base CPython 3.12.10; append (never prepend) the read-only
    venv site-packages so stdlib and this packet keep precedence. No bytecode is written (-B)."""
    if str(VENV_SITE) not in sys.path and Path(sys.prefix).resolve() != (Q0 / "venv").resolve():
        sys.path.append(str(VENV_SITE))


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path, chunk=8 * MIB, check=None):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            if check:
                check()
            block = f.read(chunk)
            if not block:
                return h.hexdigest()
            h.update(block)


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf8")


def digest(obj):
    return sha256_bytes(canon(obj))


def write_new(path, obj, limit=64 * MIB):
    """Exclusive-create canonical JSON; never overwrites."""
    data = canon(obj)
    if len(data) > limit:
        raise RuntimeError(f"bounded JSON receipt size exceeded: {path}")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "xb") as f:
        f.write(data)
    return sha256_bytes(data)


def read_json(path):
    with open(path, "rb") as f:
        return json.loads(f.read().decode("utf8"))


def git(*args):
    import subprocess
    return subprocess.check_output([str(GIT), "-c", "safe.directory=" + str(REPO).replace("\\", "/"),
                                    "-C", str(REPO), *args], stderr=subprocess.DEVNULL)


def tree_of(rev, path="docs/research/WP-0049"):
    return git("rev-parse", f"{rev}:{path}").decode().strip()


def env_snapshot():
    keep = ("PATHEXT", "SystemRoot", "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS")
    return {k: os.environ.get(k) for k in keep}
