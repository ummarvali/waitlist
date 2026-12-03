# Traceability: brief to evidence

Each sentence of the brief, in the order and with the IDs of
[REQUIREMENTS.md](REQUIREMENTS.md), mapped to where it is met. Evidence is a file, a
section, a test name or a recorded gate. Test names are in `tests/`, and `pytest -m acN`
runs one acceptance criterion.

**Status:** Met · Partial (gap stated) · n/a · Not supplied (the brief's input was
missing).

| ID | Brief sentence (short form) | Status | Evidence |
| --- | --- | --- | --- |
| OBJ-1 | One bounded feature, AI as engineering assistant | Met | `src/waitlist/service.py`; [AI_USAGE.md](AI_USAGE.md) P0-P11 |
| OBJ-2 | Task decomposition, review of AI output, independent verification | Met | Decomposition: AI_USAGE summary table (gated steps). Review of AI output: the candidate overruled A1, rejected B5 and B6, and confirmed A4-A10. Independent verification: the candidate re-ran tests, a scenario, three planted bugs and the lock removal ([CANDIDATE_REVIEW](CANDIDATE_REVIEW.md), [review-log.txt](review-log.txt)) |
| OBJ-3 | A reliable slice, not a platform | Met | DESIGN §1 out-of-scope list; README project layout |
| PS-1 | Enrollment, drop, FIFO promotion for one offering | Met | `CourseOffering.enroll`, `drop`, `_fill`; `test_successive_drops_promote_in_fifo_order`, `test_waitlist_order_follows_request_order` |
| PS-2 | A learner may enroll only once | Met | Read as one active record per learner (DESIGN §6; [LIMITATIONS](LIMITATIONS.md) 3). `test_duplicate_enroll_creates_no_second_record`, `test_same_learner_enrolling_concurrently_gets_one_record`, `test_learner_who_dropped_can_enroll_again_and_joins_the_back` |
| PS-3 | When full, eligible learners join the waitlist | Met | `test_full_course_waitlists_eligible_learner`, `test_prerequisite_failure_when_full_does_not_waitlist` |
| PS-4 | When a seat opens, promote the earliest eligible learner | Met | `test_drop_promotes_earliest_waitlisted_learner`, `test_ineligible_learner_at_front_is_skipped_and_keeps_place`. A seat freed while all waiters are ineligible waits for the next request (LIMITATIONS 1) |
| PS-5 | Starter's data model, else an in-memory prototype | Met | No starter supplied (REQUIREMENTS notes); in-memory, DESIGN §5 |
| PS-6 | State the prerequisite and waitlist assumptions | Met | DESIGN decisions A1-A3, §6 assumptions |
| PS-7 | Define skip or remain; apply it consistently | Met | DESIGN A1 and §4 (skip and keep); the five `ac4` tests in `tests/test_drop_and_promotion.py` and two in `tests/test_enroll.py` |
| AC-1 | Enrollment succeeds with capacity and prerequisite met | Met | `test_enroll_succeeds_when_capacity_remains`, `test_every_seat_fills_before_anyone_waits`, `test_all_listed_prerequisites_are_required`, `test_course_ids_from_records_are_trimmed_like_prerequisites` |
| AC-2 | Waitlist once; duplicates create no duplicate records | Met | `test_full_course_waitlists_eligible_learner`, `test_duplicate_waitlist_request_keeps_original_position`, `test_duplicate_enroll_creates_no_second_record`, `test_enrolled_learner_asking_again_when_full_is_not_waitlisted` |
| AC-3 | Drop opens a seat and promotes the earliest eligible learner per policy | Met | `test_drop_with_empty_waitlist_opens_a_seat`, `test_drop_promotes_earliest_waitlisted_learner`, `test_drop_reports_every_learner_it_promotes_including_one_owed`, `test_enrolled_learner_missing_from_records_can_still_drop`, `test_random_sequences_match_a_simple_model_and_keep_invariants` (300 seeded random runs checked against a model); mutant M7 caught (AI_USAGE P6, P11) |
| AC-4 | Ineligible learner not enrolled or promoted | Met | `test_prerequisite_failure_with_free_seat`, `test_prerequisite_failure_when_full_does_not_waitlist`, `test_seat_stays_open_when_everyone_waiting_is_ineligible`; mutants M5, M6 caught |
| AC-5 | The skip/retain policy is applied consistently | Met | `test_ineligible_learner_at_front_is_skipped_and_keeps_place`, `test_kept_learner_is_promoted_first_once_eligible_again`, `test_waiter_who_regains_eligibility_beats_newcomer_to_free_seat`, `test_waiting_ineligible_learner_asking_again_keeps_position`, `test_random_sequences_match_a_simple_model_and_keep_invariants`; mutants M9 and M10 caught by 4 and 3 tests (AI_USAGE P11) |
| AC-6 | Invalid requests and duplicate drops: clear results, no corruption | Met | `test_invalid_id_on_enroll_is_rejected_and_changes_nothing`, `test_invalid_id_on_drop_is_rejected_and_changes_nothing`, `test_unknown_learner_is_rejected`, `test_repeated_drop_is_rejected_and_promotes_nobody_else`, `test_drop_of_waitlisted_learner_is_rejected`, `test_rejected_enrolls_leave_state_unchanged`; `check_invariants()` after every test (`tests/conftest.py`), and `test_checker_detects_each_kind_of_corruption` proves the check catches each kind of corrupted state |
| AC-7 | Tests cover capacity, full, duplicates, FIFO, prerequisite failure, invalid/repeated drops | Met | Available: `test_enroll_succeeds_when_capacity_remains`. Full: `test_full_course_waitlists_eligible_learner`. Duplicates: `test_duplicate_enroll_creates_no_second_record`. FIFO: `test_successive_drops_promote_in_fifo_order`. Prerequisite: `test_prerequisite_failure_with_free_seat`. Drops: `test_invalid_id_on_drop_is_rejected_and_changes_nothing`, `test_repeated_drop_is_rejected_and_promotes_nobody_else` |
| AC-8 | Locking pattern and a focused concurrency test where practical | Met | `threading.Lock` per offering (DESIGN §5); `tests/test_concurrency.py` (4 tests); lock-removal table in AI_USAGE P5 |
| AC-9 | Use AI for at least one engineering activity | Met | AI_USAGE P1-P11: requirements, design, tests, implementation, concurrency, mutation testing, CLI and CI, audit, fixes, documentation |
| AC-10 | Record prompts, responses, accept/edit/reject, verification | Partial | AI_USAGE for P0-P11: prompts verbatim, summary table (accepted, edited or rejected per step), gate evidence per step. Gap: four AI commits made after P11 (`ac1cf36`, `1e352b0`, `8a4bfcd`, `685a0f5`) are not in the log ([LIMITATIONS](LIMITATIONS.md) 17) |
| SB-1 | Only one offering's enroll/drop/promotion slice | Met | One `CourseOffering`; DESIGN §1 |
| SB-2 | No frontend, catalog, payments, identity, multi-term, deployment, new database | Met | README project layout: none of these exist |
| SB-3 | No separate greenfield/brownfield/ambiguous scenarios | Met | One implementation |
| SB-4 | Starter, else the minimal service/CLI fallback | Met | `src/waitlist/cli.py`; README "Command-line example" |
| SB-5 | State assumptions; no configurable policy engine | Met | DESIGN §6; the policy is fixed in `_fill` with no configuration |
| DL-1 | Runnable code and focused automated tests | Met | 66 tests; CI workflow `.github/workflows/ci.yml` (7 jobs green, AI_USAGE P7 and P9) |
| DL-2 | Design spec: boundary, data/API, invariants, promotion rule, concurrency/persistence, assumptions | Met | [DESIGN.md](DESIGN.md) §1-§6, one section per topic |
| DL-3 | Proportionate to the feature | Met | DESIGN.md is about 2 pages |
| DL-4 | AI record: prompts, responses, accept/edit/reject, files or decisions informed | Partial | AI_USAGE summary table ("Files informed" column) and log for P0-P11. Gap: four AI commits made after P11 (`ac1cf36`, `1e352b0`, `8a4bfcd`, `685a0f5`) are not in the log ([LIMITATIONS](LIMITATIONS.md) 17) |
| DL-5 | Verification evidence for AI-assisted changes | Partial | AI_USAGE gate lines per step; P5 lock-removal table; P6 mutant table; P7 fresh clone; P9 before/after table. The four later commits have tests and pass CI, but no recorded gate; P5 is out of date as a result (CANDIDATE_REVIEW §4) |
| DL-6 | Setup and run instructions, with test commands | Met | [README.md](../README.md) "Setup" and "Running the tests"; followed literally from a fresh clone (AI_USAGE P7) |
| DL-7 | Concise limitations and follow-up risks | Met | [LIMITATIONS.md](LIMITATIONS.md) |
| CE-1 | Understand the starter first | Met | No starter supplied; recorded in REQUIREMENTS notes and AI_USAGE P1 |
| CE-2 | No starter: fallback, no frontend | Met | `src/waitlist/cli.py`; no frontend |
| CE-3 | State what happens when an ineligible learner reaches the front | Met | DESIGN A1 and §4; `test_ineligible_learner_at_front_is_skipped_and_keeps_place` |
| CE-4 | Use AI, but independently review and verify its suggestions | Met | AI-run gates per step (AI_USAGE); candidate-run checks in [CANDIDATE_REVIEW](CANDIDATE_REVIEW.md) §1-§4 with the raw log; design decisions reviewed in §6 |
| CE-5 | Be candid about AI's contribution and your changes or rejections | Met | AI_USAGE disclosure and summary table; CANDIDATE_REVIEW states which parts the AI drafted. Candidate changes: A1 skip and keep; B5 and B6 rejected; A4-A10 confirmed |
| CE-6 | No credentials, secrets or unnecessary sensitive data | Met | AI_USAGE "Sensitive data: none"; prompts contain only the brief and this repository |
| CE-7 | Prioritise correct capacity and queue behaviour, tests, review | Met | Small surface (two commands); invariant checks; P5 and P6 evidence |
| CE-8 | Submit implementation and all deliverables together | Met | All deliverables are on `main` (PR #1 merged, then the candidate review) |
| TB-1 | Suggested effort 7-8 hours | n/a | The step log runs 16:52 to about 18:15 UTC on 2026-12-02, after earlier planning and a first attempt (AI_USAGE disclosure) |
| TB-2 | Focus on workflow, tests, design, AI record | Met | Commit history: requirements, design, tests, implementation, record |
| TB-3 | Use the scorecard in Course-Registration-Rubric-Score.md | Not supplied | File not provided (REQUIREMENTS notes; LIMITATIONS 16). The step 8 audit used the weights given in prompt P8 |
