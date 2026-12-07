# AI prompt and use record

Running log, written as each step happens (rule 6 of prompt P0). Prompts are verbatim,
typos and unfilled placeholders included.

**Tool:** Claude (Anthropic) in a Claude project thread, with a cloud workspace that can
read the brief, run Python and push to this repository.

**Disclosure:** the prompts used here (P0 working agreement, then one prompt per step with
an eval gate) come from a prompt playbook that the AI drafted with the candidate before
this session started. Before that, the candidate built a first attempt at the same task
with AI in a separate repository; this repository was rebuilt from an empty README through
the prompts below. The candidate sent each prompt, with the edits and gaps shown below,
and made the decisions recorded as theirs. Every gate below was run by the AI; the
candidate's own checks are in [CANDIDATE_REVIEW.md](CANDIDATE_REVIEW.md).

**How to read this file:** the summary table gives each step at a glance. The log below it
has each prompt verbatim, typos and unfilled placeholders included, then the AI's response,
the gate evidence and the candidate's response. The log covers prompts P0 to P15: every
prompt that changed this repository. Messages that only asked the AI to explain, review or
score the work, or to edit this record, are not listed.

**Sensitive data:** none. Prompts contain only the brief and this repository.

## Summary

| Step | Prompt | What the AI produced | Accepted, edited or rejected | Files informed | Gate evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | P0 working agreement | Confirmation of the 7 rules | Accepted | none | n/a |
| 1 | P1 requirements (its last line was suggested by the AI) | 43-row checklist, 10 ambiguities, 9-step plan | Accepted without comments | `docs/REQUIREMENTS.md` | 43 of 43 quotes found verbatim in the brief |
| 2 | P2 design (third attempt) | Design spec; recommended skip and **remove** | **Edited:** candidate chose skip and **keep** (A1). A3-A10 left as AI recommendations, pending confirmation | `docs/DESIGN.md` | Six brief topics each have a section |
| 3 | P3 tests first | 36 failing tests, stubs | Accepted without comments. AI rejected its own first attempt (setup errors) | `tests/`, `src/waitlist/models.py` | 36 failed, 0 errors |
| 4 | P4 implementation | `CourseOffering` with skip-and-keep fill | Accepted without comments | `src/waitlist/service.py`, `DESIGN.md` §3-4 | 36 passed; ruff, mypy clean |
| 5 | P5 concurrency | Lock plus 4 tests | Accepted without comments. AI rejected its own first tests (passed without the lock) | `service.py`, `tests/test_concurrency.py` | Lock removed: 2 tests fail every run, for enroll and for drop |
| 6 | P6 mutation evals | 10 mutants | Accepted without comments | `docs/AI_USAGE.md` only | 10 of 10 caught |
| 7 | P7 CLI, README, CI | CLI, README, workflow | Accepted without comments, including the AI's call that a duplicate enroll is CLI success | `cli.py`, `README.md`, `.github/workflows/ci.yml`, `examples/` | Fresh clone; CI 7 of 7 green |
| 8 | P8 audit | Self-audit: 6 bugs, score 7.9 | Candidate accepted B1-B4 and **rejected B5 and B6**, following the AI's recommendation and reasons | none (no file changes) | `git status` clean |
| 9 | P9 fixes (second attempt) | Test-first fixes for B1-B4 | Accepted without comments | `service.py`, `models.py`, `DESIGN.md`, tests | Each new test failed first; all gates pass after each fix; CI green |
| 10 | P10 deliverables | This file, `LIMITATIONS.md`, `TRACEABILITY.md` | Accepted without comments | `docs/` | see P10 |
| 11 | P11 "fix all the things" | Re-enrolment documented and tested; randomized model test; checker tests; mutants re-run | Accepted without comments | `tests/test_invariants.py`, `tests/test_enroll.py`, `DESIGN.md` §6, `LIMITATIONS.md`, `TRACEABILITY.md`, README | 64 passed; 10 of 10 mutants caught, each by at least 3 tests |
| 12 | P12 "fix all the gaps" (except the human review) | One records lookup per learner per request; UTC timestamps on events; DESIGN and LIMITATIONS wording corrections | Accepted without comments | `service.py`, `models.py`, `tests/test_drop_and_promotion.py`, `DESIGN.md`, `LIMITATIONS.md`, `TRACEABILITY.md` | Each new test failed first; 66 passed; CI 7 of 7 green. Re-run 2026-12-03: all gates pass, 10 of 10 mutants caught |
| 13 | P13 candidate review | Review template; draft of review §1-§5 from the candidate's log; §6 and DESIGN A4-A10 after the candidate's decision; traceability correction | **Candidate decided** A4-A10 (kept all); accepted the drafted explanations | `CANDIDATE_REVIEW.md`, `DESIGN.md`, `LIMITATIONS.md`, `TRACEABILITY.md`, README | Checks run by the candidate; the AI re-ran each and got the same counts; CI 7 of 7 green |
| 14 | P14 "fix all" (findings F1-F4 of an AI review) | All-or-nothing requests when the records system fails; three wording fixes | Accepted without comments | `service.py`, `tests/test_invalid_requests.py`, `DESIGN.md` §5-§6, `LIMITATIONS.md`, `TRACEABILITY.md` | 2 new tests failed first; 68 passed; 10 of 10 mutants caught; removing the undo fails exactly the 2 new tests |
| 15 | P15 "just raise a PR" (after submission: the assessor's drop finding) | Drop eligibility decided from enrollment state at the start of the request; regression test | Accepted without comments | `service.py`, `tests/test_invalid_requests.py` | New test failed first; 69 passed; ruff, ruff format, mypy clean; CLI demo identical |

## Log

### P0: Working agreement (2026-12-02 16:52 UTC)

```text
For this whole session you are a senior Python engineer pairing with me on a timed
take-home assessment for a senior role. The brief is Course-Registration-AI-Assisted-
Assessment.pdf in the project files; treat it as the source of truth and quote it when
you rely on it.

Working rules for every step:
1. Scope: only one course offering's enroll, drop and waitlist promotion. No frontend,
   catalog, payments, auth, database, deployment or configurable policy engine.
2. Code: Python 3.10+, standard library at runtime, pytest for tests, small readable
   modules, type hints, no speculative features.
3. One step at a time: do only what the current prompt asks, run its eval gate, report
   the result, then stop and wait for my review. Never start the next step yourself.
4. Evidence over claims: back every "done" with command output, a test name or a file
   path. If something is uncertain or you made an assumption, say so explicitly.
5. Decisions: when the brief is ambiguous, give me options with trade-offs and a
   recommendation; I make the call.
6. Honesty in the record: log each step in docs/AI_USAGE.md as it happens, with my
   prompt verbatim, a summary of your response, the gate result and my decision.
   Never polish or invent prompts.
7. No secrets or personal data in code, commits or the record.

Reply only with a short confirmation of these rules and any rule you think is unclear.
```

**Response:** confirmed the 7 rules. Flagged that `docs/AI_USAGE.md` did not exist yet and
would be created with the first files; flagged that the record will disclose the
AI-planned prompt sequence.
**Decision:** none needed.

### P1: Requirements and ambiguities (16:53 UTC)

```text
Role: You are a senior Python engineer pairing with me on a take-home assessment.
Context: The brief is Course-Registration-AI-Assisted-Assessment.pdf in the project files.
The repo [name] is empty apart from a README, so there is no starter project.
Task:
1. Extract every requirement, deliverable, constraint and evaluation criterion as a
   checklist, quoting the brief's exact wording, one row per sentence.
2. List every ambiguity I must decide. Must include: what happens when an ineligible
   learner reaches the front of the waitlist, and what "prerequisite" means. For each,
   give 2 options with trade-offs and a recommendation, but do not decide.
3. Propose a plan of at most 10 steps, each with a "done when" check I can verify.
Constraints: Stay inside the brief's scope boundaries. Do not write code. The only file
you create is docs/REQUIREMENTS.md.
Output: Three markdown tables (checklist, ambiguities, plan). Also save the checklist as
docs/REQUIREMENTS.md on branch feature/waitlist and commit it. Then stop.
```

**Response:** wrote [REQUIREMENTS.md](REQUIREMENTS.md) (43 rows, one per sentence of the
brief, typed R/C/D/E); listed ambiguities A1-A10 with two options each and a
recommendation; proposed a 9-step plan with "done when" checks.
**Gate:** a script confirmed all 43 quoted rows appear verbatim in the brief, and that
removing them leaves only section headings (no sentence missed). Commit `316dbe6`
changed one file, no code.
**Deviations flagged:** the 43-row checklist was delivered as the file, not pasted in
chat; P1's "only file" constraint conflicted with P0 rule 6, so this log was deferred to
step 2; `[name]` was left unfilled in the prompt (the AI had suggested `waitlist`).
**AI-suggested wording:** P1's last sentence ("Also save the checklist as
docs/REQUIREMENTS.md on branch feature/waitlist and commit it.") was suggested by the AI
at 16:49 UTC and added word for word by the candidate.
**Decision:** P1 was re-sent unchanged at 17:02 UTC; not re-executed.

### P2: Decisions and design spec (17:07 UTC, third attempt)

The first two attempts, at 16:55 and 17:07 UTC, were identical and were not executed
(rule 5: decisions are the candidate's), because the Decisions line was still the
template:

```text
Decisions: [e.g. prerequisite = all listed courses completed; ineligible at the front of
the queue = skip and remove / skip and keep, because ...]. Language: Python 3.10+, pytest.
Task: Write docs/DESIGN.md covering exactly the brief's six topics: service boundary,
data/API design, enrollment and capacity invariants, waitlist-promotion rule,
concurrency/persistence approach, key assumptions and trade-offs.
Constraints: At most 2 pages. Every invariant must be checkable in code. Name how the
design would map to a database transaction, but do not build one. No code yet.
Done when: Each of the six topics has its own section, and every decision above appears.
Output: Commit DESIGN.md on branch feature/waitlist, show me the file, then stop.
```

Between them, at 16:59 UTC,
the candidate asked: "please suggest what should i select .? as part of decision.?..so that
i will pass that in prompt for record". The AI recommended its option for all ten
ambiguities, including **skip and remove** for A1, and offered a filled-in Decisions line;
the candidate did not use it. At 17:07 the AI also posted a choice card (recommended: all
ten AI options). The candidate answered by sending the prompt below, and the AI closed
the card as "skip and keep". The executed prompt:

```text
Decisions: [e.g. prerequisite = all listed courses completed; ineligible at the front of
the queue =keep, because ...]. Language: Python 3.10+, pytest.
Task: Write docs/DESIGN.md covering exactly the brief's six topics: service boundary,
data/API design, enrollment and capacity invariants, waitlist-promotion rule,
concurrency/persistence approach, key assumptions and trade-offs.
Constraints: At most 2 pages. Every invariant must be checkable in code. Name how the
design would map to a database transaction, but do not build one. No code yet.
Done when: Each of the six topics has its own section, and every decision above appears.
Output: Commit DESIGN.md on branch feature/waitlist, show me the file, then stop.
```

**Candidate's decisions:** A1 = skip and **keep** ("=keep" typed into the template,
against the AI's recommendation of skip and remove; the "because" was left blank). A2 =
all listed prerequisite courses completed, taken from the bracketed example text the
candidate left in place. A3-A10 were not stated, so DESIGN.md applies the AI's
recommendations for them and marks each "pending confirmation".
**Response:** wrote [DESIGN.md](DESIGN.md). Consequences of skip-and-keep that the AI
worked through: invariant 4 becomes "no open seat while an *eligible* learner waits"
rather than "no open seat while anyone waits"; promotion ("fill") must also run before
every enroll, so a waiter who regains eligibility gets a free seat before a newcomer.
**Gate** (reported in the thread at the time; copied here at step 10): each of the six
brief topics has its own section (§1-§6); A1 and A2 appear in the decisions table and are
carried through §3, §4 and §6; 1,085 words, about 2 pages. Commit `d03f836`, no code.

**Candidate's response to step 2:** no review comments; proceeded to P3. A3-A10 not yet
confirmed.

### P3: Tests first (17:09 UTC)

```text
Task: Write the test suite before any implementation, from docs/DESIGN.md and the brief's
acceptance criteria 1-6.
Rules:
- Tag every test with a pytest marker ac1..ac6 for the criterion it proves.
- Cover at least: available capacity, full capacity, duplicate enroll, duplicate waitlist
  request, FIFO promotion, prerequisite failure, invalid ids, repeated drop, the
  ineligible-at-front policy, and that rejected requests leave state unchanged.
- Add a check_invariants() expectation that runs after every test.
- Create only empty stubs in src/ so the tests import.
Eval gate: Run pytest. Every test must FAIL, and fail on behaviour, not on import errors.
Output: A table of test name, criterion and failure reason. Commit, then stop.
```

**Response:** 29 test functions (36 cases) across `ac1`-`ac6`; interface stubs in
`src/waitlist/` (data types complete, every service method raises `NotImplementedError`);
a `FakeRecords` test double for learner records; the invariant check runs in fixture
teardown after every test.
**AI's first attempt, rejected by the AI's own gate run:** the shared "full course" setup
was a fixture, so the stub made 51 tests *error* during setup instead of failing. Moved
that setup into a helper called inside each test, and limited the teardown invariant check
to tests whose body passed (otherwise every failure was also reported as a teardown error).
**Gate:** `pytest` → `36 failed, 0 passed, 0 errors`. No import errors. Reasons: 30
`NotImplementedError` from the stubbed service, 5 `DID NOT RAISE ValueError`
(constructor validation missing), 1 assertion (`0 == 5` in the concurrency test).
**Limitation flagged:** 30 of 36 tests stop at the stub before reaching their own
assertions, so this gate shows they are wired up, not that each assertion is right. Step 6
(planted bugs) is where the assertions themselves are tested.

**Candidate's response to step 3:** no review comments; proceeded to P4.

### P4: Implementation (17:12 UTC)

```text
Task: Implement the service so the tests from step 3 pass. Change no test unless you show
me it is wrong, and say why.
Constraints: Public API is enroll() and drop() only. Standard library only. Requests
return a result code and never raise for bad input. Keep it small and readable.
Eval gate: pytest, ruff check, ruff format --check and mypy --strict must all pass.
Output: Gate results, the diff summary, and anything in the design you had to change and
why. Commit, then stop.
```

**Response:** implemented `CourseOffering` in `src/waitlist/service.py` (about 150 lines):
validation, enroll, drop, the skip-and-keep `_fill`, snapshot/events queries and
`check_invariants`.
**Gate:** `pytest` 36 passed · `ruff check` clean · `ruff format --check` clean ·
`mypy --strict` (on `src/`) no issues.
**Extra check by the AI:** forced `check_invariants` to always raise → 31 teardown errors,
proving the after-test invariant check really runs (the 5 constructor tests create no
offering).
**Test changes:** one, lint only: `tests/conftest.py` imports `Callable` from
`collections.abc` instead of `typing` (ruff UP035). No assertion changed.
**Design changes, made in DESIGN.md:**
1. Fill runs at the start of every validated request, not only enroll, so invariant 4
   holds after every operation. Consequence: invariant 5 reworded. A rejected request
   changes nothing for the requester but may carry a promotion already owed.
2. `SKIPPED_INELIGIBLE` is logged only when a learner is passed over in favour of someone
   behind them. Otherwise every request made while all waiters are ineligible would add
   log entries.
**Deviations flagged:** the lock is not added yet (step 5); `snapshot`, `events` and
`check_invariants` remain as read-only queries beside `enroll`/`drop`; `mypy --strict`
covers `src/` only. The existing concurrency test passes *without* a lock, which shows it
is too weak. Step 5 must fix that.

**Candidate's response to step 4:** no review comments; proceeded to P5.

### P5: Concurrency (17:16 UTC)

```text
Task: Make each enroll/drop atomic and prove it.
Rules: One lock per offering, held for the whole request. Add focused tests: many threads
enrolling into few seats, the same learner enrolling concurrently, the same drop sent
concurrently, mixed drops and enrolls.
Eval gate: (a) the tests pass 10 runs in a row; (b) temporarily remove the lock from
enroll, then from drop: the tests must fail every run. If they do not, make them
stronger and explain how. Restore the lock afterwards.
Output: A table of runs with and without the lock. Commit, then stop.
```

**Response:** `threading.Lock` per offering. `enroll`/`drop` take the lock and delegate to
`_enroll`/`_drop`; the read queries take it too. Four concurrency tests, using a barrier
and a helper that turns a crash in any thread into a test failure.
**First version failed gate (b):** with the lock removed from `enroll`, then from
`drop`, all 4 tests passed on 10 of 10 runs, so they proved nothing. **Strengthened:**
these tests use learner records that sleep 1 ms per lookup, which sits between the
service's checks and its writes, and the thread switch interval is cut to 1 µs. The
reason is explained in the test module's docstring.

| Version | Lock | Runs | Result |
| --- | --- | --- | --- |
| first tests | present | 10 | 4 passed, every run |
| first tests | removed from `enroll` | 10 | 4 passed, every run (too weak) |
| first tests | removed from `drop` | 10 | 4 passed, every run (too weak) |
| strengthened | present | 10 | 4 passed, every run (full suite: 39 passed, 10 of 10) |
| strengthened | removed from `enroll` | 10 | 2 failed every run: same-learner and mixed tests |
| strengthened | removed from `drop` | 10 | 2 failed every run: same-drop and mixed tests |

**Gate:** (a) pass and (b) pass. The service file was restored byte for byte after the
experiments (`cmp` check). ruff and `mypy --strict` are clean.
**Noted:** "many threads into few seats" alone does not catch a missing lock, because
there is no lookup between the capacity check and the write. The other tests cover it.

**Candidate's response to step 5:** no review comments; proceeded to P6.

### P6: Mutation evals (17:19 UTC)

```text
Task: Check that the tests catch real bugs.
Plant at least 8 single-line bugs in the service, one at a time: LIFO instead of FIFO,
capacity off by one, no duplicate check, no prerequisite check, no re-check at promotion,
no promotion on drop, repeated drop allowed, the opposite skip policy.
For each: run the suite, record failed/passed, restore the file.
Eval gate: Every mutant is caught. For any survivor, add a test until it is caught.
Output: A table of mutant, line, result. Confirm git diff is clean afterwards. Stop.
```

**Response:** 10 single-line mutants of `src/waitlist/service.py` (the 8 requested plus
"no duplicate-waitlist check" and "no fill before enroll"). Each was applied by a script,
the full suite run, and the original file written back.

| Mutant | Line | Result |
| --- | --- | --- |
| M1 LIFO instead of FIFO | 167 | caught: 7 failed |
| M2 capacity off by one (`<=`) | 78 | caught: 14 failed, 9 errors |
| M3 no duplicate-enroll check | 68 | caught: 4 failed |
| M4 no duplicate-waitlist check | 70 | caught: 3 failed |
| M5 no prerequisite check on enroll | 76 | caught: 4 failed |
| M6 no eligibility re-check at promotion | 167 | caught: 4 failed |
| M7 no promotion on drop | 101 | caught: 8 failed |
| M8 repeated drop allowed | 97 | caught: 3 failed |
| M9 opposite policy (skip and remove) | 175 | caught: 2 failed |
| M10 no fill before enroll | 66 | caught: 1 failed |

**Gate:** 10 of 10 caught, no survivors, so no tests added. `cmp` confirms the service
file is byte-identical to before; `git diff` was empty before this log entry.
**Weak spots noted (not gate failures):** M10 is caught by a single test
(`test_waiter_who_regains_eligibility_beats_newcomer_to_free_seat`) and M9 by two. These
are the policy-specific behaviours, so they are worth a second test each if time allows.

**Candidate's response to step 6:** no review comments; proceeded to P7.

### P7: CLI, README and CI (17:22 UTC)

```text
Task:
1. Add a minimal stdin CLI over the service for manual runs, with exit codes 0/1/2.
2. Write README.md: what it is, setup, test commands (including pytest -m acN), CLI
   example with its expected output, project layout.
3. Add GitHub Actions: tests on Python 3.10-3.13 on Linux, plus Windows and macOS; ruff;
   mypy; a CLI smoke test.
Eval gate: Clone the repo fresh into an empty directory, follow the README literally, and
report any step that does not work exactly as written. Push and confirm CI is green.
Output: Fresh-clone transcript and CI link. Stop.
```

**Response:**
- `src/waitlist/cli.py` and `__main__.py` (`python -m waitlist`): commands `learner`,
  `enroll`, `drop`, `show`, `events` on stdin, with `--capacity`, `--prereq`, `--course`.
  Exit 0 if every request succeeded, 1 if any enroll or drop was rejected, 2 for bad
  options or a line that is not a command. **Decision made by the AI, open for review:** a
  duplicate enroll (`ALREADY_ENROLLED` / `ALREADY_WAITLISTED`) counts as success, following
  A5 "harmless repeat". A small in-memory learner directory lives in the CLI module.
- `examples/demo.txt` walks through enroll, waitlist, a prerequisite rejection and skip and
  keep; `examples/demo.expected.txt` is its exact output.
- `tests/test_cli.py` (12 tests): the demo matches the expected file, **the README contains
  that expected output verbatim** (so the README example cannot drift), and every exit
  code. Suite: 51 passed.
- README: purpose and policy, setup, `pytest -m acN` with a marker table, static checks,
  CLI commands, exit codes, the example with its output, layout.
- `.github/workflows/ci.yml`: pytest on Ubuntu with Python 3.10 to 3.13, plus Windows and
  macOS on 3.12; a ruff and mypy job; a CLI smoke test that diffs the demo output against
  the expected file and checks exit codes 1 (demo) and 2 (missing `--capacity`). ruff and
  mypy are pinned in a `dev` extra (`ruff==0.17.6`, `mypy==2.3.1`) so CI and local runs
  agree. `.gitattributes` keeps text files LF so the diff works on Windows.

**Gate (fresh clone into an empty directory, README followed literally):**

| README step | Result |
| --- | --- |
| `git clone https://github.com/ummarvali/waitlist.git` | **Does not work as written yet:** it clones `main`, which holds only the empty README until this branch is merged. Reran with `-b feature/waitlist`. Becomes correct on merge; no change made |
| `cd waitlist`, `python3 -m venv .venv`, `source .venv/bin/activate` | works (Linux, Python 3.13) |
| `python -m pip install -e ".[dev]"` | works (run with `-q` added to shorten the transcript) |
| `python -m pytest -q` | 51 passed |
| `python -m pytest -q -m ac3` | 4 passed, 47 deselected |
| `python -m pytest -q tests/test_cli.py` | 12 passed |
| `ruff check`, `ruff format --check`, `mypy` | all clean |
| CLI example | output identical to the README block (`diff`), exit code 1 as documented |
| `git status` afterwards | clean (`.venv` is ignored) |

**Not tested locally:** the Windows commands in the README. While checking them I noticed
`python3` is often not on PATH on Windows, so I added `# Windows: py -m venv .venv`
(commit `1f0f74e`). The Windows CI job runs the tests and CLI smoke test, not the README's
PowerShell lines.

**CI:** run 46933237752 on `1f0f74e`: 7 of 7 jobs green (Ubuntu 3.10, 3.11, 3.12, 3.13;
Windows 3.12; macOS 3.12; ruff and mypy).
https://github.com/ummarvali/waitlist/actions/runs/46933237752

**Candidate's response to step 7:** no review comments; proceeded to P8. The decision that a
duplicate enroll counts as CLI success was not commented on.

### P8: Independent audit (17:28 UTC)

```text
Role: Act as the  panel for a senior engineer.
Task:
1. For every sentence of the brief, mark Met / Partial / Missing with evidence as a file,
   test name or doc section. "The AI said so" is not evidence.
2. List correctness bugs, each with a concrete input that gives wrong output.
3. Score with this rubric and show the arithmetic: correctness 25%, tests 20%, design
   15%, AI use and independent verification 20%, scope discipline 10%, docs/setup 10%.
4. List the questions you would ask me in a follow-up interview.
Constraints: Do not change any files. Separate what you checked from your judgement.
Output: Tables for 1-3, a numbered list for 4. Stop.
```

**Response:** the audit was delivered in the thread and kept outside the repository, because
the prompt forbade file changes (this entry is written at step 9 for the same reason). The
AI noted it was auditing its own code, so this is a self-audit, not an independent panel.
- Brief: 43 sentences, 33 Met, 7 Partial, 2 Missing (DL-7 limitations summary, planned for
  step 10; TB-3 rubric file, never supplied), 1 n/a. The Partial rows concerned independent
  review by the candidate (OBJ-2, CE-4, CE-5), the accept/edit/reject record (AC-10, DL-4),
  re-enrolment after a drop (PS-2) and submission completeness (CE-8).
- Six bugs, each reproduced with a probe script against commit `a87f652`:

| ID | Concrete input | Wrong output |
| --- | --- | --- |
| B1 | carol waits ineligible, alice drops (seat stays open), carol regains CS101, then `drop("bob")` | carol promoted, but `Result.promoted` was `None` |
| B2 | enrolled alice removed from records, then `drop("alice")` | `UNKNOWN_LEARNER`; seat stuck, nobody promoted |
| B3 | records return `" CS101"` for a CS101 prerequisite | `PREREQUISITE_NOT_MET` |
| B4 | `CourseOffering("CS201", 1, records, "CS101")` | prerequisites became `{C, S, 1, 0}` |
| B5 | a waiter becomes eligible while a seat is free | seat stays empty until the next request; `check_invariants()` raises meanwhile |
| B6 | the records system raises | `enroll` raises instead of returning a `Result` (state intact) |

- Score: 0.25×8.5 + 0.20×8.5 + 0.15×8.0 + 0.20×6.0 + 0.10×9.5 + 0.10×7.5 = 7.925, about
  7.9 out of 10. The lowest area was AI use and independent verification (6.0), because
  every gate so far was run by the AI.
- 12 interview questions.

**Gate:** `git status` and `git diff` were empty after the audit.

### P9: Fix accepted findings (17:37 UTC, second attempt)

The first attempt, at 17:32 UTC, still had the template placeholders and was not executed
(rule 5):

```text
Task: Fix findings [list the IDs you accept from step 8], and nothing else. I reject
[IDs] because [reason].
Rules: For each finding, first write a test that fails on the current code, then fix it.
Update every doc that describes changed behaviour. Run all gates after each fix and stop if
one fails.
Output: A table of finding, test added, files changed and before/after result. Push. Stop.
```

The AI replied with a recommendation per finding: accept B1-B4, reject B5 and B6, with a
reason for each. At 17:34 the candidate asked "should i now run the prompt 10 now"; the
AI said no, and gave an example first line: "Task: Fix findings B1, B2, B3, B4, and nothing
else. I reject B5, B6 because *(your reason in your own words)*." The candidate then sent:

```text
Task: Fix findings B1, B2, B3, B4, and nothing else. I reject B5, B6 because B5 is Fixing it needs an event from the records system, which is outside the brief. It's a documented skip-and-keep trade-off, so it goes in LIMITATIONS at step 10 and B6 is It's an infrastructure failure, not a bad request. Raising is right, state stays intact, and it's a limitation
Rules: For each finding, first write a test that fails on the current code, then fix it.
Update every doc that describes changed behaviour. Run all gates after each fix and stop if
one fails.
Output: A table of finding, test added, files changed and before/after result. Push. Stop.
```

**Candidate's decisions:** accept B1-B4; reject B5 and B6. The IDs follow the AI's
example line, and both reasons are the AI's recommendation wording from 17:32 pasted in.

**Response:** one commit per finding. In each, the new test was run against the unchanged
code and failed, then the fix was made and all gates were run: pytest, ruff check, ruff
format, mypy, and the CLI demo diff with exit code 1.

| Finding | Test added | Files changed | Before | After | Commit |
| --- | --- | --- | --- | --- | --- |
| B1 | `test_drop_reports_every_learner_it_promotes_including_one_owed`, `test_enroll_reports_a_promotion_it_triggered` | `models.py`, `service.py`, `DESIGN.md` §2, 4 test files | 2 failed: `'dave' == ('carol', 'dave')`, `None == ('carol',)` | 53 passed | `82bc15b` |
| B2 | `test_enrolled_learner_missing_from_records_can_still_drop` | `service.py`, `conftest.py` (`FakeRecords.remove`), `DESIGN.md` §2 | 1 failed: `UNKNOWN_LEARNER is DROPPED` | 54 passed | `be41dd4` |
| B3 | `test_course_ids_from_records_are_trimmed_like_prerequisites` | `service.py`, `DESIGN.md` §6 | 1 failed: `PREREQUISITE_NOT_MET is ENROLLED` | 55 passed | `339e36f` |
| B4 | `test_a_single_string_as_prerequisites_is_refused` | `service.py`, `DESIGN.md` §2 | 1 failed: `DID NOT RAISE ValueError` | 56 passed | `3ad03fc` |

**Gate:** all gates pass after each fix. Exception: the first gate run after B1 failed
`ruff check` (I001, import order of the new `dataclasses` import). It was fixed with
`ruff --fix` within the same fix before moving on, and the rerun passed.
**Changed existing tests (disclosed):** B1 changes `Result.promoted` from `str | None` to a
tuple, so 8 existing assertions changed from `"carol"` / `None` to `("carol",)` / `()`
(in `test_drop_and_promotion.py`, `test_invalid_requests.py` and `test_concurrency.py`).
Their expectations are otherwise unchanged.
**Unchanged:** CLI output for the README demo (diff identical), README.

**Candidate's response to step 9:** no review comments; proceeded to P10.

### P10: Deliverables (17:42 UTC)

```text
Task: Assemble the deliverables from this session's real history:
- docs/AI_USAGE.md: every prompt I sent, verbatim, with a summary of your response, what I
  accepted, edited or rejected, the files it informed, and the gate evidence.
- docs/LIMITATIONS.md: limitations and follow-up risks found within scope.
- docs/TRACEABILITY.md: each sentence of the brief mapped to its evidence.
Leave a section in AI_USAGE.md headed "Candidate's own verification" empty for me.
Constraints: Record only what actually happened. Do not polish my prompts.
Output: Push, give me the PR link, stop.
```

**Response:**
- This file: added the disclosure of the earlier attempt, the summary table, the
  verbatim P2 and P9 attempts that were not executed, a list of non-prompt messages,
  and an empty section for the candidate's own verification. The candidate later had the
  list and the empty section removed. Two corrections to earlier entries, both made to match the
  session history:
  - P2 now says A2 came from the template's example text and that the "because" was left
    blank, gives the step 2 gate result, which had been reported only in the thread, and
    shows the not-executed attempt in full.
  - P9 now shows the not-executed attempt and says that the accepted IDs and the reasons
    came from the AI's recommendation.
  - The P5 table's "v1/v2" labels became "first tests/strengthened" so they are not
    confused with the earlier repository.
- `docs/LIMITATIONS.md`: 16 items, including B5 and B6 with the candidate's reasons for
  not fixing them, the unconfirmed decisions A3-A10, and that every gate so far was run by
  the AI.
- `docs/TRACEABILITY.md`: the 43 brief sentences with status and evidence. 36 are Met,
  3 Partial (PS-2, CE-5, CE-8), 2 need the candidate (OBJ-2, CE-4), 1 is n/a (TB-1) and 1
  was not supplied (TB-3). `REQUIREMENTS.md` now points to it instead of carrying an empty
  Evidence column. README links both new files.

**Gate:**
- A script compared each prompt saved during the session with this file. All executed
  prompts and all not-executed attempts appear verbatim.
- All 28 test names cited in TRACEABILITY.md exist in the collected suite, and its 43 IDs
  match REQUIREMENTS.md in order.
- 56 tests pass; ruff, mypy and the CLI demo diff are unchanged.

**Candidate's response to step 10:** no review comments. P11 followed.

### P11: Close remaining gaps (17:58 UTC)

```text
fix all the things and score it out of 10
```

**Scope taken:** the gaps the AI could close itself from the latest review. It did not
fill in the "Candidate's own verification" section, confirm decisions A3-A10, or merge
the pull request, because those are the candidate's to do.

**Response:**
- **PS-2, "a learner may enroll only once":** DESIGN.md §6 now states the reading (one
  active record per learner; a learner who drops may enroll again, at the back of a full
  course's queue). New test `test_learner_who_dropped_can_enroll_again_and_joins_the_back`
  documents the existing behaviour, so it passed when added.
- **New `tests/test_invariants.py`:**
  - `test_random_sequences_match_a_simple_model_and_keep_invariants` runs 300 seeded
    sequences of 60 random enrolls, drops and eligibility changes. It compares the service
    after every step with a separate simple model: who is enrolled, the exact queue, and
    that each request promotes exactly the first eligible waiters, one per free seat.
  - `test_checker_detects_each_kind_of_corruption` corrupts state five ways and checks that
    `check_invariants()` names each one.
- **The first version of the random test missed M9 and M10.** It checked promotions
  against the service's own queue, so skip and remove looked consistent, and eligibility
  changes rarely hit waiting learners. The fixes were to keep a separate model of the queue
  and to aim most eligibility changes at learners who are waiting. In the same re-run, the
  AI's first rewrite of M8 changed no behaviour, so nothing could catch it; it was
  rewritten to remove the "not enrolled" check, as at step 6.
- **The second version then failed on correct code.** After an eligibility change, a
  request with an invalid or unknown id is rejected before fill runs, so a seat can stay
  open (LIMITATIONS 1). The test now checks invariants only after validated requests,
  with a comment saying why.

**Gate:** 64 passed; ruff, ruff format, mypy and the CLI demo diff pass. The 10 mutants
from step 6, re-run against the new suite by a script that restored `service.py`
afterwards (`cmp` identical):

| Mutant | Step 6 | Step 11 | Random model test |
| --- | --- | --- | --- |
| M1 LIFO | 7 failed | 11 failed | caught |
| M2 capacity `<=` | 14 failed, 9 errors | 22 failed, 9 errors | caught |
| M3 no duplicate-enroll check | 4 | 6 | caught |
| M4 no duplicate-waitlist check | 3 | 4 | caught |
| M5 no prerequisite check | 4 | 6 | caught |
| M6 no re-check at promotion | 4 | 8 | caught |
| M7 no promotion on drop | 8 | 9 failed, 1 error | caught |
| M8 repeated drop allowed | 3 | 6 | caught |
| M9 skip and remove | 2 | 4 | caught |
| M10 no fill before enroll | 1 | 3 | caught |

### P12: Close the gaps found in the end-to-end review (2026-12-02, 18:44 UTC)

```text
except the human review fix all the gaps and do a full end to end review again and score this
```

**Scope taken:** the gaps from the AI's previous review that did not need the candidate.
The candidate's own verification and decisions A4-A10 were left to the candidate.

**Response:**
- **One records lookup per learner per request** (`ac1cf36`). `enroll` and `drop` asked the
  records system about the same learner up to three times (validation, prerequisite check,
  skip logging). A per-request cache now gives one lookup per learner and one consistent
  view of eligibility for the whole request. New test
  `test_each_request_looks_each_learner_up_at_most_once`.
- **UTC timestamp on every event** (`1e352b0`), for the audit log. CLI output unchanged.
  New test `test_events_carry_utc_timestamps_in_order`.
- **DESIGN corrections** (`8a4bfcd`): when tests call `check_invariants()`, invariant 4
  holds after every *validated* request, the one-lookup rule, the event timestamp.
- **LIMITATIONS and test markers** (`685a0f5`): pending decisions are A4-A10, not A3-A10;
  the two new tests carry no acceptance-criterion marker, because they test neither.

**Gate (2026-12-02):** each new test failed on the previous code first. 66 passed; ruff,
ruff format and mypy clean; CLI demo identical; CI 7 of 7 green on `main`.

**Effect on the P5 evidence:** the lookup cache lives on the offering, so it is shared state
that the lock now also protects. With the lock removed from `enroll`, 3 concurrency tests
fail instead of the 2 recorded at P5: `test_many_threads_enrolling_into_few_seats` now fails
too, with `TypeError: 'NoneType' object does not support item assignment`. The candidate
found this difference in their own run ([CANDIDATE_REVIEW.md](CANDIDATE_REVIEW.md) §4).

**Gate re-run (2026-12-03, while writing this entry):** all gates pass; with the lock
removed from `enroll`, 3 failed and 1 passed on 3 of 3 runs; the 10 mutants from step 6:

| Mutant | Step 11 | 2026-12-03 |
| --- | --- | --- |
| M1 LIFO | 11 failed | 11 failed |
| M2 capacity `<=` | 22 failed, 9 errors | 23 failed, 9 errors |
| M3 no duplicate-enroll check | 6 | 6 |
| M4 no duplicate-waitlist check | 4 | 4 |
| M5 no prerequisite check | 6 | 6 |
| M6 no re-check at promotion | 8 | 9 |
| M7 no promotion on drop | 9 failed, 1 error | 10 failed, 2 errors |
| M8 repeated drop allowed | 6 | 6 |
| M9 skip and remove | 4 | 4 |
| M10 no fill before enroll | 3 | 3 |

The randomized model test catches all 10. `service.py` was restored after each mutant and
`git status` was clean.

**Candidate's response to step 12:** no review comments.

### P13: Candidate review (2026-12-03, 11:29 to 12:15 UTC)

The candidate ran their own checks on their machine, using commands the AI suggested, and
kept the raw log ([review-log.txt](review-log.txt)). Then, verbatim (the output of
`uname -a` is shortened to remove the machine's name):

```text
give me a templete with records ...i will add my human touch
```
```text
uname -a
[Linux ... 6.6.87.2-microsoft-standard-WSL2 ... x86_64 GNU/Linux] ..this is the sytem info ..for the rest you answer i will review it as you know the facts for all of this
```
```text
keep all ..i need you to focus more on the words mention here ..for example this one only enrolled learners can drop 	"Dropping an enrolled learner opens a seat", and invalid drops "return clear results"..so i ask there should no option avalaible for not enrolled correct
```
```text
fix traceability
```

**Response:**
- A template with the candidate's recorded counts filled in and every explanation left blank.
  It was first committed unfilled; the candidate removed it (`41c32f4`).
- At first the AI declined to write the candidate's explanations and offered questions to
  answer instead. After the second message it drafted sections 1-5 of
  [CANDIDATE_REVIEW.md](CANDIDATE_REVIEW.md) from the candidate's log, re-running each check
  itself to confirm the counts, and the file says which parts the AI drafted.
- For A4-A10 the AI quoted the brief sentence behind each recommendation and recommended
  keeping all seven. The candidate replied "keep all"; DESIGN.md marks them "Confirmed by
  candidate". The AI confirmed that a learner who is not enrolled cannot drop: they get
  `NOT_ENROLLED` and nothing changes, as three existing tests show.
- At "fix traceability", AC-10, DL-4 and DL-5 were marked Partial because P12 was not yet
  logged. This entry and P12 close that gap, and those rows are Met again.

**Gate:** docs only; 66 passed; CI 7 of 7 green (PR #2).

**Candidate's response to step 13:** decided A4-A10 (keep all); merged PR #2.

### P14: Fix the findings of an independent review (2026-12-03, 12:44 UTC)

The candidate asked the AI for an independent, line-by-line review of `main` (not listed:
it changed no files). It reported four findings, F1-F4, and the candidate replied:

```text
fix all
```

**Findings and response:**
- **F1 (medium): LIMITATIONS 2 claimed that a records-system failure leaves state unchanged.
  It did not.** Reproduced: alice drops, the lookup for bob (waiting) raises during fill,
  `drop` raises, but alice's seat is already gone and `DROPPED` is logged. The caller gets
  an error for a drop that happened. The same could happen to an enroll after fill promoted
  an owed learner and then failed on the next waiter. Fix: `enroll` and `drop` now run
  through one `_request` method that copies the enrolled set, the waitlist and the event
  count, and restores them if anything raises. Tests written first:
  `test_records_failure_during_drop_undoes_the_drop` and
  `test_records_failure_after_an_owed_promotion_undoes_the_promotion` (no ac marker: a
  records outage is not an invalid request). Both failed on the previous code.
- **F2 (low):** LIMITATIONS heading "Design decisions not yet confirmed" above an item that
  says they are confirmed. Now "Design decisions".
- **F3 (low):** DESIGN said "Status: draft for review (step 2)". Now says A1-A10 are
  confirmed.
- **F4 (nit):** DESIGN §6 called the lock's critical sections "tiny", but the lock is held
  during records lookups. It now states that cost and points to LIMITATIONS 9.
- **F5**, that review sections 2-5 were drafted by the AI and no predictions were written,
  is the candidate's to address and was not changed.

**Gate:** the 2 new tests failed first; 68 passed; ruff, ruff format and mypy clean; CLI
demo identical, exit 1. With the undo removed, exactly the 2 new tests fail. The 10 mutants
from step 6 are all caught (M1 12 failed; M2 25 failed, 9 errors; M3 6; M4 4; M5 6; M6 11;
M7 11 failed, 2 errors; M8 6; M9 4; M10 4), each by the randomized model test too.
`service.py` was restored after each experiment and `git status` showed only this step's
changes.

**Effect on the lock check:** `enroll` and `drop` now share one `with self._lock:`, so the
command used in [CANDIDATE_REVIEW.md](CANDIDATE_REVIEW.md) §4 (replace the first
`with self._lock:`) now removes the lock from both. That fails all 4 concurrency tests
(3 of 3 runs), compared with 3 when it removed the lock from `enroll` only.

**Candidate's response to step 14:** no review comments.

### P15: Fix the assessor's drop finding (2026-12-07, 09:50 UTC, after submission)

This step was made after the submission (tag `submission` = 97ffc10) and is not part of it.
The candidate pasted the assessor's main finding and asked the AI whether it was correct
(not listed: it changed no files). The finding: a waiting learner who was passed over when a
seat opened, then regained eligibility, and then asked to drop, was promoted by `drop`'s
fill and then dropped from that seat, ending neither enrolled nor waiting, against DESIGN.md
A6. The AI reproduced it through the CLI and confirmed it, and the candidate replied:

```text
yes ..just raise a PR ...nothing goes to master
```

**Response:** `_drop` now records whether the learner is enrolled before the fill runs and
decides `NOT_ENROLLED` from that. The owed promotion still happens, so the learner gets the
seat and the result reports it. Test written first:
`test_drop_by_waiting_learner_owed_a_seat_is_rejected_and_keeps_the_seat` (ac5). It failed
on the previous code with `DROPPED is not NOT_ENROLLED`.

**Gate:** the new test failed first; 69 passed; ruff, ruff format and mypy clean; CLI demo
identical, exit 1.

**Candidate's response to step 15:** no review comments.
