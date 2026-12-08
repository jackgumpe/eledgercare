"""Record the assigned worker during its explicitly signalled window."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import uuid


def main(plan):
    plan = plan.resolve()
    data = json.loads(plan.read_bytes())
    output = Path(data["argv"][data["argv"].index("--out")+1])
    packet = Path.home() / "eLedgerCare-Speed/WP-0058"
    if plan.parent != packet / "coord/plans" or output.parent != packet / "native":
        raise ValueError("Unreserved unit")
    name = "eLedgerCare-WP0058-" + uuid.uuid4().hex
    wpr = str(Path(os.environ["SystemRoot"]) / "System32/wpr.exe")
    here = Path(__file__).resolve().parent
    worker = subprocess.Popen(["pwsh", "-NoProfile", "-File", str(here/"ordinary.ps1"), "-Plan", str(plan)])
    capture = {"instance":name}
    owned = False
    try:
        while worker.poll() is None and not (output/"known.json").exists():
            time.sleep(.05)
        if (output/"known.json").is_file():
            start = subprocess.run([wpr,"-start","CPU.Verbose","-instancename",name],capture_output=True, timeout=20)
            (output/"wpr-start.log").write_bytes(start.stdout+start.stderr)
            capture["start"] = start.returncode
            if start.returncode == 0:
                owned = True
                (output/"recording").touch(exist_ok=False)
                while worker.poll() is None and not (output/"window-ended.json").exists():
                    time.sleep(.02)
    finally:
        if owned:
            stopped = subprocess.run([wpr,"-stop",str(output/"known.etl"),"-skipPdbGen","-instancename",name],capture_output=True)
            (output/"wpr-stop.log").write_bytes(stopped.stdout+stopped.stderr)
            capture["stop"] = stopped.returncode
            if stopped.returncode:
                capture["cancel_owned"] = subprocess.run([wpr,"-cancel","-instancename",name], capture_output=True).returncode
        capture["worker_status"] = worker.wait()
        (output/"capture.json").write_text(json.dumps(capture),encoding="utf8")
    return capture["worker_status"]


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
