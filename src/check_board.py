"""Board and sync-file checks for dual-agent-work-sync — shell only.

Pure functions (parse, validate, decide) are real and tested.
Load / occupy / release are stubs: they describe the interface the
real implementation must provide, and they never touch a repo.
No network, no credentials, no real account names.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

REQUIRED_SECTIONS = (
    "1. Task progress",
    "2. New or changed resources",
    "3. Rules and config changes",
    "4. In progress and todos",
    "5. Resource occupancy",
)

LOCK_ROW = re.compile(
    r"^\|\s*(?P<resource>[^|]+?)\s*\|\s*(?P<holder>[^|]+?)\s*\|\s*(?P<since>[^|]+?)\s*\|\s*(?P<note>[^|]*?)\s*\|$"
)


@dataclass
class Lock:
    resource: str
    holder: str
    since: str  # ISO timestamp, e.g. 2026-11-26T16:47:00+08:00
    note: str = ""


def parse_lock_table(board_text: str) -> list[Lock]:
    """Parse the board.md lock table into Lock rows. Pure, no I/O.

    Only rows under a `## Locks` heading count; anything else is
    ignored. A malformed row raises instead of being silently skipped.
    """
    locks: list[Lock] = []
    in_locks = False
    for line in (board_text or "").splitlines():
        if line.startswith("## "):
            in_locks = line.strip() == "## Locks"
            continue
        if not in_locks or not line.startswith("|"):
            continue
        if "---" in line or line.lower().startswith("| resource"):
            continue
        m = LOCK_ROW.match(line)
        if not m:
            raise ValueError(f"bad lock row: {line}")
        locks.append(Lock(
            resource=m.group("resource").strip(),
            holder=m.group("holder").strip(),
            since=m.group("since").strip(),
            note=m.group("note").strip(),
        ))
    return locks


def lock_age_minutes(lock: Lock, now_iso: str) -> int:
    """Minutes between a lock's `since` and `now_iso` (both ISO).

    Pure: the caller supplies `now`, so tests never depend on the clock.
    """
    from datetime import datetime
    since = datetime.fromisoformat(lock.since)
    now = datetime.fromisoformat(now_iso)
    return int((now - since).total_seconds() // 60)


def find_stale_locks(locks: list[Lock], now_iso: str, timeout_minutes: int) -> list[Lock]:
    """Locks older than timeout_minutes. Stale is reported, never
    silently taken: the other agent may still hold the resource."""
    return [l for l in locks if lock_age_minutes(l, now_iso) > timeout_minutes]


def can_occupy(locks: list[Lock], resource: str, holder: str) -> bool:
    """True when the resource is free, or already held by this holder.
    Anything else must wait — never steal another agent's session."""
    for lock in locks:
        if lock.resource == resource:
            return lock.holder == holder
    return True


def validate_sync_sections(sync_text: str, required: tuple[str, ...] = REQUIRED_SECTIONS) -> list[str]:
    """Missing section titles of a sync file, in order. [] means the
    five-section structure is intact. Pure string check."""
    return [s for s in required if s not in (sync_text or "")]


def count_proposals(proposals_text: str) -> dict:
    """Pending / approved / rejected proposal counts from proposals.md.
    A line counts when it starts with `- [ ]` (pending), `- [x]`
    approved, or `- [~]` rejected. Pure."""
    out = {"pending": 0, "approved": 0, "rejected": 0}
    for line in (proposals_text or "").splitlines():
        line = line.strip()
        if line.startswith("- [ ]"):
            out["pending"] += 1
        elif line.startswith("- [x]"):
            out["approved"] += 1
        elif line.startswith("- [~]"):
            out["rejected"] += 1
    return out


def load_board(path: str) -> str:
    """Load board.md text. Stub."""
    raise NotImplementedError("Implement load_board(); read the board file from the shared repo.")


def occupy(board_text: str, resource: str, holder: str, now_iso: str) -> str:
    """Register a hold on a single-session resource. Stub.

    Must refuse when can_occupy() is False, and must write the new
    row to board.md. Never silently overwrite another holder."""
    raise NotImplementedError("Implement occupy(); refuse when can_occupy() is False.")


def release(board_text: str, resource: str, holder: str) -> str:
    """Remove this holder's row after the resource is freed. Stub."""
    raise NotImplementedError("Implement release(); only remove rows held by this holder.")


if __name__ == "__main__":
    print("dual-agent-work-sync shell: board -> lock -> sync -> propose")
