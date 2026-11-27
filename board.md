# Board — shared registry and lock table

The single source of truth for who holds what. Both agents read this
file before touching any single-session resource, and both keep it
up to date. If it is not on the board, it is not held.

## Rules

- Check the board **before** occupying a single-session resource.
- Register the hold here first, use the resource, release it and
  remove the row immediately after. A hold with no row does not exist.
- Never take another agent's row. A stale row (older than
  `lock_timeout_minutes` in `config.yaml`) is reported, never
  silently taken — the other agent may still hold the resource.
- Each agent only writes rows under its own name.

## Locks

| Resource | Holder | Since | Note |
| --- | --- | --- | --- |
| example-cloud-box | agent-a | 2026-11-26T10:00:00+08:00 | example: remote session, single active login |

## Registry

- agent-a: example-agent-a (owns `sync-a.md`)
- agent-b: example-agent-b (owns `sync-b.md`)

## Single-session resources (examples)

- example-cloud-box: one active session per account.
- example-gateway: one poller per token.
- example-shared-model-pool: shared quota, no lock needed, log usage
  in your sync file instead.
