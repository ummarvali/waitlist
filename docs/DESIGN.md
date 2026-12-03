# Design: enrollment and waitlist for one course offering

Status: decisions A1-A10 confirmed by the candidate. Requirement IDs in brackets refer to
[REQUIREMENTS.md](REQUIREMENTS.md).

## Decisions

| # | Question | Decision | Source |
| --- | --- | --- | --- |
| A1 | Ineligible learner at the front of the waitlist | **Skip and keep**: passed over for this seat, keeps their place, re-checked at every later promotion | Candidate, prompt 2 |
| A2 | What "prerequisite" means | **All listed prerequisite courses completed** | Candidate, prompt 2 |
| A3 | When eligibility is checked | On the enroll request and again at each promotion | Required by A1; AI recommendation |
| A4 | Ineligible learner asks to enroll | Rejected; not enrolled, not waitlisted | Confirmed by candidate, 2026-12-03: the brief says "When the course is full, eligible learners join the waitlist" |
| A5 | Duplicate enroll | Harmless repeat: current state returned, nothing changes | Confirmed by candidate, 2026-12-03: "duplicate enrollment requests do not create duplicate records" |
| A6 | Drop for a learner who is not enrolled | Rejected as `NOT_ENROLLED`; no waitlist withdrawal | Confirmed by candidate, 2026-12-03: "Dropping an enrolled learner opens a seat"; invalid drops "return clear results" |
| A7 | Interface | In-process Python service plus a thin stdin CLI | Confirmed by candidate, 2026-12-03: "a small service or command-line prototype with an in-memory store"; no frontend |
| A8 | Concurrency | One lock per offering, plus a focused concurrency test | Confirmed by candidate, 2026-12-03: "add a focused concurrency test where practical" |
| A9 | Rubric file not supplied | Proceed on the brief's stated priorities and disclose it | Confirmed by candidate, 2026-12-03: the rubric file was not supplied; the brief asks for candour |
| A10 | Reporting bad requests | Result codes, never exceptions for request input | Confirmed by candidate, 2026-12-03: "Invalid requests ... return clear results without corrupting ... state" |

## 1. Service boundary

One `CourseOffering` owns all state for one offering: course id, capacity, prerequisite
set, enrolled learners, waitlist. Public commands: `enroll(learner_id)` and
`drop(learner_id)`. Queries: `snapshot()` (immutable copy of state) and `events()`
(audit log). Prerequisite data comes from a `LearnerRecords` interface (learner id to
completed course ids); an in-memory implementation stands in for a student-records
system. Out of scope [SB-1, SB-2]: catalog, multiple offerings, UI, auth, persistence,
waitlist withdrawal, configurable policies [SB-5].

## 2. Data and API design

State inside `CourseOffering`:

- `enrolled`: insertion-ordered set of learner ids.
- `waitlist`: FIFO sequence of learner ids, plus a set index for O(1) duplicate checks.
- `events`: append-only list of `(seq, kind, learner_id, detail, at)`, where `at` is the
  time in UTC.

Every command returns `Result(outcome, learner_id, message, position?, promoted)` and
never raises for bad input [A10]. `promoted` lists, in order, every learner the request
moved off the waitlist, including a promotion owed from before it (section 4); the
message names them too. It is empty when nobody was promoted. Constructor misuse
(capacity < 1, blank course id, prerequisites given as one string instead of a
collection) raises `ValueError`, since that is a programming error, not a request.

| Outcome | State changes | When |
| --- | --- | --- |
| `ENROLLED` | yes | Seat free and eligible |
| `WAITLISTED` | yes | Full and eligible |
| `DROPPED` | yes | Was enrolled; `promoted` lists who took a seat, if anyone |
| `ALREADY_ENROLLED` / `ALREADY_WAITLISTED` | no | Duplicate request [A5] |
| `PREREQUISITE_NOT_MET` | no | Missing courses listed in `message` [A4] |
| `NOT_ENROLLED` | no | Drop of a learner not enrolled, including a repeated drop [A6] |
| `UNKNOWN_LEARNER` / `INVALID_REQUEST` | no | Id not in records (except a drop by an enrolled learner, which needs no record) / not a non-empty string |

## 3. Enrollment and capacity invariants

