import unittest
import d8lang


class VersionTest(unittest.TestCase):
    def test_version(self):
        self.assertEqual(d8lang.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
