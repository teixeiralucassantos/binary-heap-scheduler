"""A binary min-heap implemented from scratch on a plain Python
list (no `heapq`), supporting arbitrary-element removal by tracking
each element's current array position as it moves - the operation a
scheduler needs to cancel an already-scheduled task without
rebuilding the whole heap."""

from __future__ import annotations

from typing import Generic, TypeVar

__all__ = ["BinaryHeap"]

T = TypeVar("T")


class BinaryHeap(Generic[T]):
    def __init__(self) -> None:
        self._items: list[tuple[tuple, T]] = []  # (sort_key, value)
        # Maps each value's identity to its current index in
        # _items - kept in sync on every swap, which is what makes
        # removing an arbitrary (not just the minimum) element
        # possible in O(log n) instead of a linear scan.
        self._index_of: dict[int, int] = {}

    def __len__(self) -> int:
        return len(self._items)

    def _swap(self, i: int, j: int) -> None:
        self._items[i], self._items[j] = self._items[j], self._items[i]
        self._index_of[id(self._items[i][1])] = i
        self._index_of[id(self._items[j][1])] = j

    def _sift_up(self, i: int) -> None:
        while i > 0:
            parent = (i - 1) // 2
            if self._items[i][0] < self._items[parent][0]:
                self._swap(i, parent)
                i = parent
            else:
                break

    def _sift_down(self, i: int) -> None:
        n = len(self._items)
        while True:
            left, right = 2 * i + 1, 2 * i + 2
            smallest = i
            if left < n and self._items[left][0] < self._items[smallest][0]:
                smallest = left
            if right < n and self._items[right][0] < self._items[smallest][0]:
                smallest = right
            if smallest == i:
                break
            self._swap(i, smallest)
            i = smallest

    def push(self, sort_key: tuple, value: T) -> None:
        self._items.append((sort_key, value))
        index = len(self._items) - 1
        self._index_of[id(value)] = index
        self._sift_up(index)

    def peek(self) -> T:
        if not self._items:
            raise IndexError("peek from an empty heap")
        return self._items[0][1]

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from an empty heap")
        return self._remove_at(0)

    def remove(self, value: T) -> None:
        """Removes a specific, already-pushed value from anywhere
        in the heap - not just the minimum - which is exactly what
        canceling an arbitrary scheduled task needs."""
        index = self._index_of.get(id(value))
        if index is None:
            raise KeyError("value is not present in the heap")
        self._remove_at(index)

    def _remove_at(self, index: int) -> T:
        last_index = len(self._items) - 1
        _, removed_value = self._items[index]

        if index != last_index:
            # _swap re-records BOTH swapped elements' positions in
            # _index_of, including removed_value's (now at
            # last_index) - so the removed value's entry must be
            # deleted AFTER the swap, never before, or this very
            # swap would silently put it right back.
            self._swap(index, last_index)
            self._items.pop()
            del self._index_of[id(removed_value)]
            if index < len(self._items):
                # The element moved into `index` might need to go
                # either direction: it could be smaller than its new
                # parent (sift up) or larger than a child (sift
                # down) - trying both is correct and cheap, since at
                # most one of them actually does any work.
                self._sift_up(index)
                self._sift_down(index)
        else:
            self._items.pop()
            del self._index_of[id(removed_value)]

        return removed_value
