# AI prompt and use record

Running log, written as each step happens (rule 6 of prompt P0). Prompts are verbatim,
typos and unfilled placeholders included.

**Tool:** Claude (Anthropic) in a Claude project thread, with a cloud workspace that can
read the brief, run Python and push to this repository.

**Disclosure:** the sequence of prompts used here (P0 working agreement, then one prompt per
step with an eval gate) was planned with AI help before this session started. The
candidate sends each prompt, reviews each gate, and makes every decision.

**Sensitive data:** none. Prompts contain only the brief and this repository.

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
step 2; `[name]` was left unfilled in the prompt.
**Decision:** P1 was re-sent unchanged at 17:02 UTC; not re-executed.

### P2: Decisions and design spec (17:07 UTC, third attempt)

Attempts at 16:55 and 17:07 UTC contained the template placeholder on the Decisions line
and were not executed (rule 5: decisions are the candidate's). The executed prompt:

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

**Candidate's decisions:** A1 = skip and **keep** (overruling the AI's recommendation of
skip and remove); A2 = all listed prerequisite courses completed. A3-A10 were not stated,
so DESIGN.md applies the AI's recommendations for them and marks each "pending
confirmation".
**Response:** wrote [DESIGN.md](DESIGN.md). Consequences of skip-and-keep that the AI
worked through: invariant 4 becomes "no open seat while an *eligible* learner waits"
rather than "no open seat while anyone waits"; promotion ("fill") must also run before
every enroll, so a waiter who regains eligibility gets a free seat before a newcomer.
**Gate:** see step 2 gate in the thread; result recorded below once reviewed.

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
| v1 | present | 10 | 4 passed, every run |
| v1 | removed from `enroll` | 10 | 4 passed, every run (too weak) |
| v1 | removed from `drop` | 10 | 4 passed, every run (too weak) |
| v2 | present | 10 | 4 passed, every run (full suite: 39 passed, 10 of 10) |
| v2 | removed from `enroll` | 10 | 2 failed every run: same-learner and mixed tests |
| v2 | removed from `drop` | 10 | 2 failed every run: same-drop and mixed tests |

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
