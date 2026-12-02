"""Shared fixtures. Every offering a test creates is checked for invariants afterwards."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator

import pytest

from waitlist import CourseOffering

PREREQ = "CS101"


class FakeRecords:
    """In-test stand-in for the student-records system (implements LearnerRecords)."""

    def __init__(self) -> None:
        self._completed: dict[str, set[str]] = {}

    def add(self, learner_id: str, courses: Iterable[str] = ()) -> None:
        self._completed.setdefault(learner_id, set()).update(courses)

    def grant(self, learner_id: str, course: str) -> None:
        self._completed[learner_id].add(course)

    def revoke(self, learner_id: str, course: str) -> None:
        self._completed[learner_id].discard(course)

    def remove(self, learner_id: str) -> None:
        del self._completed[learner_id]

    def completed_courses(self, learner_id: str) -> frozenset[str] | None:
        courses = self._completed.get(learner_id)
        return None if courses is None else frozenset(courses)


@pytest.fixture
def records() -> FakeRecords:
    r = FakeRecords()
    for name in ("alice", "bob", "carol", "dave", "erin", "frank"):
        r.add(name, [PREREQ])
    r.add("nina")  # known learner without the prerequisite
    return r


@pytest.fixture
def make_offering(
    request: pytest.FixtureRequest, records: FakeRecords
) -> Iterator[Callable[..., CourseOffering]]:
    created: list[CourseOffering] = []

    def _make(capacity: int = 2, prerequisites: Iterable[str] = (PREREQ,)) -> CourseOffering:
        offering = CourseOffering("CS201", capacity, records, prerequisites)
        created.append(offering)
        return offering

    yield _make
    # Invariant expectation after every test whose body passed. If the body already
    # failed, that failure is the report; checking state it left half-done adds noise.
    call_report = getattr(request.node, "rep_call", None)
    if call_report is not None and call_report.passed:
        for offering in created:
            offering.check_invariants()


@pytest.fixture
def offering(make_offering: Callable[..., CourseOffering]) -> CourseOffering:
    return make_offering()


def fill(offering: CourseOffering) -> CourseOffering:
    """Capacity 2: alice, bob enrolled; carol, dave, erin waiting in that order.

    A plain helper, not a fixture, so a failure here is reported as the test failing.
    """
    for name in ("alice", "bob", "carol", "dave", "erin"):
        offering.enroll(name)
    return offering


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    report = yield
    setattr(item, f"rep_{report.when}", report)
    return report
