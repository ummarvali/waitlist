"""AC6: a first concurrency check. Step 5 strengthens these."""

import threading

import pytest

from waitlist import Outcome


@pytest.mark.ac6
def test_concurrent_enrolls_never_exceed_capacity(records, make_offering):
    ids = [f"l{i:02d}" for i in range(40)]
    for lid in ids:
        records.add(lid, ["CS101"])
    offering = make_offering(capacity=5)
    barrier = threading.Barrier(len(ids))
    results = []

    def worker(lid):
        barrier.wait()
        results.append(offering.enroll(lid).outcome)

    threads = [threading.Thread(target=worker, args=(lid,)) for lid in ids]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert results.count(Outcome.ENROLLED) == 5
    assert results.count(Outcome.WAITLISTED) == 35
