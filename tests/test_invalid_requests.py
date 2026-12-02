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
