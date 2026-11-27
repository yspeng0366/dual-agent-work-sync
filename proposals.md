# Proposals — rule and preference changes awaiting the user

Only the user approves a proposal. An agent may propose, never enact.
A proposal stays pending until the user says yes or no; a rejected
proposal stays on the list, marked, so it is not proposed again.

Format: `- [ ]` pending, `- [x]` approved, `- [~]` rejected.
Each line names who proposed it, when, and what it would change.

- [ ] Example proposal (agent-a, 2026-11-26): change the lock timeout
  from 60 to 120 minutes. Reason in one line. Awaiting the user.
- [x] Example approved proposal (agent-b, 2026-11-25): sync files keep
  five fixed sections. Approved by the user on 2026-11-25.
- [~] Example rejected proposal (agent-a, 2026-11-24): allow taking a
  stale lock without asking. Rejected by the user on 2026-11-24.
