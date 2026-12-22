# binary-heap-scheduler

A priority task scheduler backed by a binary min-heap implemented
entirely from scratch on a plain Python list - no `heapq` - with
arbitrary-element removal, which is exactly what canceling an
already-scheduled task needs.

## Decisions worth knowing

- **An index map tracks every element's current array position**,
  updated on every swap, so removing an arbitrary element (not just
  the minimum) runs in O(log n) instead of a linear scan to find it
  first.
- **A real bug, found by smoke-testing before any test was written:
  deleting the removed value's index-map entry had to move to AFTER
  the swap with the last element, not before.** `_swap` re-records
  the position of *both* elements it swaps - including the one about
  to be discarded, which still briefly occupies the last slot during
  the swap. Deleting that entry first, then swapping, let the swap
  silently write it right back, leaving a stale index pointing at
  memory that no longer held that element. A second removal of the
  same object then corrupted the heap with a raw `IndexError`
  instead of cleanly reporting "not present." Fixed by reordering:
  swap and pop first, then delete the index-map entry.
- **When the element moved into a vacated slot needs reordering,
  both `_sift_up` and `_sift_down` are tried.** It could need to go
  either direction depending on what was there before - trying both
  is correct and cheap, since whichever direction doesn't apply
  exits immediately without doing any work.
- **A strictly increasing sequence number breaks ties between equal
  priorities (FIFO) and also means the heap's sort key never falls
  back to comparing `Task` objects directly**, which have no
  ordering defined and would raise `TypeError` on a tie.

## Usage

```python
from binary_heap_scheduler import TaskScheduler

scheduler = TaskScheduler()
scheduler.schedule("send-outage-alert", priority=100)
urgent = scheduler.schedule("stale-job", priority=50)
scheduler.cancel(urgent)   # pulled before it ever runs

scheduler.run_next().payload   # "send-outage-alert"
```

## Tests

`pytest` (18 tests) plus an end-to-end demo: a 500-element heap-sort
stress test with 150 arbitrary mid-flight removals confirming the
rest still pop out fully sorted, and a realistic job-scheduler
scenario (an urgent alert preempting normal jobs, FIFO tie-breaking,
and cancellation promoting the next job).

- `test_removing_the_same_value_twice_raises_on_the_second_attempt`
  is the direct regression coverage for the swap-order bug described
  above - it's exactly the scenario that bug corrupted.
- `test_removing_many_elements_in_arbitrary_order_still_leaves_a_valid_heap`
  is a smaller, unit-test-scale version of the demo's stress test.

## Known limitations

- No `decrease_key`/`increase_key` operation to change a pending
  task's priority in place - canceling and rescheduling is the only
  way to change priority once a task is in the heap.
- Not thread-safe: concurrent `schedule`/`run_next`/`cancel` calls
  from multiple threads could race on the heap's internal list and
  index map, with no lock guarding them.
- The index map keys on `id(value)`, so a removed task's Python
  object must stay alive and never be garbage-collected and have its
  memory address reused for another live object while cancellation
  might still reference it - true for ordinary, normally-referenced
  `Task` objects, but worth knowing if values are generated and
  discarded unusually aggressively.
