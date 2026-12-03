# Candidate review

**Who wrote what.** I, the candidate, ran every check below myself, on my own machine, on
2026-12-03. The commands were suggested by the AI. The explanations in sections 2 to 5 were
drafted by the AI from my terminal log, at my request; I read them and checked them against
my own run. The decisions in section 6 are mine. I did not write predictions before running
the checks. The raw terminal log is [review-log.txt](review-log.txt), unedited, including
two runs where the prediction notes were left blank.

## 1. What I ran

- Machine: Windows laptop, WSL2 (Linux 6.6.87.2-microsoft-standard-WSL2, x86_64)
- Python 3.12.3, a fresh clone of `main`, in a virtual environment

| Check | Result |
| --- | --- |
| `python -m pytest -q` | 66 passed |
| ruff | clean |
| mypy | clean |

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

This is skip and keep (DESIGN A1, which I chose). When a seat opens, `_fill` walks the
waitlist from the front and promotes the first learner who is eligible now. bob is first but
no longer has CS101, so he is passed over and logged `SKIPPED_INELIGIBLE`, but not removed:
he stays #1 and will be checked again at the next promotion. carol is the first eligible
learner, so she gets the seat.

## 3. Planted bugs

One line changed at a time in `src/waitlist/service.py`, full suite run, file restored with
`git checkout -- src`.

| Bug | Change | Result |
| --- | --- | --- |
| A | `_fill` no longer removes a promoted learner from the `_waiting` index | 3 failed, 12 errors |
| B | Position reported to a learner who asks again while waiting is off by one | 2 failed |
| C | The guard that refuses a single string as the prerequisite list is disabled | 1 failed |

- **Bug A.** The 3 failures are two concurrency tests and the randomized model test. The
  12 errors are not test bodies failing: they come from `tests/conftest.py`, which runs
  `check_invariants()` after every passing test. It reports "waitlist has duplicates or its
  index is out of sync; learner both enrolled and waitlisted". So a bug that ordinary
  assertions miss is still caught by the invariant check, in 15 tests in total.
- **Bug B.** Caught by `test_duplicate_waitlist_request_keeps_original_position` and
  `test_waiting_ineligible_learner_asking_again_keeps_position`. That line is only used for a
  repeated request from a learner who is already waiting, and both such tests catch it.
- **Bug C.** Caught only by `test_a_single_string_as_prerequisites_is_refused`. This is
  constructor misuse, not request handling, so one direct test covers it, but it has no
  second line of defence.

## 4. Concurrency: lock removed from `enroll`

`with self._lock:` in `enroll` replaced with `if True:`; `tests/test_concurrency.py` run
three times.

| Run | Result |
| --- | --- |
| 1 | 3 failed, 1 passed |
| 2 | 3 failed, 1 passed |
| 3 | 3 failed, 1 passed |

- **Why 3 and not the 2 recorded in AI_USAGE P5.** P5 was measured before commit `ac1cf36`
  ("Look each learner up in records at most once per request"), which added a per-request
  lookup cache stored on the offering. Without the lock, one thread's request ends and sets
  the cache to `None` while another thread is still using it, so
  `test_many_threads_enrolling_into_few_seats` now fails too, with
  `TypeError: 'NoneType' object does not support item assignment`. P5's own note says that
  test did not catch a missing lock at the time. The lock now also protects that cache.
- **Why the records lookup sleeps 1 ms in these tests.** The race happens between the
  service's checks (already enrolled? seat free?) and its writes. That window is tiny, so
  without help, threads almost never switch inside it and the tests pass even with no lock
  (P5's first version did exactly that). The lookup sits inside the window, so making it
  sleep 1 ms, with the thread switch interval cut to 1 µs, forces a switch there.
- **Why one test still passed.** `test_same_drop_sent_concurrently_drops_and_promotes_once`
  only sends drops, and `drop` still had its lock.

## 5. Gaps

- The string-prerequisite guard has a single test (Bug C).
- The lock evidence in AI_USAGE P5 is out of date: it records 2 failures, and the current code
  gives 3 (section 4).
- The concurrency tests depend on timing; they failed 3 of 3 runs here, but that is evidence,
  not proof (LIMITATIONS 12).
- I did not write predictions before running these checks.

## 6. Design decisions A4 to A10

I reviewed the decisions the AI recommended in [DESIGN.md](DESIGN.md) and kept all seven.
The AI showed me the brief's wording behind each one; DESIGN.md now marks them confirmed.

| ID | Decision | Keep or change | Why |
| --- | --- | --- | --- |
| A4 | Ineligible learner is rejected, not waitlisted | Keep | Backed by the brief: the brief says "When the course is full, eligible learners join the waitlist" |
| A5 | Duplicate enroll is a harmless repeat | Keep | Backed by the brief: "duplicate enrollment requests do not create duplicate records" |
| A6 | Drop applies to enrolled learners only | Keep | Backed by the brief: "Dropping an enrolled learner opens a seat"; invalid drops "return clear results" |
| A7 | In-process service plus a thin CLI | Keep | Backed by the brief: "a small service or command-line prototype with an in-memory store"; no frontend |
| A8 | One lock per offering | Keep | Backed by the brief: "add a focused concurrency test where practical" |
| A9 | Proceed without the rubric file and disclose it | Keep | Backed by the brief: the rubric file was not supplied; the brief asks for candour |
| A10 | Result codes, not exceptions, for bad input | Keep | Backed by the brief: "Invalid requests ... return clear results without corrupting ... state" |
