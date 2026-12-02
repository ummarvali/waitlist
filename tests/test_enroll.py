"""AC1, AC2 and the enroll side of AC4."""

import pytest

from tests.conftest import fill
from waitlist import Outcome


@pytest.mark.ac1
def test_enroll_succeeds_when_capacity_remains(offering):
    result = offering.enroll("alice")
    assert result.outcome is Outcome.ENROLLED
    assert offering.snapshot().enrolled == ("alice",)


@pytest.mark.ac1
def test_every_seat_fills_before_anyone_waits(offering):
    assert [offering.enroll(n).outcome for n in ("alice", "bob")] == [Outcome.ENROLLED] * 2
    assert offering.snapshot().waitlist == ()


@pytest.mark.ac1
def test_all_listed_prerequisites_are_required(records, make_offering):
    records.add("half", ["CS101"])
    records.add("both", ["CS101", "MATH101"])
    offering = make_offering(prerequisites=("CS101", "MATH101"))
    assert offering.enroll("half").outcome is Outcome.PREREQUISITE_NOT_MET
    assert offering.enroll("both").outcome is Outcome.ENROLLED


@pytest.mark.ac1
def test_offering_without_prerequisites_admits_any_known_learner(make_offering):
    offering = make_offering(prerequisites=())
    assert offering.enroll("nina").outcome is Outcome.ENROLLED


@pytest.mark.ac2
def test_full_course_waitlists_eligible_learner(offering):
    offering.enroll("alice")
    offering.enroll("bob")
    result = offering.enroll("carol")
    assert result.outcome is Outcome.WAITLISTED
    assert result.position == 1
    assert offering.snapshot().waitlist == ("carol",)


@pytest.mark.ac2
def test_waitlist_order_follows_request_order(offering):
    full = fill(offering)
    assert full.snapshot().waitlist == ("carol", "dave", "erin")


@pytest.mark.ac2
def test_duplicate_enroll_creates_no_second_record(offering):
    offering.enroll("alice")
    result = offering.enroll("alice")
    assert result.outcome is Outcome.ALREADY_ENROLLED
    assert offering.snapshot().enrolled == ("alice",)


@pytest.mark.ac2
def test_duplicate_waitlist_request_keeps_original_position(offering):
    full = fill(offering)
    result = full.enroll("carol")
    assert result.outcome is Outcome.ALREADY_WAITLISTED
    assert result.position == 1
    assert full.snapshot().waitlist == ("carol", "dave", "erin")


@pytest.mark.ac2
def test_enrolled_learner_asking_again_when_full_is_not_waitlisted(offering):
    offering.enroll("alice")
    offering.enroll("bob")
    assert offering.enroll("alice").outcome is Outcome.ALREADY_ENROLLED
    assert offering.snapshot().waitlist == ()


@pytest.mark.ac4
def test_prerequisite_failure_with_free_seat(offering):
    result = offering.enroll("nina")
    assert result.outcome is Outcome.PREREQUISITE_NOT_MET
    assert "CS101" in result.message
    assert offering.snapshot().enrolled == ()


@pytest.mark.ac4
def test_prerequisite_failure_when_full_does_not_waitlist(offering):
    offering.enroll("alice")
    offering.enroll("bob")
    assert offering.enroll("nina").outcome is Outcome.PREREQUISITE_NOT_MET
    assert offering.snapshot().waitlist == ()


@pytest.mark.ac1
def test_course_ids_from_records_are_trimmed_like_prerequisites(records, offering):
    # Step 8 finding B3: " CS101 " and "CS101" are the same course on both sides.
    records.add("yan", [" CS101 "])
    assert offering.enroll("yan").outcome is Outcome.ENROLLED


@pytest.mark.ac2
def test_learner_who_dropped_can_enroll_again_and_joins_the_back(offering):
    # "A learner may enroll only once" is read as one active record at a time (DESIGN §6).
    full = fill(offering)
    full.drop("alice")  # carol promoted
    result = full.enroll("alice")
    assert result.outcome is Outcome.WAITLISTED
    assert full.snapshot().waitlist == ("dave", "erin", "alice")
    assert full.snapshot().enrolled.count("alice") == 0
