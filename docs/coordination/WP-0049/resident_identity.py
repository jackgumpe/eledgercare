"""Read ordinary Windows process metadata for the device clients in one NVML census."""
import ctypes
import hashlib
import os
import sys
from pathlib import Path

# Import this pinned Q0 library without processing any site or .pth files.
SITE = Path.home() / "eLedgerCare-Q0/WP-0005/venv/Lib/site-packages"
sys.path.append(str(SITE))
import psutil
sys.path.pop()
if not Path(psutil.__file__).resolve().is_relative_to(SITE.resolve()):
    raise RuntimeError("Unexpected process metadata library origin")


def path_digest(path):
    if not path or not os.path.isabs(path):
        return None
    canonical = os.path.normcase(os.path.normpath(path)).removeprefix("\\\\?\\")
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def observe(pid, reported_name, details=False):
    """NVML supplies the image path when the current token cannot query it."""
    image = reported_name if os.path.isabs(reported_name) else None
    created = parent = parent_image = None
    try:
        proc = psutil.Process(int(pid))
        created = proc.create_time()
        if image is None:
            image = proc.exe()
        if details:
            parent = proc.ppid()
            if parent:
                parent_image = Path(psutil.Process(parent).exe()).name
    except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
        pass
    result = {"pid": int(pid), "image": Path(reported_name).name,
              "full_image_path_sha256": path_digest(image), "created": created}
    if details:
        session = ctypes.c_uint()
        got_session = ctypes.windll.kernel32.ProcessIdToSessionId(int(pid), ctypes.byref(session))
        result.update(parent_pid=parent, parent_image=parent_image, image_path=image,
                      session_id=session.value if got_session else None)
    return result


def same_resident(expected, observed):
    return (expected is not None and expected["pid"] == observed["pid"] and
            expected["exe"].casefold() == observed["image"].casefold() and
            observed["created"] is not None and observed["created"] == expected.get("created") and
            observed["full_image_path_sha256"] is not None and
            observed["full_image_path_sha256"] == expected.get("full_image_path_sha256"))