Invariants 1-4 are checked by `check_invariants()`, which raises `InvariantViolation`
(not `assert`, so it survives `python -O`). Every test that builds an offering calls it
when the test ends, and the randomized test calls it after every validated request.
Invariant 4 reads current eligibility, which can change between requests. Invariant 5 is
checked by tests comparing `snapshot()` and `events()` before and after.

1. `len(enrolled) <= capacity`.
2. No duplicates within `enrolled` or within `waitlist`; the waitlist index equals the
   waitlist's contents.
3. No learner is both enrolled and waitlisted.
4. **No seat is left open while an eligible learner waits**: after every validated
   request, if `len(enrolled) < capacity` then no waitlisted learner is eligible. (Under A1
   the waitlist may be non-empty while a seat is free, if everyone waiting is ineligible.
   A waiter who becomes eligible between requests gets the seat at the next validated
   request; a request rejected as an invalid or unknown id does not run fill.)
5. A rejected request makes no change on behalf of the requester. The only change it can
   carry is a promotion already owed because a waiting learner became eligible since the
   last request (see section 4); with no such change, state and events are untouched.

## 4. Waitlist-promotion rule

Whenever a seat may be free, the service runs **fill**: walk the waitlist from the front;
the first learner who is eligible *now* is moved into the seat; ineligible learners are
passed over and **keep their positions** [A1]; repeat while seats remain. Each move is
logged as `PROMOTED`. A learner passed over in favour of someone behind them is logged as
`SKIPPED_INELIGIBLE` with the missing courses. If nobody waiting is eligible, fill changes
nothing and logs nothing, so repeated requests do not flood the log.

Fill runs at the start of every validated `enroll` and `drop`, and again after a drop
removes a learner. Running it first matters under A1: a waiting learner may have become
eligible since the last request, and FIFO fairness says they get a free seat before a
newcomer. A learner who is already waiting and asks again gets `ALREADY_WAITLISTED` with
their unchanged position, whether or not they are currently eligible. Each request reads
each learner's record at most once, so eligibility is consistent for the whole request.

## 5. Concurrency and persistence

In memory only [PS-5]. Each public method holds one `threading.Lock` for its whole
body, so check-then-act sequences (duplicate check, eligibility, capacity check, write,
fill) are atomic [A8]. No locked method calls another, so the lock is not re-entrant.
A request is also all or nothing: it copies the enrolled set, the waitlist and the event
count when it starts, and if the records system raises part-way through, it restores them
before the exception propagates. The copy costs time proportional to the class size per
request, which is negligible for one offering.

Mapping to a database, not built: one transaction per request; `SELECT ... FOR UPDATE`
on the offering row serialises requests for that offering; `UNIQUE (offering_id,
learner_id)` on both the enrollment and waitlist tables makes duplicates impossible even
under bugs; the waitlist orders by a monotonically increasing sequence column; fill runs
inside the same transaction as the drop or enroll that triggered it.

## 6. Key assumptions and trade-offs

| Decision | Alternative | Why |
| --- | --- | --- |
| Skip and keep [A1] | Skip and remove | Candidate's call: a learner whose record is fixed later should not lose their place. Cost: the queue can hold learners who never qualify, and fill does more work |
| Fill before every enroll | Fill only on drop | Needed so a waiter who regains eligibility beats a newcomer to a free seat |
| Re-check at promotion [A3] | Check once at request | The brief says promote the earliest *eligible* learner |
| Reject ineligible requests [A4] | Waitlist them | The brief says *eligible* learners join the waitlist |
| Result codes [A10] | Exceptions | "Return clear results"; callers must handle every case |
| One coarse lock [A8] | Fine-grained locks | Correctness is easy to argue. Cost: requests for one offering run one at a time, including their records lookups ([LIMITATIONS](LIMITATIONS.md) 9) |

Assumptions: "a learner may enroll only once" means one active record per learner, either
a seat or a waitlist place; a learner who drops may enroll again and is treated as a new
request, so a full course puts them at the back of the waitlist. Learner ids and course
ids are case-sensitive strings with surrounding whitespace ignored, for prerequisites and
for completed courses from the records alike; eligibility can change only through the
learner records, which the service reads but does not own; there is no event that tells
the service a learner's record changed, so a seat freed while everyone waiting is
ineligible stays free until the next enroll or drop.
