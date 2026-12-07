"""CourseOffering: enroll, drop and FIFO waitlist promotion for one offering.

Policies are in docs/DESIGN.md. In short: a learner is eligible when they have completed
every prerequisite; ineligible learners are rejected on request; a waiting learner who is
ineligible when a seat opens is passed over and keeps their place (skip and keep).
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Iterable
from dataclasses import replace

from .models import Event, InvariantViolation, LearnerRecords, Outcome, Result, Snapshot


def _clean_id(value: object) -> str | None:
    """Canonical form of an id, or None if it is not a non-empty string."""
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


class CourseOffering:
    def __init__(
        self,
        course_id: str,
        capacity: int,
        records: LearnerRecords,
        prerequisites: Iterable[str] = (),
    ) -> None:
        cid = _clean_id(course_id)
        if cid is None:
            raise ValueError("course_id must be a non-empty string")
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        if isinstance(prerequisites, str):  # a str is iterable: "CS101" would mean C, S, 1, 0
            raise ValueError("prerequisites must be a collection of course ids, not one string")
        prereqs = [_clean_id(p) for p in prerequisites]
        if any(p is None for p in prereqs):
            raise ValueError("prerequisites must be non-empty strings")

        self.course_id = cid
        self.capacity = capacity
        self.prerequisites = frozenset(p for p in prereqs if p is not None)
        self._records = records
        self._enrolled: dict[str, None] = {}  # insertion-ordered set
        self._waitlist: list[str] = []  # front of the queue is index 0
        self._waiting: set[str] = set()  # index over _waitlist for O(1) lookups
        self._events: list[Event] = []
        self._promoted: list[str] = []  # promotions made by the request in progress
        # Records looked up by the request in progress: one lookup per learner per request,
        # and one consistent view of eligibility for the whole request. None between requests.
        self._lookups: dict[str, frozenset[str] | None] | None = None
        # One lock per offering, held for a whole request (DESIGN.md section 5). No locked
        # method calls another, so it does not need to be re-entrant.
        self._lock = threading.Lock()

    # ---------------------------------------------------------------- commands

    def enroll(self, learner_id: object) -> Result:
        return self._request(self._enroll, learner_id)

    def drop(self, learner_id: object) -> Result:
        return self._request(self._drop, learner_id)

    def _request(self, handler: Callable[[object], Result], learner_id: object) -> Result:
        """Run one request atomically: under the lock, and all or nothing.

        If the records system raises part-way through (for example, after fill has already
        promoted someone), every change the request made is undone before the exception
        propagates, so the caller never gets an error for a change that happened.
        """
        with self._lock:
            self._promoted = []
            self._lookups = {}
            saved = (dict(self._enrolled), list(self._waitlist), len(self._events))
            try:
                return self._with_promotions(handler(learner_id))
            except BaseException:
                self._enrolled, self._waitlist = saved[0], saved[1]
                self._waiting = set(saved[1])
                del self._events[saved[2] :]
                raise
            finally:
                self._lookups = None

    def _with_promotions(self, result: Result) -> Result:
        """Report every promotion this request made, including one owed from before it."""
        if not self._promoted:
            return result
        names = ", ".join(self._promoted)
        message = f"{result.message} {names} promoted from the waitlist."
        return replace(result, message=message, promoted=tuple(self._promoted))

    def _enroll(self, learner_id: object) -> Result:
        lid, error = self._validate(learner_id)
        if error:
            return error
        self._fill()  # promotions owed from eligibility changes go before newcomers

        if lid in self._enrolled:
            return Result(Outcome.ALREADY_ENROLLED, lid, f"{lid} is already enrolled.")
        if lid in self._waiting:
            position = self._waitlist.index(lid) + 1
            return Result(
                Outcome.ALREADY_WAITLISTED, lid, f"{lid} is #{position} on the waitlist.", position
            )
        missing = self._missing(lid)
        if missing:
            return Result(Outcome.PREREQUISITE_NOT_MET, lid, f"{lid} has not completed: {missing}.")
        if len(self._enrolled) < self.capacity:
            self._enrolled[lid] = None
            self._log("ENROLLED", lid)
            return Result(Outcome.ENROLLED, lid, f"{lid} enrolled in {self.course_id}.")

        self._waitlist.append(lid)
        self._waiting.add(lid)
        position = len(self._waitlist)
        self._log("WAITLISTED", lid, f"position {position}")
        return Result(
            Outcome.WAITLISTED, lid, f"{self.course_id} is full; {lid} is #{position}.", position
        )

    def _drop(self, learner_id: object) -> Result:
        lid, error = self._validate(learner_id)
        # Whether the learner can drop is decided by their state when the request starts.
        # The fill below may promote them (a seat owed from an eligibility change), but that
        # must not turn a drop by a waiting learner into a drop of the seat just given.
        was_enrolled = lid in self._enrolled
        # Dropping needs only the enrollment, so an enrolled learner the records system no
        # longer knows can still give up their seat.
        if error and not was_enrolled:
            return error
        self._fill()

        if not was_enrolled:
            return Result(Outcome.NOT_ENROLLED, lid, f"{lid} is not enrolled in {self.course_id}.")
        del self._enrolled[lid]
        self._log("DROPPED", lid)
        self._fill()
        return Result(Outcome.DROPPED, lid, f"{lid} dropped {self.course_id}.")

    # ---------------------------------------------------------------- queries

    def snapshot(self) -> Snapshot:
        with self._lock:
            return Snapshot(
                self.course_id, self.capacity, tuple(self._enrolled), tuple(self._waitlist)
            )

    def events(self) -> tuple[Event, ...]:
        with self._lock:
            return tuple(self._events)

    def check_invariants(self) -> None:
        """Raise InvariantViolation if invariants 1-4 of DESIGN.md section 3 do not hold."""
        with self._lock:
            self._check_invariants()

    def _check_invariants(self) -> None:
        problems = []
        if len(self._enrolled) > self.capacity:
            problems.append("over capacity")
        if len(set(self._waitlist)) != len(self._waitlist) or set(self._waitlist) != self._waiting:
            problems.append("waitlist has duplicates or its index is out of sync")
        if self._waiting & self._enrolled.keys():
            problems.append("learner both enrolled and waitlisted")
        if len(self._enrolled) < self.capacity and any(map(self._eligible, self._waitlist)):
            problems.append("open seat while an eligible learner waits")
        if problems:
            raise InvariantViolation("; ".join(problems))

    # ---------------------------------------------------------------- internals

    def _validate(self, learner_id: object) -> tuple[str, Result | None]:
        lid = _clean_id(learner_id)
        if lid is None:
            message = "learner_id must be a non-empty string."
            return "", Result(Outcome.INVALID_REQUEST, None, message)
        if self._completed(lid) is None:
            return lid, Result(Outcome.UNKNOWN_LEARNER, lid, f"No learner with id {lid!r}.")
        return lid, None

    def _completed(self, lid: str) -> frozenset[str] | None:
        """The learner's completed courses, looked up at most once per request."""
        if self._lookups is None:  # outside a request, e.g. check_invariants()
            return self._records.completed_courses(lid)
        if lid not in self._lookups:
            self._lookups[lid] = self._records.completed_courses(lid)
        return self._lookups[lid]

    def _missing(self, lid: str) -> str:
        """Comma-separated missing prerequisites, or "" if the learner is eligible."""
        completed = self._completed(lid)
        if completed is None:
            return "(unknown learner)"
        # Trim course ids the same way as the prerequisites, so " CS101" matches "CS101".
        done = {c for c in map(_clean_id, completed) if c is not None}
        return ", ".join(sorted(self.prerequisites - done))

    def _eligible(self, lid: str) -> bool:
        return not self._missing(lid)

    def _fill(self) -> None:
        """Give free seats to the earliest eligible waiting learners (skip and keep).

        Learners passed over in favour of someone behind them stay where they are and get
        a SKIPPED_INELIGIBLE event. If nobody waiting is eligible, nothing changes.
        """
        while len(self._enrolled) < self.capacity:
            index = next((i for i, w in enumerate(self._waitlist) if self._eligible(w)), None)
            if index is None:
                break
            for passed_over in self._waitlist[:index]:
                self._log(
                    "SKIPPED_INELIGIBLE", passed_over, f"missing {self._missing(passed_over)}"
                )
            lid = self._waitlist.pop(index)
            self._waiting.discard(lid)
            self._enrolled[lid] = None
            self._log("PROMOTED", lid)
            self._promoted.append(lid)

    def _log(self, kind: str, lid: str, detail: str = "") -> None:
        self._events.append(Event(len(self._events) + 1, kind, lid, detail))
