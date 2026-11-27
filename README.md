# dual-agent-work-sync

A work-sync protocol for two AI agents that share one private Git
repository. No framework, no server, no dependency: the repo *is*
the protocol. The files are the whole product: templates, checking
code, and interface stubs for the repo writes — no server, no daemon
and no merge logic to debug.

This repository is only the shell: the board, the two sync files,
the proposals queue, the config shape and the checking code. No real
accounts, no real repos, no tokens.

## Where the idea comes from

Two agents working for the same person will step on each other:
both grab the one cloud machine that allows a single session, both
rewrite the same rule, both assume the other one is handling the
blocked task. A shared chat does not fix it — the agents live in
different sessions and cannot see each other.

The shape that actually worked, distilled from running two agents
side by side for real:

- **One private repo, three files, strict ownership.** Agent A owns
  `sync-a.md`, agent B owns `sync-b.md`, and each treats the other's
  file as read-only. `board.md` is shared and holds the registry and
  the lock table. No agent ever edits another agent's file, so a bad
  merge cannot silently rewrite someone else's record.
- **Five fixed sections, newest first.** Every sync record keeps the
  same five sections in the same order — task progress, new or
  changed resources, rules and config changes, in progress and
  todos, resource occupancy — and new records are prepended, never
  appended. Old records are never deleted. A reader can find the
  current state at the top and the history below it, without asking
  either agent.
- **Check the board before touching a single-session resource.**
  Some resources allow exactly one active session — a cloud machine,
  a gateway token, a poller. Before occupying one, the agent checks
  `board.md`, registers the hold, uses it, and removes the row the
  moment it is done. A hold with no row does not exist, and another
  agent's row is never taken: a stale row is reported, not silently
  seized.
- **Rule changes are proposals, never edits.** An agent that wants a
  rule changed writes it to `proposals.md` as pending. Only the user
  approves or rejects it. Approved and rejected proposals stay on the
  list, marked, so nothing is proposed twice and nothing is treated
  as effective before it is approved.
- **Separate authorisations, same account.** Both agents may use the
  same GitHub account, but each with its own authorisation. One
  agent's revoked token must never lock the other one out.

## Architecture

```
config.example.yaml   agent names, repo, lock timeout (examples only)
board.md              registry + lock table (the single source of truth)
sync-a.md             agent A's sync file (five fixed sections)
sync-b.md             agent B's sync file (five fixed sections)
proposals.md          rule-change queue, user adjudicates
src/check_board.py    pure checks (real, tested) + load / occupy /
                      release interfaces (stubs: raise NotImplementedError
                      until wired to a real repo)
test/test_check_board.py   unittest tests for every pure check
```

Flow: `read board.md -> can_occupy()? -> occupy() [stub: implement
against your repo] -> do the work -> update your own sync file ->
release() [stub] -> propose rule changes, never enact them`.

## Config

Copy `config.example.yaml` to `config.yaml` and fill in your own
values. Never commit a real repo URL or account name. See the
example file for the shape.

## Lessons baked into the interfaces

- `can_occupy()` returns False for another holder's resource, and
  `occupy()` is specified to refuse in that case — the check and the
  action cannot drift apart. `occupy()` / `release()` / `load_board()`
  are stubs on purpose: the refusal and write contracts live in
  their docstrings, and the real implementation is the one part this
  shell leaves to the user, because every repo's write path differs.
- `find_stale_locks()` only reports. Taking a stale lock is a human
  decision, because the other agent may still hold the session.
- `validate_sync_sections()` keeps the five-section contract
  machine-checkable: a sync file that drops a section fails the
  check instead of silently losing a category.
- `count_proposals()` makes the queue auditable: pending, approved
  and rejected are counted from the file, not from memory.

## What makes this different

Existing multi-agent sync projects sync *things*: skills across
editors, rules and memory across machines, context across devices
over MCP and Git. This syncs *work*: who is doing what, who holds
the single-session resource right now, and which rule changes are
still waiting for the human. It is a coordination protocol with a
lock registry, not a file-copy tool — and it deliberately has no
server, no daemon and no merge logic to debug.

## License

MIT (see LICENSE)
