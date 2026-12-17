"""Exact simultaneous coverage and row-loss diagnostics on small item sets."""
from itertools import combinations


def _bounded(name, value, upper=None):
    if type(value) is not int or value < 0 or (upper is not None and value > upper):
        raise ValueError(f"invalid {name}: {value!r}")
    return value


def _indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Cover:
    """Index an iterable of rows by the items carried in each row.

    Items are integers in range(size). Each row has a distinct zero-based
    index, even when its contents repeat. Repeated items in a row count once.
    """
    def __init__(self, size, rows):
        self._size = _bounded("size", size)
        columns = [0] * self._size
        count = 0
        for row in rows:
            for item in row:
                columns[_bounded("item", item, self._size-1)] |= 1 << count
            count += 1
        self._columns = tuple(columns)
        self._all = (1 << count) - 1

    def _mask(self, required):
        mask = self._all
        for item in required:
            mask &= self._columns[_bounded("item", item, self._size-1)]
        return mask

    def rows(self, required):
        """Return the sorted row IDs that carry every required item."""
        return tuple(_indices(self._mask(required)))

    def weakest(self, k):
        """Return (first weakest k-set, supporting row IDs)."""
        _bounded("k", k, self._size)
        winner = None
        best = self._all.bit_count() + 1
        for required in combinations(range(self._size), k):
            mask = self._mask(required)
            count = mask.bit_count()
            if count < best:
                winner = (required, mask)
                best = count
                if best == 0:
                    break
        return winner[0], tuple(_indices(winner[1]))

    def failure(self, k, loss=0):
        """First k-set that can lose all support, with rows to remove, or None.

        A prefix with at most loss witnesses certifies every completion.
        Using a stack keeps traversal independent of the recursion limit.
        """
        _bounded("k", k, self._size)
        _bounded("loss", loss)
        stack = [((), self._all, 0)]
        while stack:
            prefix, mask, start = stack.pop()
            need = k - len(prefix)
            if mask.bit_count() <= loss:
                tail = tuple(range(start, start+need))
                return prefix+tail, tuple(_indices(mask & self._mask(tail)))
            if need and start <= self._size-need:
                stack.append((prefix, mask, start+1))
                stack.append((prefix+(start,), mask & self._columns[start], start+1))
        return None
