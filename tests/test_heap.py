import random

import pytest

from binary_heap_scheduler import BinaryHeap


class TestBasicHeapOrdering:
    def test_pop_returns_the_minimum(self):
        heap = BinaryHeap()
        for v in [5, 1, 8, 3]:
            heap.push((v,), v)
        assert heap.pop() == 1

    def test_heap_sort_produces_a_fully_sorted_sequence(self):
        """A stress test: pushing a large shuffled range and popping
        everything must reproduce it in sorted order, exercising
        many sift-up/sift-down operations in combination."""
        rng = random.Random(42)
        values = list(range(200))
        rng.shuffle(values)

        heap = BinaryHeap()
        for v in values:
            heap.push((v,), v)

        result = [heap.pop() for _ in range(200)]
        assert result == sorted(values)

    def test_peek_does_not_remove_the_element(self):
        heap = BinaryHeap()
        heap.push((1,), "a")
        heap.push((2,), "b")
        assert heap.peek() == "a"
        assert len(heap) == 2

    def test_pop_from_empty_heap_raises(self):
        with pytest.raises(IndexError):
            BinaryHeap().pop()

    def test_peek_from_empty_heap_raises(self):
        with pytest.raises(IndexError):
            BinaryHeap().peek()

    def test_len_reflects_the_number_of_elements(self):
        heap = BinaryHeap()
        heap.push((1,), "a")
        heap.push((2,), "b")
        assert len(heap) == 2
        heap.pop()
        assert len(heap) == 1


class TestArbitraryRemoval:
    def test_removing_a_non_minimum_element_preserves_heap_order_for_the_rest(self):
        """The core correctness concern for arbitrary removal: after
        removing something from the MIDDLE of the heap (not the
        root), every remaining pop must still come out in sorted
        order - this is what exercises the index-map bookkeeping
        through a swap during removal."""
        heap = BinaryHeap()
        values = [5, 3, 8, 1, 9, 2, 7]
        for v in values:
            heap.push((v,), v)

        heap.remove(8)

        result = []
        while len(heap):
            result.append(heap.pop())
        assert result == sorted(v for v in values if v != 8)

    def test_removing_the_minimum_via_remove_behaves_like_pop(self):
        heap = BinaryHeap()
        for v in [3, 1, 2]:
            heap.push((v,), v)
        heap.remove(1)
        assert heap.pop() == 2

    def test_removing_a_value_not_in_the_heap_raises(self):
        heap = BinaryHeap()
        heap.push((1,), "a")
        with pytest.raises(KeyError):
            heap.remove("not pushed")

    def test_removing_the_same_value_twice_raises_on_the_second_attempt(self):
        """This is exactly the bug scenario that a stale index-map
        entry (left behind by removal-during-a-swap) would hide: a
        second removal of the same object must cleanly fail, not
        corrupt the heap or crash with an unrelated IndexError."""
        heap = BinaryHeap()
        heap.push((1,), "a")
        heap.push((2,), "b")
        heap.remove("a")
        with pytest.raises(KeyError):
            heap.remove("a")

    def test_removing_many_elements_in_arbitrary_order_still_leaves_a_valid_heap(self):
        rng = random.Random(7)
        values = list(range(50))
        rng.shuffle(values)

        heap = BinaryHeap()
        pushed_objects = []
        for v in values:
            obj = [v]  # a distinct object per value, matching real usage (Task instances)
            heap.push((v,), obj)
            pushed_objects.append(obj)

        rng.shuffle(pushed_objects)
        to_remove = pushed_objects[:20]
        for obj in to_remove:
            heap.remove(obj)

        remaining_values = sorted(obj[0] for obj in pushed_objects[20:])
        popped = []
        while len(heap):
            popped.append(heap.pop()[0])
        assert popped == remaining_values
