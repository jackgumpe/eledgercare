"""Run a WP-0050 job through the accepted ordinary-user WP-0049 supervisor."""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "WP-0049"
PRIVATE = Path.home() / "eLedgerCare-Speed/WP-0050"


def main(plan_path):
    path = plan_path.resolve()
    if path.parent != PRIVATE / "coord/plans":
        raise ValueError("Plan must belong to the coordinator's WP-0050 plan directory")
    plan = json.loads(path.read_bytes())
    if plan["kind"] not in ("runtime", "resident-census", "gpu"):
        raise ValueError("Unknown WP-0050 unit")
    spec = importlib.util.spec_from_file_location("wp49_supervisor", PREVIOUS / "supervise.py")
    supervisor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(supervisor)
    supervisor.PRIVATE = PRIVATE
    supervisor.HERE = HERE
    return supervisor.run(path)


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
