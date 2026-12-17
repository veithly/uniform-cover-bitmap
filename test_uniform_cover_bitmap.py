from itertools import combinations
import random
import unittest

from uniform_cover_bitmap import Cover


class Checks(unittest.TestCase):
    def test_duplicates(self):
        c = Cover(3, [(2, 1, 2), (1, 2), (0,)])
        self.assertEqual(c.rows([1, 2]), (0, 1))
        self.assertEqual(c.rows([1, 1]), (0, 1))
        self.assertEqual(c.weakest(1), ((0,), (2,)))
        self.assertEqual(c.failure(2), ((0, 1), ()))

    def test_empty(self):
        self.assertEqual(Cover(0, []).weakest(0), ((), ()))
        self.assertIsNone(Cover(0, [()]).failure(0))
        self.assertEqual(Cover(4, []).failure(3), ((0, 1, 2), ()))
        self.assertEqual(Cover(3, [(), ()]).rows(()), (0, 1))

    def test_invalid(self):
        for bad in (True, 1.0, -1, "1"):
            with self.assertRaises(ValueError):
                Cover(bad, [])
            with self.assertRaises(ValueError):
                Cover(4, [[bad]])
        c = Cover(2, [])
        for fn in (lambda: c.failure(3), lambda: c.failure(1, -1),
                   lambda: c.rows([1, 2]), lambda: c.weakest(False)):
            with self.assertRaises(ValueError):
                fn()

    def test_word_boundary(self):
        c = Cover(3, ((0, 1, 2) if i%63==0 else (0,) for i in range(370)))
        self.assertEqual(c.rows([2, 1]), tuple(range(0,370,63)))
        self.assertIsNone(c.failure(3,5))
        self.assertIsNotNone(c.failure(3,6))

    def test_direct_comparison(self):
        rng = random.Random(378)
        for _ in range(300):
            n = rng.randrange(9)
            rows = [{i for i in range(n) if rng.randrange(3)}
                    for _ in range(rng.randrange(21))]
            c = Cover(n, iter(rows))
            for k in range(n+1):
                direct = [(items,tuple(i for i,row in enumerate(rows) if set(items)<=row))
                          for items in combinations(range(n), k)]
                self.assertEqual(c.weakest(k), min(direct,key=lambda x:len(x[1])))
                for items,ids in direct:
                    self.assertEqual(c.rows(items), ids)
                for loss in (0,1,2,4,13):
                    expected=next((x for x in direct if len(x[1])<=loss),None)
                    self.assertEqual(c.failure(k,loss),expected)


if __name__ == "__main__":
    unittest.main()
