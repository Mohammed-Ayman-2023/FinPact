# NFR-03 Usability — test plan and results sheet

**Requirement (SRS §3.4.3):** at least 5 test users who know web apps but have never used FinPact do the tasks without help.

**Criteria:**
- ≥ 90% of participants complete each task unaided.
- Adding an expense takes ≤ 60 s on average.
- Creating a shared expense takes ≤ 2 min on average.

**Built-in support already checked by automated tests:**
- Every destructive action asks for confirmation: the delete expense page, remove participant, settlement confirm/reject.
- Every invalid input shows a message next to the field.

> The sessions must be run by the team with real classmates. The table below is filled in by the facilitator (Jumana). Do not fill it with invented numbers.

## Tasks
1. Register and log in.
2. Add an expense (time it).
3. Edit and then delete that expense.
4. Find all "Food" expenses of last month (FR-08).
5. Create a shared expense of 300 EGP with two people, split equally (time it).
6. Record that you paid your share back (settlement).
7. Set a monthly budget of 3,000 EGP and a Food limit of 1,000 EGP.
8. Read: "How much of your Food limit is left?" and "Who owes whom?"

## Results (fill in)
| Participant | T1 | T2 (s) | T3 | T4 | T5 (s) | T6 | T7 | T8 correct? | Notes |
|---|---|---|---|---|---|---|---|---|---|
| P1 | | | | | | | | | |
| P2 | | | | | | | | | |
| P3 | | | | | | | | | |
| P4 | | | | | | | | | |
| P5 | | | | | | | | | |
| **Completion %** | | | | | | | | | |
| **Average time** | | | | | | | | | |

Problems found → open a `bug` issue for the page owner, fix it, re-test.
