---
id: ADR-100
title: One request and one typed approval where a change owes two approvals
status: accepted
date: 2026-12-15
supersedes: ''
superseded_by: ''
---

## Context

A change with the label `auth`, `payments`, `personal-data` or `migrations`, or a label in the project's `signoff_labels`, owes two approvals when it is finished: the `G5` sign-off for irreversible work and the ship approval (ADR-095, ADR-099 decision 6). `compass quick-fix finish` wrote one request for each, at the same moment, for the same state of the change. The person typed `/compass:approve 2` and then `/compass:approve 3`.

The two requests showed the person the same change and the same labels. The second typed command added no decision. In the recorded sdd-bench runs of 11 November 2026 every labelled change took three typed approvals: one for the scenarios and these two.

A bare `/compass:approve` already answers the one pending request. The lines Compass printed still named a number in every case.

## Decision

1. **One request for both.** When a change owes the `G5` sign-off and the ship approval, and neither covers the change as it is, `finish` writes one request. It is a `ship` request with the field `signoff: G5`. It names both subjects, the issue's labels and the digest of the change.

2. **One typed approval writes both records.** The prompt hook answers that request with the two records it wrote before: a `human-approval` record for guardrail `G5` and a `human-approval` record with `ship: <slug>`. It runs every refusal of both before it writes either, so both are written or neither. The request closes with both record ids. A rejection writes neither record.

3. **The records and the checks do not change.** `human-approval-present` reads the `G5` record and `ship-approval-present` reads the ship record. A ship approval given alone, at a terminal or under a delegation, still never gives the sign-off, and a `G5` sign-off is still not a ship approval.

4. **One of the two owed gets a request for that one.** When one approval stands for the change as it is, `finish` asks for the other only. A pending request for both closes as replaced.

5. **At a terminal the person runs two commands.** On a host with no person-only approval event, `finish` prints both `compass evidence approve` commands for the request, the sign-off first.

6. **With one request pending, Compass names the command with no number.** The `next:` lines and the request shown to the person say `/compass:approve` and `/compass:reject <reason>`. With more than one request pending on the issue, or a request pending on the current issue of another worktree, each command keeps its number.

## Alternatives considered

| Alternative | Why not |
|---|---|
| Let a ship approval clear guardrail `G5` | A ship approval given for an unlabelled reason, or read from a pull request review, would then sign off irreversible work that the approver was never shown as such. |
| Drop the `G5` sign-off for a labelled change | Guardrail 5 is one of the five guardrails. The request for both keeps it and shows the labels. |
| Keep two requests and accept `/compass:approve` for both | A bare command with two requests pending is refused, so that it never guesses. Answering two requests with one command would end that rule. |

## Consequences

- A labelled change takes two typed approvals: the scenarios, then the finished change. An unlabelled change takes one, as before.
- A request for both is written by `finish` only. `compass evidence request --ship` and `compass evidence request --guardrail G5` each still ask for one.
- A request answered at a terminal stays pending, as before. An issue with such a request has more than one pending, so its commands keep their numbers.
- The agent instructions that say `/compass:approve <n>` stay. A number is still accepted.

## References

- ADR-068 (a typed command records the approval), ADR-095 (the ship approval), ADR-099 (the two-command change, decisions 6 and 7).
- `cli/compass_pkg/lean.py`, `cli/compass_pkg/approval_requests.py`, `cli/compass_pkg/prompt_approval.py`, `cli/compass_pkg/next_step.py`, `cli/compass_pkg/finish_record.py`.
- `docs/safety-contract.md`, `docs/cli.md`, `commands/approve.md`.
- `tests/test_one_approval_per_stop.py`, `tests/test_two_command_change.py`, `scripts/two-command-e2e.py`.
