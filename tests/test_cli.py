"""The stdin CLI: output format, exit codes 0/1/2, and the README example staying true."""

from __future__ import annotations

import io
from pathlib import Path

import pytest

from waitlist.cli import EXIT_OK, EXIT_REJECTED, EXIT_USAGE, main

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "examples" / "demo.txt"
EXPECTED = ROOT / "examples" / "demo.expected.txt"


def run(argv: list[str], lines: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = main(argv, io.StringIO(lines), out, err)
    return code, out.getvalue(), err.getvalue()


def test_demo_matches_expected_output() -> None:
    code, out, err = run(["--capacity", "2", "--prereq", "CS101"], DEMO.read_text())
    assert out == EXPECTED.read_text()
    assert err == ""
    assert code == EXIT_REJECTED  # nina's enroll is rejected


def test_readme_shows_the_real_demo_output() -> None:
    readme = (ROOT / "README.md").read_text()
    assert EXPECTED.read_text() in readme


def test_exit_0_when_every_request_succeeds_including_duplicates() -> None:
    code, out, _ = run(["--capacity", "1"], "learner a\nenroll a\nenroll a\ndrop a\n")
    assert code == EXIT_OK
    assert "ALREADY_ENROLLED: a is already enrolled." in out


@pytest.mark.parametrize(
    "lines",
    ["enroll ghost\n", "learner a\ndrop a\n", "learner a\nenroll a\ndrop a\ndrop a\n"],
    ids=["unknown learner", "drop when not enrolled", "repeated drop"],
)
def test_exit_1_when_a_request_is_rejected(lines: str) -> None:
    code, _, err = run(["--capacity", "1"], lines)
    assert code == EXIT_REJECTED
    assert err == ""


def test_exit_2_for_a_line_that_is_not_a_command_and_later_lines_still_run() -> None:
    code, out, err = run(["--capacity", "1"], "learner a\nenrol a\nenroll a\n")
    assert code == EXIT_USAGE
    assert "line 2: not a command: 'enrol a'" in err
    assert "ENROLLED: a enrolled in CS201." in out


@pytest.mark.parametrize(
    "argv",
    [[], ["--capacity", "two"], ["--capacity", "0"], ["--capacity", "1", "--course", " "]],
    ids=["no capacity", "capacity not a number", "capacity zero", "blank course"],
)
def test_exit_2_for_bad_options(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run(argv, "")
    assert code == EXIT_USAGE
    assert out == ""


def test_comments_and_blank_lines_are_ignored() -> None:
    code, out, err = run(["--capacity", "1"], "# note\n\nlearner a  # trailing note\n")
    assert (code, out, err) == (EXIT_OK, "learner a: (no courses)\n", "")
