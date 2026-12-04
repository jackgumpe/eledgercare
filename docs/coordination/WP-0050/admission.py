"""Inventory current GPU clients and charge WP-0050 slots before the coordinator issues a lease."""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "WP-0049"
sys.path.insert(0, str(PRIOR))
from resident_identity import observe
sys.path.pop(0)

UUID = "GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d"
SMI = Path(os.environ["SystemRoot"]) / "System32/nvidia-smi.exe"


def smi(*flags):
    return subprocess.check_output([str(SMI), *flags], text=True, timeout=20)


def snapshot():
    known = json.loads((HERE / "desktop-inventory.json").read_bytes())["graphics_paths"]
    gpu = smi("--query-gpu=uuid,driver_version,memory.free", "--format=csv,noheader,nounits").strip().split(", ")
    uuid, driver, free = gpu
    if uuid != UUID or driver != "621.01" or int(free) < 12288:
        raise RuntimeError("Current GPU identity, version or free memory does not meet the frozen budget")
    contexts = list(csv.reader(smi("--query-compute-apps=pid,process_name", "--format=csv,noheader,nounits").splitlines(), skipinitialspace=True))
    classes = dict(re.findall(r"\|\s+0\s+N/A\s+N/A\s+(\d+)\s+(C\+G|C|G)\s+", smi()))
    admitted = []
    for pid, path in contexts:
        identity = observe(pid, path)
        name = Path(path).name
        info = known.get(identity["full_image_path_sha256"])
        if not info or name.casefold() != info["exe"].casefold() or classes.get(pid) not in ("G", "C+G") or identity["created"] is None:
            raise RuntimeError(f"Unclassified current GPU process {pid} {name} {classes.get(pid)}")
        if info.get("file_sha256"):
            with Path(path).open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != info["file_sha256"]:
                    raise RuntimeError("Changed signed desktop executable")
        admitted.append(dict(pid=int(pid), exe=name, type=classes[pid], created=identity["created"],
                             full_image_path_sha256=identity["full_image_path_sha256"]))
    return dict(uuid=uuid, driver=driver, observed_free_MiB=int(free), observed_contexts=admitted)


def account(receipts, next_passes, next_seconds):
    if len({r["label"] for r in receipts}) != len(receipts):
        raise ValueError("Duplicate resource returns")
    starts = sum(r["charged_starts"] for r in receipts)
    seconds = sum(r["outer_wall_s"] for r in receipts)
    if next_passes < 1 or next_seconds < 1 or starts + next_passes > 84 or seconds + next_seconds > 14400:
        raise ValueError(f"WP-0050 cumulative bound: {starts} charged starts, {seconds:.2f} used seconds")
    scratch = Path.home() / "eLedgerCare-Speed/WP-0050"
    if shutil.disk_usage(scratch).free < 3 * (1 << 30):
        raise RuntimeError("Insufficient disk headroom")
    return dict(prior_charged_starts=starts, prior_outer_seconds=seconds, maximum_additional_starts=next_passes,
                maximum_additional_seconds=next_seconds, ceiling_starts=84, ceiling_seconds=14400)
