import random
import unittest

from twincheck.bisect import NotFound, Search
from twincheck.compare import FAIL, PASS, UNTESTED, judge
from twincheck.scan import fresh_bytes, random_looking


def vals(seed, n=20):
    r = random.Random(seed)
    return ["%032x" % r.getrandbits(128) for _ in range(n)]


class Verdict(unittest.TestCase):
    def test_repeat_fails(self):
        self.assertEqual(judge([vals(1), vals(1)], [vals(2), vals(3)])[0], FAIL)

    def test_shifted_repeat_fails(self):
        a = vals(1, 21)
        self.assertEqual(judge([a[:20], a[1:]], [vals(2), vals(3)])[0], FAIL)

    def test_no_repeat_passes(self):
        self.assertEqual(judge([vals(1), vals(4)], [vals(2), vals(3)])[0], PASS)

    def test_not_tested(self):
        same = vals(9)
        self.assertEqual(judge([same, same], [same, same])[0], UNTESTED)              # fixed in the image
        self.assertEqual(judge([["1", "2"]] * 2, [["3", "4"], ["5", "6"]])[0], UNTESTED)  # too short
        self.assertEqual(judge([["a" * 32] * 3] * 2, [vals(2), vals(3)])[0], UNTESTED)    # constant
        self.assertEqual(judge([[], []], [vals(2), vals(3)])[0], UNTESTED)


class Bisect(unittest.TestCase):
    def search(self, matter, breaks=(), n=5000, run=10, most=900):
        blocks = [(7, 0x1000 + 16 * i, "random") for i in range(n)]
        matter, breaks = {blocks[i] for i in matter}, {blocks[i] for i in breaks}

        def trial(some):
            some = set(some)
            return "broke" if some & breaks else "diverged" if some & matter else "same"
        s = Search(trial, [blocks[i:i + run] for i in range(0, n, run)], most)
        return sorted([(b[1] - 0x1000) // 16 for b in g] for g in s.find()), s

    def test_one_block(self):
        got, s = self.search([1234])
        self.assertEqual(got, [[1234]])
        self.assertEqual(s.checked, 5000)

    def test_group(self):
        self.assertEqual(self.search(range(103, 106))[0], [[103, 104, 105]])

    def test_two_places_and_breakers(self):
        got, s = self.search([10, 11, 4000], breaks=[5, 2000, 4999])
        self.assertEqual(got, [[10, 11], [4000]])
        self.assertEqual(len(s.left_out), 3)
        self.assertEqual(s.checked + len(s.left_out), 5000)

    def test_many_breakers_are_counted_not_hidden(self):
        got, s = self.search([3], breaks=range(500, 5000, 20), most=60)
        self.assertEqual(got, [[3]])
        self.assertLess(s.checked + len(s.left_out), 5000)

    def test_many_breakers_can_all_be_settled(self):
        got, s = self.search([3], breaks=range(500, 1500, 12), n=1500, run=1)
        self.assertEqual((got, len(s.left_out), s.checked), ([[3]], 84, 1416))

    def test_nothing(self):
        with self.assertRaises(NotFound):
            self.search([])


class Scan(unittest.TestCase):
    def test_random_looking(self):
        self.assertTrue(random_looking(bytes.fromhex("9f3ac1d27be04588a61c0ef3725bd994")))
        self.assertFalse(random_looking(b"some plain text!"))
        self.assertFalse(random_looking(bytes(16)))
        old = (624).to_bytes(4, "little") + bytes.fromhex("9f3ac1d27be04588a61c0ef3")
        self.assertEqual(fresh_bytes(old)[:4], old[:4])
        self.assertNotEqual(fresh_bytes(old)[4:], old[4:])
        self.assertFalse(random_looking(bytes.fromhex("9f3ac1d27b5500008f3bc1d27b550000")))


if __name__ == "__main__":
    unittest.main()
