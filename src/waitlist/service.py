"""CourseOffering: stub only (step 3, tests first). Implemented in step 4."""

from __future__ import annotations

from collections.abc import Iterable

from .models import Event, LearnerRecords, Result, Snapshot


class CourseOffering:
    def __init__(
        self,
        course_id: str,
        capacity: int,
        records: LearnerRecords,
        prerequisites: Iterable[str] = (),
    ) -> None:
        pass

    def enroll(self, learner_id: object) -> Result:
        raise NotImplementedError("enroll")

    def drop(self, learner_id: object) -> Result:
        raise NotImplementedError("drop")

    def snapshot(self) -> Snapshot:
        raise NotImplementedError("snapshot")

    def events(self) -> tuple[Event, ...]:
        raise NotImplementedError("events")

    def check_invariants(self) -> None:
        raise NotImplementedError("check_invariants")
