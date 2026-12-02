"""AC3 and the promotion side of AC4 (policy: skip and KEEP, DESIGN.md section 4)."""

from collections import Counter
from datetime import timedelta

import pytest

from tests.conftest import PREREQ, FakeRecords, fill
from waitlist import CourseOffering, Outcome


@pytest.mark.ac3
def test_drop_with_empty_waitlist_opens_a_seat(offering):
    offering.enroll("alice")
    result = offering.drop("alice")
    assert result.outcome is Outcome.DROPPED
    assert result.promoted == ()
    assert offering.snapshot().enrolled == ()


@pytest.mark.ac3
def test_drop_promotes_earliest_waitlisted_learner(offering):
    full = fill(offering)
    result = full.drop("bob")
    assert result.promoted == ("carol",)
    assert full.snapshot().enrolled == ("alice", "carol")
    assert full.snapshot().waitlist == ("dave", "erin")


@pytest.mark.ac3
def test_successive_drops_promote_in_fifo_order(offering):
    full = fill(offering)
    promoted = [full.drop(n).promoted for n in ("alice", "bob", "carol")]
    assert promoted == [("carol",), ("dave",), ("erin",)]


@pytest.mark.ac3
def test_events_record_drop_then_promotion_in_order(offering):
    full = fill(offering)
    full.drop("alice")
    tail = [(e.kind, e.learner_id) for e in full.events()][-2:]
    assert tail == [("DROPPED", "alice"), ("PROMOTED", "carol")]
    seqs = [e.seq for e in full.events()]
    assert seqs == list(range(1, len(seqs) + 1))


@pytest.mark.ac4
def test_ineligible_learner_at_front_is_skipped_and_keeps_place(records, offering):
    full = fill(offering)
    records.revoke("carol", "CS101")
    result = full.drop("alice")
    assert result.promoted == ("dave",)
    assert full.snapshot().waitlist == ("carol", "erin")
    skips = [e for e in full.events() if e.kind == "SKIPPED_INELIGIBLE"]
    assert [(e.learner_id, e.detail) for e in skips] == [("carol", "missing CS101")]


@pytest.mark.ac4
def test_kept_learner_is_promoted_first_once_eligible_again(records, offering):
    full = fill(offering)
    records.revoke("carol", "CS101")
    full.drop("alice")  # dave promoted, carol kept at front
    records.grant("carol", "CS101")
    assert full.drop("bob").promoted == ("carol",)


@pytest.mark.ac4
def test_seat_stays_open_when_everyone_waiting_is_ineligible(records, offering):
    full = fill(offering)
    for name in ("carol", "dave", "erin"):
        records.revoke(name, "CS101")
    result = full.drop("alice")
    assert result.promoted == ()
    snap = full.snapshot()
    assert snap.enrolled == ("bob",)
    assert snap.waitlist == ("carol", "dave", "erin")


@pytest.mark.ac4
def test_waiter_who_regains_eligibility_beats_newcomer_to_free_seat(records, offering):
    full = fill(offering)
    for name in ("carol", "dave", "erin"):
        records.revoke(name, "CS101")
    full.drop("alice")  # seat stays open
    records.grant("dave", "CS101")
    result = full.enroll("frank")  # fill runs first: dave takes the seat
    assert "dave" in full.snapshot().enrolled
    assert result.outcome is Outcome.WAITLISTED


@pytest.mark.ac4
def test_waiting_ineligible_learner_asking_again_keeps_position(records, offering):
    full = fill(offering)
    records.revoke("dave", "CS101")
    result = full.enroll("dave")
    assert result.outcome is Outcome.ALREADY_WAITLISTED
    assert result.position == 2


@pytest.mark.ac3
def test_drop_reports_every_learner_it_promotes_including_one_owed(records, offering):
    # Step 8 finding B1. carol and dave wait while ineligible, so alice's seat stays open.
    for name in ("alice", "bob", "carol", "dave"):
        offering.enroll(name)
    for name in ("carol", "dave"):
        records.revoke(name, "CS101")
    offering.drop("alice")
    for name in ("carol", "dave"):
        records.grant(name, "CS101")
    result = offering.drop("bob")  # carol takes the open seat, dave takes bob's
    assert result.promoted == ("carol", "dave")
    assert result.message == "bob dropped CS201. carol, dave promoted from the waitlist."


@pytest.mark.ac3
def test_enroll_reports_a_promotion_it_triggered(records, offering):
    # Step 8 finding B1, on the enroll path.
    for name in ("alice", "bob", "carol"):
        offering.enroll(name)
    records.revoke("carol", "CS101")
    offering.drop("alice")  # seat stays open
    records.grant("carol", "CS101")
    result = offering.enroll("dave")
    assert result.outcome is Outcome.WAITLISTED
    assert result.promoted == ("carol",)
    assert result.message.endswith(" carol promoted from the waitlist.")


@pytest.mark.ac3
def test_enrolled_learner_missing_from_records_can_still_drop(records, offering):
    # Step 8 finding B2: dropping needs the enrollment, not the learner's record.
    full = fill(offering)
    records.remove("alice")
    result = full.drop("alice")
    assert result.outcome is Outcome.DROPPED
    assert result.promoted == ("carol",)
    assert full.snapshot().enrolled == ("bob", "carol")


class CountingRecords(FakeRecords):
    def __init__(self) -> None:
        super().__init__()
        self.calls: Counter[str] = Counter()

    def completed_courses(self, learner_id: str) -> frozenset[str] | None:
        self.calls[learner_id] += 1
        return super().completed_courses(learner_id)


@pytest.mark.ac3
def test_each_request_looks_each_learner_up_at_most_once():
    # The records system is external and may be slow: one lookup per learner per request.
    records = CountingRecords()
    for name in ("alice", "bob", "carol", "dave", "erin"):
        records.add(name, [PREREQ])
    offering = CourseOffering("CS201", 2, records, [PREREQ])
    for name in ("alice", "bob", "carol", "dave"):
        records.calls.clear()
        offering.enroll(name)
        assert max(records.calls.values()) == 1, records.calls
    records.revoke("carol", PREREQ)
    records.calls.clear()
    assert offering.drop("alice").promoted == ("dave",)  # carol skipped and logged
    assert max(records.calls.values()) == 1, records.calls


@pytest.mark.ac3
def test_events_carry_utc_timestamps_in_order(offering):
    full = fill(offering)
    full.drop("alice")
    stamps = [e.at for e in full.events()]
    assert all(t.tzinfo is not None and t.utcoffset() == timedelta(0) for t in stamps)
    assert stamps == sorted(stamps)
