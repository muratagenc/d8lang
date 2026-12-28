import unittest
from d8lang import atoms

SRC = "probe.py:94 is dead [unverified]; cap 6 per account, 0.5% of runs; not per member. See room.py:269-273."


class AtomsTest(unittest.TestCase):
    def test_extract(self):
        self.assertEqual(atoms.extract(SRC), ["probe.py:94", "[unverified]", "6", "0.5%", "room.py:269-273"])

    def test_guard_makes_keep_rate_one(self):
        enc = "bug probe.py:94 dead"
        self.assertLess(atoms.keep_rate(SRC, enc), 1.0)
        g = atoms.guard(SRC, enc)
        self.assertEqual(atoms.keep_rate(SRC, g), 1.0)
        self.assertTrue(g.endswith("KEEP [unverified] 6 0.5% room.py:269-273"))

    def test_guard_noop_when_complete(self):
        self.assertEqual(atoms.guard(SRC, SRC), SRC)

    def test_negations(self):
        self.assertEqual(atoms.negations("not this, never that, can't"), 3)


if __name__ == "__main__":
    unittest.main()
