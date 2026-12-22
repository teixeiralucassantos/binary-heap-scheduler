from binary_heap_scheduler import TaskScheduler


class TestScheduling:
    def test_higher_priority_runs_first(self):
        s = TaskScheduler()
        s.schedule("low", priority=1)
        s.schedule("high", priority=10)
        assert s.run_next().payload == "high"

    def test_equal_priority_runs_in_fifo_order(self):
        s = TaskScheduler()
        s.schedule("first", priority=5)
        s.schedule("second", priority=5)
        s.schedule("third", priority=5)
        assert [s.run_next().payload for _ in range(3)] == ["first", "second", "third"]

    def test_mixed_priorities_resolve_correctly(self):
        s = TaskScheduler()
        s.schedule("low", priority=1)
        s.schedule("high-a", priority=10)
        s.schedule("mid", priority=5)
        s.schedule("high-b", priority=10)
        order = [s.run_next().payload for _ in range(4)]
        assert order == ["high-a", "high-b", "mid", "low"]

    def test_len_reflects_pending_task_count(self):
        s = TaskScheduler()
        s.schedule("a")
        s.schedule("b")
        assert len(s) == 2
        s.run_next()
        assert len(s) == 1


class TestCancellation:
    def test_canceling_a_task_removes_it_from_the_schedule(self):
        s = TaskScheduler()
        s.schedule("a", priority=1)
        b = s.schedule("b", priority=5)
        s.schedule("c", priority=3)
        s.cancel(b)

        order = []
        while len(s):
            order.append(s.run_next().payload)
        assert order == ["c", "a"]

    def test_canceling_a_task_twice_raises(self):
        s = TaskScheduler()
        a = s.schedule("a")
        s.cancel(a)
        try:
            s.cancel(a)
            assert False, "expected an error"
        except KeyError:
            pass

    def test_canceling_the_highest_priority_pending_task_promotes_the_next_one(self):
        s = TaskScheduler()
        urgent = s.schedule("urgent", priority=10)
        s.schedule("normal", priority=1)
        s.cancel(urgent)
        assert s.run_next().payload == "normal"
