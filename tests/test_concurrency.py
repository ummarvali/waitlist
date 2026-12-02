"""AC6: concurrent requests. Each test releases all threads at once through a barrier.

A first version of these tests passed even with the lock removed: CPython's GIL rarely
switches threads inside such short code. Two things make the races reproducible:

* the learner records used here sleep 1 ms per lookup. The service looks learners up
  between its "already enrolled?" / "who is eligible?" checks and its writes, so without
  the lock other requests run inside that gap;
* the interpreter's thread switch interval is cut from 5 ms to 1 microsecond.
"""

from __future__ import annotations

import sys
import threading
import time
from collections.abc import Callable
from typing import Any

import pytest

from tests.conftest import FakeRecords
from waitlist import Outcome


class SlowRecords(FakeRecords):
    def completed_courses(self, learner_id: str) -> frozenset[str] | None:
        time.sleep(0.001)
        return super().completed_courses(learner_id)


@pytest.fixture(autouse=True)
def frequent_thread_switches():
    previous = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    yield
    sys.setswitchinterval(previous)


@pytest.fixture
def records() -> SlowRecords:  # overrides the shared fixture for this module only
    r = SlowRecords()
    r.add("alice", ["CS101"])
    return r


def run_together(calls: list[Callable[[], Any]]) -> list[Any]:
    """Run every call on its own thread, all released at the same moment."""
    barrier = threading.Barrier(len(calls))
    results: list[Any] = [None] * len(calls)
    errors: list[BaseException] = []

    def worker(i: int, call: Callable[[], Any]) -> None:
        barrier.wait()
        try:
            results[i] = call()
        except BaseException as exc:  # surface thread crashes as test failures
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(i, c)) for i, c in enumerate(calls)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors, f"a request raised: {errors[0]!r}"
    return results


def learners(records, n, prefix="l"):
    ids = [f"{prefix}{i:02d}" for i in range(n)]
    for lid in ids:
        records.add(lid, ["CS101"])
    return ids


@pytest.mark.ac6
def test_many_threads_enrolling_into_few_seats(records, make_offering):
    ids = learners(records, 40)
    offering = make_offering(capacity=5)

    outcomes = [r.outcome for r in run_together([lambda i=i: offering.enroll(i) for i in ids])]

    assert outcomes.count(Outcome.ENROLLED) == 5
    assert outcomes.count(Outcome.WAITLISTED) == 35
    assert len(offering.snapshot().enrolled) == 5
    offering.check_invariants()


@pytest.mark.ac6
def test_same_learner_enrolling_concurrently_gets_one_record(records, make_offering):
    offering = make_offering(capacity=5)

    outcomes = [r.outcome for r in run_together([lambda: offering.enroll("alice")] * 30)]

    assert outcomes.count(Outcome.ENROLLED) == 1
    assert outcomes.count(Outcome.ALREADY_ENROLLED) == 29
    assert offering.snapshot().enrolled == ("alice",)


@pytest.mark.ac6
def test_same_drop_sent_concurrently_drops_and_promotes_once(records, make_offering):
    ids = learners(records, 4)
    offering = make_offering(capacity=2)
    for lid in ids:
        offering.enroll(lid)  # l00, l01 enrolled; l02, l03 waiting

    results = run_together([lambda: offering.drop(ids[0])] * 20)

    assert [r.outcome for r in results].count(Outcome.DROPPED) == 1
    assert [r.promoted for r in results if r.promoted] == [(ids[2],)]
    assert offering.snapshot().waitlist == (ids[3],)
    offering.check_invariants()


@pytest.mark.ac6
def test_mixed_drops_and_enrolls_keep_capacity_and_fifo(records, make_offering):
    ids = learners(records, 40)
    offering = make_offering(capacity=10)
    for lid in ids[:20]:
        offering.enroll(lid)  # 10 enrolled, 10 waiting
    calls = [lambda i=i: offering.drop(i) for i in ids[:10]]
    calls += [lambda i=i: offering.enroll(i) for i in ids[20:]]

    run_together(calls)

    snap = offering.snapshot()
    offering.check_invariants()
    assert len(snap.enrolled) == 10
    # The 10 original waiters were queued before every new request, so they get all seats.
    assert set(snap.enrolled) == set(ids[10:20])
    assert set(snap.waitlist) == set(ids[20:])
