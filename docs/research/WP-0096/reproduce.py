"""Reproduce the opened evidence offline. No writes to the frozen records."""
from pathlib import Path
import json
import resource
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import history
import judge

CHALLENGE = HERE / "challenge"
EVIDENCE = HERE / "evidence"
COORD = HERE.parents[1] / "coordination/WP-0096"


def limit():
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))


def verify_reference():
    seal = json.loads((COORD / "seal.json").read_bytes())
    expected = {"README.md", "cases.json", "answers.json", "oracle.py"}
    judge.require(seal["files"].keys() == expected, "file inventory")
    for name, checksum in seal["files"].items():
        judge.require(judge.digest((CHALLENGE / name).read_bytes()) == checksum, "challenge drift")
    subprocess.run([sys.executable, "-I", "-B", "-S", str(CHALLENGE / "oracle.py")],
                   check=True, preexec_fn=limit, timeout=150)


def main():
    verify_reference()
    saved = EVIDENCE / "predictions.jsonl"
    judge.require(judge.digest(saved.read_bytes()) ==
                  json.loads((COORD / "prediction.json").read_bytes())["sha256"], "prediction drift")
    data = judge.score(CHALLENGE, saved, replay=True)
    judge.require(judge.encoded(data) == (EVIDENCE / "scores.json").read_bytes(), "scoring drift")
    judge.require(history.replay() == json.loads((EVIDENCE / "history.json").read_bytes()),
                  "host replay drift")
    print(json.dumps(data["summary"], sort_keys=True))
    print("Separators", data["strict_rank_separators"], "numeric gate", data["numeric_gate"])
    print("Verified reference, all schedules and saved CPU decisions.")


if __name__ == "__main__":
    main()
