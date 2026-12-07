"""AC5: invalid requests and duplicate drops are clear and corrupt nothing."""

import pytest

from tests.conftest import FakeRecords, fill
from waitlist import CourseOffering, Outcome


def _state(offering):
    return offering.snapshot(), offering.events()


@pytest.mark.ac5
@pytest.mark.parametrize("bad_id", ["", "   ", None, 42])
def test_invalid_id_on_enroll_is_rejected_and_changes_nothing(offering, bad_id):
    full = fill(offering)
    before = _state(full)
    assert full.enroll(bad_id).outcome is Outcome.INVALID_REQUEST
    assert _state(full) == before


@pytest.mark.ac5
@pytest.mark.parametrize("bad_id", ["", None])
def test_invalid_id_on_drop_is_rejected_and_changes_nothing(offering, bad_id):
    full = fill(offering)
    before = _state(full)
    assert full.drop(bad_id).outcome is Outcome.INVALID_REQUEST
    assert _state(full) == before


@pytest.mark.ac5
def test_unknown_learner_is_rejected(offering):
    full = fill(offering)
    before = _state(full)
    assert full.enroll("ghost").outcome is Outcome.UNKNOWN_LEARNER
    assert full.drop("ghost").outcome is Outcome.UNKNOWN_LEARNER
    assert _state(full) == before


@pytest.mark.ac5
def test_repeated_drop_is_rejected_and_promotes_nobody_else(offering):
    full = fill(offering)
    full.drop("alice")  # carol promoted
    before = _state(full)
    result = full.drop("alice")
    assert result.outcome is Outcome.NOT_ENROLLED
    assert result.promoted == ()
    assert _state(full) == before


@pytest.mark.ac5
def test_drop_of_waitlisted_learner_is_rejected(offering):
    full = fill(offering)
    before = _state(full)
    assert full.drop("dave").outcome is Outcome.NOT_ENROLLED
    assert _state(full) == before


@pytest.mark.ac5
def test_drop_by_waiting_learner_owed_a_seat_is_rejected_and_keeps_the_seat(records, make_offering):
    # Reviewer's sequence: bob waits, is passed over when a seat opens, regains the
    # prerequisite, then asks to drop. Whether he can drop is decided by his state when
    # the request starts (waiting, so NOT_ENROLLED, DESIGN.md A6); the seat he is owed is
    # still given to him, not taken away by his own rejected drop.
    offering = make_offering(capacity=1)
    offering.enroll("alice")
    offering.enroll("bob")
    records.revoke("bob", "CS101")
    offering.drop("alice")  # bob passed over, keeps his place
    records.grant("bob", "CS101")
    result = offering.drop("bob")
    assert result.outcome is Outcome.NOT_ENROLLED
    assert result.promoted == ("bob",)
    assert offering.snapshot().enrolled == ("bob",)
    assert [e.kind for e in offering.events()][-1] == "PROMOTED"


@pytest.mark.ac5
def test_rejected_enrolls_leave_state_unchanged(offering):
    full = fill(offering)
    before = _state(full)
    full.enroll("alice")  # already enrolled
    full.enroll("carol")  # already waitlisted
    full.enroll("nina")  # prerequisite not met
    assert _state(full) == before


@pytest.mark.ac5
@pytest.mark.parametrize("capacity", [0, -1, 1.5, True])
def test_invalid_capacity_is_refused(capacity):
    with pytest.raises(ValueError):
        CourseOffering("CS201", capacity, FakeRecords())


@pytest.mark.ac5
def test_blank_course_id_is_refused():
    with pytest.raises(ValueError):
        CourseOffering("  ", 2, FakeRecords())


@pytest.mark.ac5
def test_a_single_string_as_prerequisites_is_refused(records):
    # Step 8 finding B4: "CS101" would otherwise become the prerequisites C, S, 1 and 0.
    with pytest.raises(ValueError, match="prerequisites"):
        CourseOffering("CS201", 1, records, "CS101")


class FailingRecords(FakeRecords):
    """Records system that fails for one learner while `down` is set."""

    def __init__(self) -> None:
        super().__init__()
        self.down = False
        self.failing_for = ""

    def completed_courses(self, learner_id: str) -> frozenset[str] | None:
        if self.down and learner_id == self.failing_for:
            raise ConnectionError("records system unavailable")
        return super().completed_courses(learner_id)


def _failing_offering(capacity: int = 1) -> tuple[FailingRecords, CourseOffering]:
    records = FailingRecords()
    for name in ("alice", "bob", "carol"):
        records.add(name, ["CS101"])
    return records, CourseOffering("CS201", capacity, records, ["CS101"])


# Not an acceptance criterion: a records outage is not an invalid request. These tests pin
# the behaviour LIMITATIONS 2 states: the request raises and leaves no change behind.


def test_records_failure_during_drop_undoes_the_drop():
    records, offering = _failing_offering()
    offering.enroll("alice")
    offering.enroll("bob")  # waiting
    before = _state(offering)
    records.down, records.failing_for = True, "bob"  # fill fails looking bob up
    with pytest.raises(ConnectionError):
        offering.drop("alice")
    assert _state(offering) == before
    records.down = False
    assert offering.drop("alice").promoted == ("bob",)  # the retry works
    offering.check_invariants()


def test_records_failure_after_an_owed_promotion_undoes_the_promotion():
    records, offering = _failing_offering(capacity=2)
    records.add("dave", ["CS101"])
    records.add("erin", ["CS101"])
    for name in ("alice", "dave", "bob", "carol"):  # bob and carol wait
        offering.enroll(name)
    records.revoke("bob", "CS101")
    records.revoke("carol", "CS101")
    offering.drop("alice")
    offering.drop("dave")  # two free seats; nobody waiting is eligible, both kept
    records.grant("bob", "CS101")
    records.grant("carol", "CS101")  # both are now owed a seat
    before = _state(offering)
    records.down, records.failing_for = True, "carol"  # fill promotes bob, then fails
    with pytest.raises(ConnectionError):
        offering.enroll("erin")
    assert _state(offering) == before
    records.down = False
    result = offering.enroll("erin")
    assert result.promoted == ("bob", "carol")
    assert result.outcome is Outcome.WAITLISTED
    offering.check_invariants()
