"""Randomized operation sequences, and proof that check_invariants() catches corruption.

The randomized test drives one offering with random enrolls, drops and eligibility
changes, and keeps a separate simple model of who should be enrolled and waiting. After
every step it checks the invariants and compares the service with the model. Under skip
and keep, the learners a request promotes must be exactly the first eligible learners in
the queue, one per free seat, and nobody else may leave the queue.
"""

from __future__ import annotations

import random

import pytest

from tests.conftest import PREREQ, FakeRecords
from waitlist import CourseOffering, InvariantViolation, Outcome, Result

POOL = [f"l{i}" for i in range(8)]
SEEDS = range(300)
STEPS = 60


class Model:
    """A separate, deliberately simple record of who should be enrolled and waiting."""

    def __init__(self, capacity: int, records: FakeRecords) -> None:
        self.capacity = capacity
        self.records = records
        self.enrolled: set[str] = set()
        self.waitlist: list[str] = []

    def eligible(self, lid: str) -> bool:
        return PREREQ in (self.records.completed_courses(lid) or frozenset())

    def expected_promotions(self, command: str, lid: str) -> list[str]:
        """Who the request must promote: the first eligible waiters, one per free seat."""
        if lid == "":
            return []  # invalid id: rejected before anything runs
        enrolled = lid in self.enrolled
        if self.records.completed_courses(lid) is None and not (command == "drop" and enrolled):
            return []  # unknown learner: rejected before anything runs
        free = self.capacity - len(self.enrolled)
        if command == "drop" and enrolled:
            free += 1  # the drop opens one more seat
        return [w for w in self.waitlist if self.eligible(w)][:free]

    def apply(self, lid: str, result: Result) -> None:
        for promoted in result.promoted:
            self.waitlist.remove(promoted)  # skip and keep: nobody else leaves the queue
            self.enrolled.add(promoted)
        if result.outcome is Outcome.ENROLLED:
            self.enrolled.add(lid)
        elif result.outcome is Outcome.WAITLISTED:
            self.waitlist.append(lid)
        elif result.outcome is Outcome.DROPPED:
            self.enrolled.remove(lid)


@pytest.mark.ac3
@pytest.mark.ac5
def test_random_sequences_match_a_simple_model_and_keep_invariants():
    for seed in SEEDS:
        rng = random.Random(seed)
        records = FakeRecords()
        for lid in POOL:
            records.add(lid, [PREREQ] if rng.random() < 0.7 else [])
        offering = CourseOffering("CS201", rng.randint(1, 3), records, [PREREQ])
        model = Model(offering.capacity, records)

        for step in range(STEPS):
            roll = rng.random()
            if roll < 0.25:  # eligibility changes, mostly for learners who are waiting
                waiting = model.waitlist
                lid = rng.choice(waiting) if waiting and rng.random() < 0.7 else rng.choice(POOL)
                if rng.random() < 0.5:
                    records.grant(lid, PREREQ)
                else:
                    records.revoke(lid, PREREQ)
                continue
            command = "enroll" if roll < 0.65 else "drop"
            lid = rng.choice([*POOL, "ghost", ""])
            expected = model.expected_promotions(command, lid)
            # Fill runs only for a well-formed id the records know (DESIGN §4). A rejected
            # invalid or unknown id changes nothing, so a seat freed by an eligibility
            # change stays open until the next validated request (LIMITATIONS.md 1).
            validated = lid != "" and (
                records.completed_courses(lid) is not None
                or (command == "drop" and lid in model.enrolled)
            )

            result = getattr(offering, command)(lid)

            where = f"seed {seed}, step {step}: {command}({lid!r}) -> {result}"
            assert list(result.promoted) == expected, where
            if result.outcome in (Outcome.ENROLLED, Outcome.WAITLISTED):
                assert model.eligible(lid), where
            model.apply(lid, result)
            snap = offering.snapshot()
            assert snap.waitlist == tuple(model.waitlist), where
            assert set(snap.enrolled) == model.enrolled, where
            if validated:
                offering.check_invariants()


@pytest.fixture
def full_offering(records):
    offering = CourseOffering("CS201", 2, records, [PREREQ])
    for lid in ("alice", "bob", "carol"):
        offering.enroll(lid)  # alice, bob enrolled; carol waiting
    return offering


@pytest.mark.ac5
def test_checker_passes_on_valid_state(full_offering):
    full_offering.check_invariants()


@pytest.mark.ac5
@pytest.mark.parametrize(
    ("corrupt", "message"),
    [
        (lambda o: o._enrolled.update({"dave": None}), "over capacity"),
        (lambda o: o._waitlist.append("carol"), "duplicates"),
        (lambda o: o._waiting.add("erin"), "index is out of sync"),
        (lambda o: (o._waitlist.append("bob"), o._waiting.add("bob")), "both enrolled"),
        (lambda o: o._enrolled.pop("alice"), "open seat while an eligible learner waits"),
    ],
    ids=["over capacity", "duplicate", "index out of sync", "both", "open seat"],
)
def test_checker_detects_each_kind_of_corruption(full_offering, corrupt, message):
    corrupt(full_offering)
    with pytest.raises(InvariantViolation, match=message):
        full_offering.check_invariants()
