"""Regression cases for exported traces, independent of the student models."""

from io import StringIO
import unittest

from check_trace import verify


HEADER = "cycle,tvalid,tready,tdata,tkeep,tlast\n"
TRACE = """7,0,1,,,
8,1,1,C6C5C4C3,F,0
9,1,0,FFFFFFC7,1,1
10,1,0,000000C7,1,1
11,1,1,000000C7,1,1
12,0,0,,,
"""
EXPECTED = bytes.fromhex("c3 c4 c5 c6 c7")


class CaptureTests(unittest.TestCase):
    def test_padding_and_stalls(self):
        self.assertEqual(verify(StringIO(HEADER+TRACE), EXPECTED, 2), (2,2))
        self.assertEqual(verify(StringIO(HEADER+"1,1,1,04030201,F,1\n"), b"\1\2\3\4", 0), (1,0))

    def test_reject_invalid(self):
        for old, new in [
            ("10,1,0", "10,0,0"), ("10,1,0", "10,1,1"), ("10,1,0","11,1,0"),
            ("FFFFFFC7", "FFFFFFC8"), ("C6C5C4C3","C3C4C5C6"),
            ("F,0", "7,0"), ("F,0", "F,1"), ("C7,1,1","C7,2,1"),
            ("C7,1,1","C7,1,0"), ("12,0,0,,,","12,1,1,01,1,1"),
            ("C6C5C4C3", "100000001"), ("8,1,1", "8,X,1")
        ]:
            with self.subTest(change=new), self.assertRaises(ValueError):
                verify(StringIO(HEADER+TRACE.replace(old,new,1)), EXPECTED)
        for text in ("", HEADER, HEADER+TRACE.split("11,")[0], HEADER+TRACE):
            with self.assertRaises(ValueError):
                verify(StringIO(text), EXPECTED, 20)


if __name__ == "__main__":
    unittest.main()
