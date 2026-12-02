"""Interface types from docs/DESIGN.md section 2. Data definitions only, no logic."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Protocol


class Outcome(str, Enum):
    ENROLLED = "ENROLLED"
    WAITLISTED = "WAITLISTED"
    DROPPED = "DROPPED"
    ALREADY_ENROLLED = "ALREADY_ENROLLED"
    ALREADY_WAITLISTED = "ALREADY_WAITLISTED"
    PREREQUISITE_NOT_MET = "PREREQUISITE_NOT_MET"
    NOT_ENROLLED = "NOT_ENROLLED"
    UNKNOWN_LEARNER = "UNKNOWN_LEARNER"
    INVALID_REQUEST = "INVALID_REQUEST"


@dataclass(frozen=True)
class Result:
    outcome: Outcome
    learner_id: str | None
    message: str
    position: int | None = None
    promoted: tuple[str, ...] = ()  # everyone this request promoted, in order


@dataclass(frozen=True)
class Event:
    seq: int
    kind: str  # ENROLLED | WAITLISTED | DROPPED | PROMOTED | SKIPPED_INELIGIBLE
    learner_id: str
    detail: str = ""
    at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))  # when, in UTC


@dataclass(frozen=True)
class Snapshot:
    course_id: str
    capacity: int
    enrolled: tuple[str, ...]
    waitlist: tuple[str, ...]


class InvariantViolation(RuntimeError):
    """Raised by CourseOffering.check_invariants when state is inconsistent."""


class LearnerRecords(Protocol):
    """Read-only view of the student-records system."""

    def completed_courses(self, learner_id: str) -> frozenset[str] | None:
        """Completed course ids, or None if the learner is unknown."""
        ...
