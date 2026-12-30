"""Independent scalar enumeration and boundary controls for bytes119."""
from collections import Counter
from itertools import product
from pathlib import Path
import runpy
import unittest

classify = runpy.run_path(str(Path(__file__).with_name("bytes119.py")))["classify"]


class Boundary(unittest.TestCase):
    def test_unsupported(self):
        for obj in (None, "", "Ĥ", "\ufffd", 227, b"", bytearray(b"\x82"), memoryview(b"1")):
            self.assertEqual(classify(obj, True), "unknown")
        for closed in (False, 1, None, "closed", [], b"1"):
            for value in (b"\x82", b"\n", b"<FORK>", b"\xff"):
                self.assertEqual(classify(value, closed), "unknown")

    def test_syntax_is_separate(self):
        for s in ("\x00", "\n", "\u00a0", "\u2003", "６", "٦", "\ufffd", " (", "<FORK>"):
            self.assertEqual(classify(s.encode(), True), "complete")
        for head, suffix in ((b"\xc2", b"\xa0"), (b"\xd9", b"\xa6"),
                             (b"\xef\xbc", b"\x96"), (b"\xe2\x80", b"\x83")):
            s = (head + suffix).decode()
            self.assertTrue(s.isspace() or s.isdecimal())
            self.assertEqual(classify(head, True), "unknown")
            self.assertEqual(classify(suffix, True), "impossible")
            self.assertEqual(classify(head + suffix, True), "complete")

    def test_false_boundaries(self):
        for b in (b"\xed\xa0", b"\xf4\x90", b"\xe0\x9f", b"\xf0\x8f", b"\xc0\x80",
                  b"\xf5", b"\xe2\x82,", b"\xf1\x82\xbf\xc0", b"\x82"):
            for prefix in (b"", b" ", "６".encode()):
                for suffix in (b"", b"1", b"\x80\x80"):
                    self.assertEqual(classify(prefix + b + suffix, True), "impossible")
        self.assertEqual(classify(b"\xc2\x82", True), "complete")
        self.assertEqual(classify(b"\x82", False), "unknown")
        for k in range(256):
            self.assertEqual(classify(b",\x82" + bytes([k]), True), "impossible")

    def test_all_scalars_and_first_two_bytes(self):
        # Enumerate UTF-8 via the encoder. No decoder buffering or error strings.
        partial = set()
        count = 0
        for n in range(0x110000):
            if 0xD800 <= n <= 0xDFFF:
                continue
            data = chr(n).encode()
            if classify(data, True) != "complete":
                self.fail(f"valid scalar {data!r}")
            for i in range(1, len(data)):
                partial.add(data[:i])
            count += 1
        self.assertEqual(count, 1112064)
        for prefix in partial:
            self.assertEqual(classify(prefix, True), "unknown", prefix)
        for size in (1, 2):
            counts = Counter()
            for pair in product(range(256), repeat=size):
                data = bytes(pair)
                try:
                    data.decode("utf8", "strict")
                    expected = "complete"
                except UnicodeDecodeError as exc:
                    expected = "unknown" if data[exc.start:] in partial else "impossible"
                result = classify(data, True)
                self.assertEqual(result, expected, data)
                counts[result] += 1
            if size == 1:
                self.assertEqual(counts, {"complete": 128, "unknown": 51, "impossible": 77})


if __name__ == "__main__":
    unittest.main(verbosity=2)
