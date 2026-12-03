# waitlist

Enrollment, drop and FIFO waitlist promotion for **one course offering**, with a
prerequisite rule. An in-memory Python service with a small command-line front end, built
for the "Course Waitlist" AI-assisted engineering assessment.

- A learner can enroll when they have completed **every** prerequisite and a seat is free.
- When the course is full, an eligible learner joins the back of the waitlist.
- When an enrolled learner drops, the seat goes to the earliest waiting learner who is
  eligible *at that moment*.
- **Skip and keep:** a waiting learner who is not eligible when a seat opens is passed
  over for that seat but keeps their place, and is checked again at the next promotion.

## For reviewers

Read these three, in order (about 15 minutes):

1. **This README:** what the slice does, setup, and the commands that run the tests.
2. **[docs/DESIGN.md](docs/DESIGN.md):** decisions A1-A10, invariants, the promotion rule,
   concurrency and persistence (about 2 pages).
3. **[docs/CANDIDATE_REVIEW.md](docs/CANDIDATE_REVIEW.md):** the checks the candidate ran
   on their own machine, and their decisions.

The rest is supporting evidence, for checking any claim:
[TRACEABILITY.md](docs/TRACEABILITY.md) maps every sentence of the brief to a file, test
or recorded result; [AI_USAGE.md](docs/AI_USAGE.md) has every prompt that changed this
repository, verbatim, with what was accepted, edited or rejected and how it was verified;
[LIMITATIONS.md](docs/LIMITATIONS.md) lists the known limits and follow-up risks.

## Documents

Design and policies: [docs/DESIGN.md](docs/DESIGN.md). Brief checklist:
[docs/REQUIREMENTS.md](docs/REQUIREMENTS.md), with evidence per sentence in
[docs/TRACEABILITY.md](docs/TRACEABILITY.md). How AI was used, step by step:
[docs/AI_USAGE.md](docs/AI_USAGE.md). Known limits and risks:
[docs/LIMITATIONS.md](docs/LIMITATIONS.md). The candidate's own checks and decisions:
[docs/CANDIDATE_REVIEW.md](docs/CANDIDATE_REVIEW.md).

## Setup

Needs Python 3.10 or newer and git. The service uses only the standard library; pytest is
the only test dependency.

```bash
git clone https://github.com/ummarvali/waitlist.git
cd waitlist
python3 -m venv .venv              # Windows: py -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"  # pytest, plus the pinned ruff and mypy used in CI
```

Use `".[test]"` instead of `".[dev]"` if you only want to run the tests.

## Running the tests

```bash
python -m pytest -q                # whole suite
python -m pytest -q -m ac3         # one acceptance criterion from the brief (ac1 to ac6)
python -m pytest -q tests/test_cli.py
```

Each test is tagged with the acceptance criterion it covers:

| Marker | Acceptance criterion |
| --- | --- |
| `ac1` | Enrollment succeeds when capacity is available and prerequisites are met |
| `ac2` | A full course waitlists an eligible learner once; duplicates create no records |
| `ac3` | A drop opens a seat and promotes the earliest eligible learner |
| `ac4` | An ineligible learner is never enrolled or promoted; the policy is applied consistently |
| `ac5` | Invalid requests and duplicate drops are reported clearly and corrupt nothing |
| `ac6` | Focused concurrency test (criterion 6): parallel requests cannot over-fill the course or duplicate a learner |

Static checks, as run in CI:

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy
```

## Command-line example

The CLI reads one command per line from stdin:

| Command | Effect |
| --- | --- |
| `learner <id> [course ...]` | Add a learner, or replace their completed courses |
| `enroll <id>` | Request a seat |
| `drop <id>` | Give up a seat |
| `show` | Print enrolled learners and the waitlist |
| `events` | Print the audit log |

Blank lines and anything after `#` are ignored. Options: `--capacity N` (required),
`--prereq COURSE` (repeat for several), `--course ID` (default `CS201`).

Exit codes: **0** every request succeeded (a duplicate enroll counts as success),
**1** at least one enroll or drop was rejected, **2** bad options or a line that is not a
command.

[examples/demo.txt](examples/demo.txt) walks through enrolling, the waitlist, a
prerequisite rejection, and skip and keep:

```bash
python -m waitlist --capacity 2 --prereq CS101 < examples/demo.txt
echo $?                            # Windows PowerShell: see the note below
```

Expected output (a test checks that this block matches the real output):

```text
learner alice: CS101
learner bob: CS101
learner carol: CS101
learner dave: CS101
learner nina: (no courses)
ENROLLED: alice enrolled in CS201.
ENROLLED: bob enrolled in CS201.
WAITLISTED: CS201 is full; carol is #1.
WAITLISTED: CS201 is full; dave is #2.
PREREQUISITE_NOT_MET: nina has not completed: CS101.
learner carol: (no courses)
DROPPED: alice dropped CS201. dave promoted from the waitlist.
enrolled 2/2: bob, dave
waitlist: carol
learner carol: CS101
DROPPED: bob dropped CS201. carol promoted from the waitlist.
enrolled 2/2: dave, carol
waitlist: -
  1 ENROLLED           alice
  2 ENROLLED           bob
  3 WAITLISTED         carol position 1
  4 WAITLISTED         dave position 2
  5 DROPPED            alice
  6 SKIPPED_INELIGIBLE carol missing CS101
  7 PROMOTED           dave
  8 DROPPED            bob
  9 PROMOTED           carol
```

The exit code is **1**, because nina's enroll was rejected.

On Windows PowerShell, which has no `<` redirection, run
`Get-Content examples/demo.txt | python -m waitlist --capacity 2 --prereq CS101` and then
`$LASTEXITCODE`.

## Project layout

```text
src/waitlist/
  models.py      Result, Outcome, Event, Snapshot, LearnerRecords interface (data only)
  service.py     CourseOffering: enroll, drop, waitlist promotion, invariant check
  cli.py         stdin command-line front end and an in-memory learner directory
  __main__.py    entry point for python -m waitlist
tests/
  conftest.py                   fake learner records, fixtures, invariant check after each test
  test_enroll.py                ac1, ac2, ac4
  test_drop_and_promotion.py    ac3, ac4 (skip and keep)
  test_invalid_requests.py      ac5
  test_concurrency.py           ac6
  test_invariants.py            randomized runs checked against a model; invariant checker
  test_cli.py                   CLI output, exit codes, and this README's example
examples/
  demo.txt, demo.expected.txt   CLI walkthrough and its exact output
docs/
  REQUIREMENTS.md   every sentence of the brief, quoted, with its type
  TRACEABILITY.md   each sentence of the brief mapped to its evidence
  DESIGN.md         decisions, invariants, promotion rule, concurrency
  AI_USAGE.md       prompts, responses, eval gates and decisions, step by step
  LIMITATIONS.md    limitations and follow-up risks
  CANDIDATE_REVIEW.md  the candidate's own checks and decisions A4-A10
  review-log.txt    raw terminal log of those checks
.github/workflows/ci.yml   tests on Python 3.10-3.13 (Linux), Windows and macOS; ruff; mypy; CLI smoke test
```
