# Requirements checklist

Every sentence of the assessment brief, quoted verbatim, one row each. This is the spec the
implementation is checked against. The Evidence column is filled in as work lands, so the
finished table doubles as the traceability matrix.

**Type:** R = functional requirement · C = constraint or scope limit · D = deliverable ·
E = evaluation criterion (how the work will be judged).

**Notes on the source:**

- The brief refers to a starter project. None was supplied: the repository held only a README
  when work began, so the brief's in-memory service / CLI fallback applies (rows PS-5, SB-4, CE-2).
- The brief refers to `Course-Registration-Rubric-Score.md`. That file was not supplied (row TB-3).

| ID | Section | Brief text (verbatim) | Type | Evidence |
| --- | --- | --- | --- | --- |
| OBJ-1 | Objective | Complete one bounded course-registration feature with AI used as an engineering assistant. | R | — |
| OBJ-2 | Objective | Demonstrate clear task decomposition, thoughtful review of AI output, and independent verification. | E | — |
| OBJ-3 | Objective | This exercise is about a reliable service slice, not a complete registration platform. | C | — |
| PS-1 | Problem statement | Implement enrollment, dropping, and FIFO waitlist promotion for one course offering in the provided starter project. | R | — |
| PS-2 | Problem statement | A learner may enroll only once. | R | — |
| PS-3 | Problem statement | When the course is full, eligible learners join the waitlist. | R | — |
| PS-4 | Problem statement | If a seat opens, promote the earliest eligible learner. | R | — |
| PS-5 | Problem statement | Use the starter's data model; if none is provided, a small service or command-line prototype with an in-memory store is sufficient. | C | — |
| PS-6 | Problem statement | State the prerequisite and waitlist assumptions. | D | — |
| PS-7 | Problem statement | In particular, define whether an ineligible learner is skipped or remains waiting, and apply that policy consistently. | R | — |
| AC-1 | Acceptance criterion 1 | Enrollment succeeds when capacity remains and the learner satisfies the stated prerequisite rule. | E | — |
| AC-2 | Acceptance criterion 2 | When full, an eligible learner joins the waitlist once; duplicate enrollment requests do not create duplicate records. | E | — |
| AC-3 | Acceptance criterion 3 | Dropping an enrolled learner opens a seat and promotes the earliest eligible waitlisted learner according to the documented eligibility policy. | E | — |
| AC-4 | Acceptance criterion 4 | An ineligible learner is not enrolled or promoted. | E | — |
| AC-5 | Acceptance criterion 4 | The documented policy for skipping or retaining that learner is applied consistently. | E | — |
| AC-6 | Acceptance criterion 5 | Invalid requests and duplicate drops return clear results without corrupting enrollment, capacity, or waitlist state. | E | — |
| AC-7 | Acceptance criterion 6 | Tests cover available capacity, full capacity, duplicate requests, FIFO promotion, prerequisite failure, and invalid or repeated drops. | E | — |
| AC-8 | Acceptance criterion 6 | If the starter uses concurrent requests, preserve its transaction or locking pattern and add a focused concurrency test where practical. | E | — |
| AC-9 | Acceptance criterion 7 | Use AI for at least one engineering activity. | E | — |
| AC-10 | Acceptance criterion 7 | Record the prompts used, relevant AI response or summary, whether each suggestion was accepted, edited, or rejected, and how the resulting work was verified. | E | — |
| SB-1 | Scope boundaries | Implement only one offering's enrollment, drop, and waitlist-promotion slice; do not build the full registration product. | C | — |
| SB-2 | Scope boundaries | Do not add a frontend, course catalog, payments, identity integrations, multi-term registration, deployment, or a new database unless the starter project requires it. | C | — |
| SB-3 | Scope boundaries | Do not implement separate greenfield, brownfield, and ambiguous scenarios. | C | — |
| SB-4 | Scope boundaries | Work in the supplied starter; otherwise use the minimal service or CLI fallback described above. | C | — |
| SB-5 | Scope boundaries | State the prerequisite and waitlist assumptions; do not build a configurable policy engine. | C | — |
| DL-1 | Deliverables | Runnable code for the scoped feature and focused automated tests. | D | — |
| DL-2 | Deliverables | A design specification describing the service boundary, relevant data/API design, enrollment and capacity invariants, waitlist-promotion rule, concurrency or persistence approach, and key assumptions or tradeoffs. | D | — |
| DL-3 | Deliverables | Keep it proportionate to this bounded feature. | C | — |
| DL-4 | Deliverables | An AI prompt and use record containing the prompts used, relevant response excerpts or summaries, how suggestions were accepted, edited, or rejected, and the files or decisions they informed. | D | — |
| DL-5 | Deliverables | Include verification evidence for AI-assisted changes. | D | — |
| DL-6 | Deliverables | Brief setup and run instructions, including the commands used to execute the tests. | D | — |
| DL-7 | Deliverables | A concise summary of limitations or follow-up risks discovered within scope. | D | — |
| CE-1 | Candidate expectations | Start by understanding the supplied project and its existing interfaces, persistence, and test conventions. | E | — |
| CE-2 | Candidate expectations | If no starter is supplied, use the minimal service or CLI fallback; do not build a frontend. | C | — |
| CE-3 | Candidate expectations | State the prerequisite and waitlist assumptions, including what happens when an ineligible learner reaches the front of the queue. | D | — |
| CE-4 | Candidate expectations | Use AI for at least one engineering activity, but independently review and verify any AI-generated suggestion before relying on it. | E | — |
| CE-5 | Candidate expectations | Be candid about what AI contributed and what you changed or rejected. | E | — |
| CE-6 | Candidate expectations | Do not include credentials, secrets, or unnecessary sensitive data in prompts or submitted prompt records. | C | — |
| CE-7 | Candidate expectations | Prioritize correct capacity and queue behavior, focused tests, understandable changes, and evidence of independent review over feature count or extra infrastructure. | E | — |
| CE-8 | Candidate expectations | Submit the implementation and all listed deliverables together so the work can be run and reviewed. | D | — |
| TB-1 | Suggested timebox | Suggested effort: 7-8 hours. | C | — |
| TB-2 | Suggested timebox | Focus the time on the scoped workflow, its tests, the design specification, and a clear record of AI use and verification. | E | — |
| TB-3 | Suggested timebox | Use the AI-Assisted scorecard in Course-Registration-Rubric-Score.md, rating evidence relevant to this task's scope. | E | — |

**Totals:** 43 sentences: 6 requirements, 11 constraints, 9 deliverables, 17 evaluation criteria.
