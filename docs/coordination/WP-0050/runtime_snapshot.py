"""Use the verified stock interpreter metadata probe from the preceding study."""
import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "WP-0049/runtime_snapshot.py"), run_name="__main__")
