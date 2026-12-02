"""Minimal stdin CLI over CourseOffering, for manual runs.

Reads one command per line from stdin and prints one line per result:

    learner <id> [course ...]   add a learner, or replace their completed courses
    enroll <id>                 request a seat
    drop <id>                   give up a seat
    show                        print enrolled learners and the waitlist
    events                      print the audit log

Blank lines and text after ``#`` are ignored. Exit codes: 0 if every request succeeded,
1 if any enroll or drop was rejected, 2 for bad options or a line that is not a command.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from typing import TextIO

from .models import Outcome
from .service import CourseOffering

EXIT_OK, EXIT_REJECTED, EXIT_USAGE = 0, 1, 2

# Duplicate requests are harmless repeats (DESIGN.md A5): the learner already holds the
# state they asked for, so they count as success. Every other non-change is a rejection.
SUCCESS = {
    Outcome.ENROLLED,
    Outcome.WAITLISTED,
    Outcome.DROPPED,
    Outcome.ALREADY_ENROLLED,
    Outcome.ALREADY_WAITLISTED,
}


class InMemoryRecords:
    """Stands in for the student-records system (DESIGN.md section 1)."""

    def __init__(self) -> None:
        self._completed: dict[str, frozenset[str]] = {}

    def set_completed(self, learner_id: str, courses: Sequence[str]) -> None:
        self._completed[learner_id] = frozenset(courses)

    def completed_courses(self, learner_id: str) -> frozenset[str] | None:
        return self._completed.get(learner_id)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m waitlist",
        description="Run enroll/drop commands from stdin against one course offering.",
    )
    parser.add_argument("--course", default="CS201", help="course id (default: CS201)")
    parser.add_argument("--capacity", type=int, required=True, help="number of seats")
    parser.add_argument(
        "--prereq",
        action="append",
        default=[],
        metavar="COURSE",
        help="prerequisite course id; repeat for several",
    )
    return parser


def main(
    argv: Sequence[str] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr
    try:
        args = _parser().parse_args(argv)
    except SystemExit as exc:  # argparse has printed the usage message
        return EXIT_OK if exc.code == 0 else EXIT_USAGE

    records = InMemoryRecords()
    try:
        offering = CourseOffering(args.course, args.capacity, records, args.prereq)
    except ValueError as exc:
        print(f"error: {exc}", file=stderr)
        return EXIT_USAGE

    status = EXIT_OK
    for number, raw in enumerate(stdin, start=1):
        words = raw.split("#", 1)[0].split()
        if not words:
            continue
        command, rest = words[0], words[1:]
        if command == "learner" and rest:
            records.set_completed(rest[0], rest[1:])
            print(f"learner {rest[0]}: {' '.join(rest[1:]) or '(no courses)'}", file=stdout)
        elif command in ("enroll", "drop") and len(rest) == 1:
            result = offering.enroll(rest[0]) if command == "enroll" else offering.drop(rest[0])
            print(f"{result.outcome.value}: {result.message}", file=stdout)
            if result.outcome not in SUCCESS:
                status = max(status, EXIT_REJECTED)
        elif command == "show" and not rest:
            snap = offering.snapshot()
            enrolled = ", ".join(snap.enrolled) or "-"
            waitlist = ", ".join(snap.waitlist) or "-"
            print(f"enrolled {len(snap.enrolled)}/{snap.capacity}: {enrolled}", file=stdout)
            print(f"waitlist: {waitlist}", file=stdout)
        elif command == "events" and not rest:
            for event in offering.events():
                line = f"{event.seq:>3} {event.kind:<18} {event.learner_id} {event.detail}"
                print(line.rstrip(), file=stdout)
        else:
            print(f"line {number}: not a command: {raw.strip()!r}", file=stderr)
            status = EXIT_USAGE
    return status
