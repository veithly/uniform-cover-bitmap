# Uniform cover bitmap

Suppose several depots each stock a subset of your spare parts. Can every
two-part order be filled by **one** depot? What if an arbitrary depot closes?
The index finds the first vulnerable order and the exact depots whose closure
would leave it without support.

```python
>>> from uniform_cover_bitmap import Cover
>>> stock = Cover(3, [(0, 1), (1, 2), (0, 2), (0, 1)])
>>> stock.rows([0, 1])
(0, 3)
>>> stock.failure(2) is None
True
>>> stock.failure(2, loss=1)
((0, 2), (2,))
>>> stock.weakest(2)
((0, 2), (2,))

```

Items are numbered from 0 to size minus 1. Rows have distinct zero-based
positions; duplicate items in a row are ignored. Invalid item IDs, sizes,
losses and subset sizes raise ValueError. Both diagnostics break ties in
lexicographic order. A subset of size zero is supported by every row.

Each column is an integer bitmap of rows. Intersecting required columns
gives exactly the possible single-row suppliers. The failure search can
finish early: extending an order never adds suppliers. The weakest search
visits up to binomial(size, k) subsets with at most k bitmap intersections
each. Use this for modest item counts, potentially with many more rows.

Python 3.10+, standard library only. Run
`python -m unittest -q` and `python -m doctest README.md`. MIT license.
