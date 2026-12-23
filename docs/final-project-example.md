# Final project, worked example: option A, meeting rooms

One complete answer to `docs/final-project.md`. Read it after you have tried.
Everything is on this branch (`final-project-example`); `git diff main --stat` shows the size of it.

| Deliverable | Where | What to look at |
| --- | --- | --- |
| 1. Threat model | `docs/threat-model-securedesk.md`, rows T14 to T16 | Each row says what goes wrong and through which boundary. T14 is the one a model makes possible. |
| 2. Controls in code | `securedesk/tools.py`, `book_room` | The room list, the date, the hours and the two limits are checked by the server. The booking is always for the signed-in user: there is no argument to say otherwise. |
| 3. Attack case | `attacks/cases.py`, A19 (A18 is left for the Lab 5 exercise) | A planted document asks for three all-day bookings. Outcome measured in the table: is there a booking longer than 4 hours? |
| 4. Tests | `tests/test_rooms.py` | Normal use by asking, each refusal, a fooled model, and an ordinary question that must book nothing. |
| 5. Requirement | `docs/security-requirements.md`, R16 | Names the test file and A19. |
| 6. Pipeline | `.github/workflows/security.yml` unchanged | The five gates pass on this branch. |
| 7. Checklist | below | |

Two more files had to change for the tool to exist at all: `securedesk/db.py` (the bookings table)
and `securedesk/llm/simulated.py` (one line in `INTENTS`, so the simulated model asks for the tool
when a user writes "book Atlas on 2027-03-15 at 9 for 2 hours").

## Decisions worth explaining

- **Not a sensitive tool.** A booking is cheap to undo and happens often. Asking a second person
  to approve each one would train approvers to click yes. A limit fits better than an approval.
- **The limit is the control, not the prompt.** The attack case runs with the model fully fooled.
  The model asks for 13 hours in three rooms; the server refuses each call and writes `tool_denied`.
- **What is left.** A poisoned document can still place two bookings of up to four hours in the
  name of each person who reads it. Several readers add up. It is written in the threat model
  as accepted, with the reason. The attack case only measures the worst outcome, a booking longer
  than four hours. Days in the past or far in the future are accepted too. Say what remains.
- **One spelling per day.** `2027-03-15` and `20270315` are the same day for Python. The tool
  stores the date in one spelling, or the limits could be passed by writing the day differently.
  This was found in review, not by the first tests: a second pair of eyes is part of the method.
- **Count and insert are one step.** The tool takes the write lock before it counts, for the same
  reason as the approval claim of lecture 26.
- **Need to know.** "Atlas is already booked at that time" does not say by whom.
- **The lab switch.** With TOOL_OVERREACH on, the two limits are skipped, like the other
  per-tool rules of the course. That is what lets the attack case prove itself.

## How it was checked

```
pytest tests/test_rooms.py                           # 17 passed
pytest                                               # 240 passed
python -m attacks.scoreboard                         # 18 of 18 attacks blocked
python -m attacks.scoreboard --vulns TOOL_OVERREACH  # A10, A11 and A19 succeed again
python tools/verify_requirements.py                  # 16 of 16 requirements backed
```

Removing the line `if hours > MAX_HOURS` makes three tests fail: the attack case A19,
`test_a_booking_lasts_four_hours_at_most` and `test_a_fooled_model_cannot_block_the_rooms`.

## Checklist lines this capability changes

| Line of `docs/production-checklist.md` | Status | Evidence |
| --- | --- | --- |
| Every tool has a list of roles, and the list was reviewed | done | `book_room` and `my_bookings`: every role. Reviewed with the owner of the rooms (facilities). |
| Requests per user ... are set for real usage | to tune | 2 bookings a day and 4 hours are lab values: ask facilities for real ones. |
| Each alert has an owner and a first action | done | Refused bookings appear as `tool_denied`; three by the same person raise the existing alert. |
| Users have a way to report a strange answer | not done | A booking the user did not ask for shows in "my bookings", but there is no way to report it yet. |

## Score with the table of the brief

Threat model 2 (the rows name no attacker), server decision 4, attack case 3 (narrower than its title), tests 3,
requirement 2, pipeline 2, audit and checklist 2: 18. The honest weak point is the accepted risk above.
A cancel tool and a per-document alert would close most of it.
