"""CPU-only host tests. From the repository root use python3 -I -B on this file."""
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import host


class TestScan(unittest.TestCase):
    def replay(self, arm, slot, ids):
        with host.Scan(arm, slot) as scan:
            for offset, token in enumerate([None] + ids):
                if arm == "H":
                    scan.early(offset, token)
                answer = scan.guard(offset, token)
                self.assertEqual(answer, scan.records[-1]["ids"])
        life = scan.lifecycle
        self.assertLessEqual(life["start"], life["opened"])
        self.assertLessEqual(life["opened"], scan.records[0]["send"])
        self.assertLessEqual(scan.records[-1]["received"], life["closing"])
        self.assertLessEqual(life["closing"], life["closed"])
        if arm in ("H", "C"):
            self.assertEqual(scan.proc.returncode, 0)
            self.assertEqual(life["pid"], scan.proc.pid)
            self.assertEqual(scan.channel.fileno(), -1)
        else:
            self.assertIsNone(life["pid"])
        rows = json.loads(json.dumps(scan.records))
        host.validate(arm, slot, rows, ids)
        return rows

    def test_saved(self):
        saved = HERE.parent / "WP-0092/evidence"
        document = (saved / "document-1.json").read_bytes()
        self.assertEqual(sha256(document).hexdigest(), host.history.DOCUMENT)
        for index, n in ((25, 210), (18, 2878)):
            data = (saved / f"output-{index}.json").read_bytes()
            self.assertEqual(sha256(data).hexdigest(), json.loads(document)["outputs"][index-17])
            ids = json.loads(data)["token_ids"]
            self.assertEqual(len(ids), n)
            for arm in "RICH":
                rows = self.replay(arm, index, ids)
                self.assertEqual(sum(bool(r["ids"]) for r in rows), 0)

    def test_positive_and_expiry(self):
        # Reproduce all eight WP-0096 controls with a new instance at each reset.
        p = list(range(100, 134))
        edge = p + [777] + [8] * (1024 - 35 - len(p)) + p
        cases = [(p, []), (p + [777] + p, [777]),
                 (p + [777] + p + [888] + p, [777, 888]),
                 (p + [777] + p + [777] + p, [777]),
                 (edge, [777]), (edge[:35] + [8] + edge[35:], []),
                 ([9] * 1030, [9]), ([], [])]
        for arm in "RICH":
            size = count = 0
            for i, (ids, want) in enumerate(cases):
                rows = self.replay(arm, i, ids)
                self.assertEqual(rows[-1]["ids"], want)
                size += len(rows)
                count += sum(bool(r["ids"]) for r in rows)
            self.assertEqual((size, count), (3398, 2879))

    def test_bad_records(self):
        rows = self.replay("H", 2, [7])
        for changed in (dict(slot=1), dict(offset=True), dict(token=1), dict(token=8),
                        dict(ids=[7]), dict(cpu=-1), dict(begin=rows[0]["begin"]),
                        dict(end=0), dict(received=0), dict(send=0), dict(ready=0),
                        dict(guard=0), dict(polled=0), dict(available=0),
                        dict(received=rows[1]["polled"] + host.LIMIT * 10**9 + 1)):
            with self.assertRaises(ValueError):
                host.validate("H", 2, [rows[0], dict(rows[1], **changed)], [7])
        for arm, ids in (("I", [7]), ("C", [7, 8]), ("H", []), ("H", [1])):
            with self.assertRaises(ValueError):
                host.validate(arm, 2, rows, ids)

    def test_protocol_and_cleanup(self):
        for mistake in ("overlap", "wrong", "unguarded", "missing", "EOS", "stale"):
            with self.assertRaises(ValueError):
                with host.Scan("H", 8) as scan:
                    if mistake == "missing":
                        scan.guard(0, None)
                    scan.early(0, None)
                    if mistake == "overlap":
                        scan.early(0, None)
                    if mistake == "stale":
                        # Corrupt a real reply after receipt, leaving handshake intact.
                        read = host.get
                        with patch.object(host, "get", lambda ch: [7] + read(ch)[1:]):
                            scan.guard(0, None)
                    scan.guard(0, None)
                    scan.early(1, 1 if mistake == "EOS" else 8)
                    if mistake == "wrong":
                        scan.guard(1, 9)
            self.assertIsNotNone(scan.proc.returncode)
            self.assertEqual(scan.channel.fileno(), -1)
            with self.assertRaises(ValueError):
                scan.__enter__()

    def test_real_timeout(self):
        with self.assertRaises(TimeoutError):
            with host.Scan("C", 5) as scan:
                # Only stop the private child and wait for the stop before dispatch.
                os.kill(scan.proc.pid, signal.SIGSTOP)
                info = os.waitid(os.P_PID, scan.proc.pid, os.WSTOPPED)
                self.assertEqual(info.si_status, signal.SIGSTOP)
                scan.guard(0, None)
        self.assertEqual(scan.proc.returncode, -signal.SIGKILL)
        self.assertEqual(scan.channel.fileno(), -1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
