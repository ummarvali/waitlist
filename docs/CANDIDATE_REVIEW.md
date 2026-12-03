# Candidate review

<!--
TEMPLATE. Every line marked ✍️ must be replaced with your own words before you commit.
Everything else is copied from your own terminal log (~/review-log.txt) on 2026-12-03.
Check that nothing is left with:  grep -n "✍️" docs/CANDIDATE_REVIEW.md   (it should print nothing)
Delete this comment block when you are done.
-->

This section was written by me, the candidate. It records checks I ran myself on my own
machine, after the AI-assisted build described in [AI_USAGE.md](AI_USAGE.md).
The commands for these checks were suggested by the AI; I ran them and wrote the
conclusions below. I did not write predictions before running them.

## 1. What I ran

- Machine: ✍️ (for example: Windows laptop, WSL Ubuntu)
- Python 3.12.3, in a fresh clone of `main`, in a virtual environment with `pip install -e ".[dev]"`
- Full log kept at `~/review-log.txt`

| Check | Command | Result |
| --- | --- | --- |
| Tests | `python -m pytest -q` | 66 passed |
| Lint | `ruff check .` | clean |
| Types | `mypy` | clean |

✍️ Anything that surprised you during setup, or "nothing".

## 2. Scenario: an ineligible learner at the front of the waitlist

Capacity 1, prerequisite CS101. alice enrols, bob and carol wait, then bob's CS101 is
removed and alice drops.

```
DROPPED: alice dropped CS201. carol promoted from the waitlist.
enrolled 1/1: carol
waitlist: bob
  5 SKIPPED_INELIGIBLE bob missing CS101
  6 PROMOTED           carol
```

✍️ In your words: why was bob skipped but kept, and is that the behaviour you want? (DESIGN A1)

## 3. Planted bugs

I changed one line at a time, ran the full suite, then restored the file with
`git checkout -- src`.

| Bug | Line changed in `src/waitlist/service.py` | Result |
| --- | --- | --- |
| A | `_fill`: promoted learner no longer removed from `_waiting` | 3 failed, 12 errors |
| B | `_enroll`: waitlist position off by one (`index(lid)` instead of `index(lid) + 1`) | 2 failed |
| C | `__init__`: guard against a single string as prerequisites disabled | 1 failed |

- Bug A: ✍️ what the 12 errors are (hint: the invariant check that runs after every test in `tests/conftest.py`) and what that tells you
- Bug B: ✍️ which tests caught it and whether that is enough
- Bug C: ✍️ only one test caught it. Is that a gap?

## 4. Concurrency: lock removed from `enroll`

I replaced `with self._lock:` in `enroll` with `if True:` and ran `tests/test_concurrency.py`
three times.

| Run | Result |
| --- | --- |
| 1 | 3 failed, 1 passed |
| 2 | 3 failed, 1 passed |
| 3 | 3 failed, 1 passed |

AI_USAGE P5 records 2 failures for this check, and I saw 3.

- ✍️ Why do you think the count differs?
- ✍️ Why does the test need the records lookup to sleep 1 ms?
- ✍️ Why did one test still pass? (hint: which method still had its lock)

## 5. Gaps I found

- ✍️ (for example: the string-prerequisite guard has a single test)
- ✍️ anything else you noticed, or would not trust yet

## 6. Design decisions A4 to A10

I reviewed the decisions the AI recommended in [DESIGN.md](DESIGN.md).

| ID | Decision | Keep or change | Why |
| --- | --- | --- | --- |
| A4 | Ineligible learner is rejected, not waitlisted | ✍️ | ✍️ |
| A5 | Duplicate enroll is a harmless repeat | ✍️ | ✍️ |
| A6 | Drop applies to enrolled learners only | ✍️ | ✍️ |
| A7 | In-process service plus a thin CLI | ✍️ | ✍️ |
| A8 | One lock per offering | ✍️ | ✍️ |
| A9 | Proceed without the rubric file and disclose it | ✍️ | ✍️ |
| A10 | Result codes, not exceptions, for bad input | ✍️ | ✍️ |

✍️ One or two lines: what you would do next if you had another day.
