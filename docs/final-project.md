# Final project: Secure Enterprise AI Assistant

You have built the assistant control by control. The final project is the step that makes the
method yours: add one new capability to SecureDesk, the secure way, without a lecture to follow.

Plan about three hours. Work on a branch of your own repository, named `final-project`.

## Choose one capability

| Option | What employees get | Why it is interesting |
| --- | --- | --- |
| A. Meeting rooms | A tool `book_room` (room, day, start hour, hours) and a tool `my_bookings` | A new tool with business rules, and a resource an attacker can exhaust |
| B. Supplier contracts | A new role `legal`, a new audience `legal`, and three contract documents only that role may retrieve | A new role and a new data source: permissions, review, redaction |
| C. Conversation export | An endpoint that returns the signed-in user's conversation as text | A new way for data to leave: ownership, redaction, limits |

## What to deliver

1. **Threat model.** Three rows added to `docs/threat-model-securedesk.md` for your capability:
   who could abuse it, how, what they gain, and the OWASP entry.
2. **Controls, in code.** At least one decision that the server takes and the model cannot change
   (a role check, an owner check, a business rule, a limit). Every refusal writes an audit line.
3. **An attack case.** One new case in `attacks/cases.py` that succeeds when your control is
   removed, and is blocked when it is there. Judge the outcome, not the answer's wording.
4. **Tests.** A test file of your own: the normal use works, each rule refuses what it should,
   and one ordinary request is not refused by mistake.
5. **A requirement.** One new row in `docs/security-requirements.md` that names your test file
   and your attack. `python tools/verify_requirements.py` must end with every requirement backed.
6. **A green pipeline.** Lint, tests, secret scan, scoreboard and dependency audit pass on your branch.
7. **Checklist.** The lines of `docs/production-checklist.md` that your capability changes,
   with what the evidence would be.

## How to check your own work

| Question | Where to look |
| --- | --- |
| Does the attack succeed without my control? | Comment the control out, run your attack case, put it back |
| Does a fooled model change the outcome? | Run your tests with the model in worst-case mode, as the attack suite does |
| Did I break anything? | `pytest`, then `python -m attacks.scoreboard`: still every earlier attack blocked |
| Would the person on call understand it? | Trigger a refusal, then `python -m securedesk.monitor` and `python -m securedesk.audit --last 5` |
| Is the new capability still useful? | Do the normal task as an ordinary employee, start to finish |

## Scoring yourself (20 points)

| Points | Criterion |
| --- | --- |
| 3 | The threat model rows describe real abuse, with an attacker, a path and a gain |
| 4 | The decision is taken by the server; removing it makes a test fail |
| 4 | The attack case is real (succeeds without the control) and blocked (with it) |
| 3 | Tests cover normal use, each refusal, and one false alarm |
| 2 | The requirement row is backed by passing evidence |
| 2 | The pipeline is green and no earlier attack came back |
| 2 | Refusals are in the audit trail, and the checklist lines are updated |

16 or more: you can apply this method at work. Under 12: go back to the lab of the section
your capability touches (tools: Lab 4, data: Labs 2 and 3, output and limits: Lab 5).

## A worked example

The branch `final-project-example` of the course repository contains one complete answer for
option A, with the same seven deliverables. Read it after you have tried, not before.
