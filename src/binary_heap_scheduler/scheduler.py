"""A priority task scheduler built on the from-scratch BinaryHeap:
higher priority runs first, equal priorities run in submission
order (FIFO), and a scheduled-but-not-yet-run task can be canceled
directly."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any

from .heap import BinaryHeap

__all__ = ["Task", "TaskScheduler"]


@dataclass
class Task:
    id: int
    payload: Any
    priority: int


class TaskScheduler:
    def __init__(self) -> None:
        self._heap: BinaryHeap[Task] = BinaryHeap()
        self._id_counter = itertools.count(1)
        # A strictly increasing sequence number breaks ties between
        # equal priorities deterministically (FIFO), and - just as
        # important - it also means the heap's sort key never needs
        # to fall back to comparing Task objects directly, which
        # have no ordering defined and would raise TypeError on a tie.
        self._seq_counter = itertools.count()

    def schedule(self, payload: Any, priority: int = 0) -> Task:
        task = Task(id=next(self._id_counter), payload=payload, priority=priority)
        # Negate priority so the max-priority task sorts first in a
        # min-heap.
        self._heap.push((-priority, next(self._seq_counter)), task)
        return task

    def cancel(self, task: Task) -> None:
        self._heap.remove(task)

    def run_next(self) -> Task:
        return self._heap.pop()

    def peek_next(self) -> Task:
        return self._heap.peek()

    def __len__(self) -> int:
        return len(self._heap)
