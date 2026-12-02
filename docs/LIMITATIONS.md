# Limitations and follow-up risks

These are limits of this slice that were found while building and auditing it. Everything here
is within the brief's scope. Product features the brief excludes, such as a catalog or
payments, are not listed. Where an item came from the step 8 self-audit, its finding ID
(B5, B6) is given; see [AI_USAGE.md](AI_USAGE.md).

## Behaviour

1. **A free seat can wait for the next request (B5, not fixed: candidate's decision).**
   Under skip and keep, a seat freed while everyone waiting is ineligible stays empty. If a
   waiting learner later becomes eligible, nothing tells the service, so the seat is filled
   only at the next `enroll` or `drop` for this offering. Until then, `check_invariants()`
   reports "open seat while an eligible learner waits". The candidate rejected a fix
   because it needs an event from the records system, which is outside the brief.
   Follow-up: have the records system publish a "completion changed" event that triggers
   fill, or run a periodic sweep.
2. **A records-system failure raises (B6, not fixed: candidate's decision).** If
   `LearnerRecords.completed_courses` raises, `enroll` or `drop` raises the same exception
   instead of returning a `Result`. The lock is released and state is unchanged. The
   candidate treats this as an infrastructure failure, not a bad request. Follow-up: decide
   on retry and timeout behaviour at the integration boundary.
3. **Re-enrolling after a drop is allowed.** The brief says "A learner may enroll only
   once". This slice reads that as "no duplicate active enrollment". A learner who drops
   can enroll again, and joins the back of the waitlist if the course is full. That reading
   is not stated in DESIGN.md and has no test of its own. It was raised at step 8 but was
   not among the findings accepted at step 9.
4. **A waiting learner cannot leave the waitlist.** `drop` applies to enrolled learners
   only (DESIGN A6), so a waiting learner who wants out gets `NOT_ENROLLED` and keeps their
   place.
5. **The queue can hold learners who never qualify.** That is the cost of skip and keep.
   Such a learner is logged `SKIPPED_INELIGIBLE` each time someone behind them is
   promoted, so the event log grows with every promotion.
6. **Enrolled learners are not re-checked.** A learner who loses a prerequisite after
   enrolling keeps their seat. Eligibility is checked only on request and at promotion
   (DESIGN A3).
7. **Ids are exact.** Learner and course ids are case-sensitive; only surrounding
   whitespace is ignored. `cs101` does not satisfy `CS101`.

## Design decisions not yet confirmed

8. **DESIGN.md decisions A3 to A10 are AI recommendations marked "pending confirmation".**
   The candidate decided A1 (skip and keep) and A2 (all listed prerequisites). The rest
   were applied as recommended and have not been reviewed. One of them, that a duplicate
   enroll counts as success (CLI exit 0), was decided by the AI at step 7.

## Scale and concurrency

9. **One lock per offering, held across records lookups.** Every request for an offering
   is serialised, including the time spent asking the records system. A slow records
   system slows every request for that offering.
10. **Fill does more work as the queue grows.** Each request runs fill first. While a seat
    is free, fill looks up every waiting learner in the records system to find the first
    eligible one. With a long queue of ineligible learners, that is one records lookup per
    waiter per request.
11. **In memory, one process.** State is lost on restart, and `threading.Lock` does not
    protect against a second process. DESIGN §5 maps the design to one database
    transaction per request with `SELECT ... FOR UPDATE` and unique constraints. That
    mapping is described, not built or tested.
12. **The concurrency tests rely on timing.** They catch a missing lock by making records
    lookups sleep 1 ms and setting the thread switch interval to 1 µs (step 5). That
    proved reliable here, at 10 of 10 runs with and without the lock, and in CI on Linux,
    Windows and macOS. It is still probabilistic, and it has not been tried on the
    free-threaded (no-GIL) build of Python 3.13.

## Testing and evidence

13. **Some policy behaviours have few tests.** At step 6, "no fill before enroll" (M10)
    was caught by one test and "skip and remove" (M9) by two. Step 9 added tests that also
    exercise fill before a request, but the mutants were not re-run.
14. **Untested commands.** The README's Windows PowerShell lines were not run; CI runs the
    tests and the CLI smoke test on Windows under bash.
15. **All verification so far was run by the AI.** Every gate in AI_USAGE.md was run by
    the AI that wrote the code, and the step 8 audit was a self-audit. The candidate's own
    checks belong in the "Candidate's own verification" section of AI_USAGE.md.
16. **The rubric file was not supplied.** The brief refers to
    `Course-Registration-Rubric-Score.md`, which was not available. The self-audit used the
    weights given in prompt P8 instead.
