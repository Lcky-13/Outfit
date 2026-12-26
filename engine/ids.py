"""Planning of one-time entity_id normalisation (pure Python, unit-testable)."""
from __future__ import annotations

from typing import Callable, Mapping


def plan_id_fixes(
    wanted: Mapping[str, str],
    current: Mapping[str, str | None],
    handled: set[str],
    is_taken: Callable[[str], bool],
) -> tuple[list[tuple[str, str]], set[str]]:
    """Decide which registered entities must be renamed to their stable id.

    wanted  : key -> stable entity_id (e.g. "offset" -> "select.outfit_offset")
    current : key -> entity_id currently in the registry (None if not registered yet)
    handled : keys already processed in an earlier run (a later manual rename is then kept)
    Returns (renames [(old_id, new_id)], keys to mark as handled).
    A key whose target id is taken by another entity, or that is not registered yet,
    is left unhandled so the next start tries again.
    """
    renames: list[tuple[str, str]] = []
    done: set[str] = set()
    for key, target in wanted.items():
        if key in handled:
            continue
        existing = current.get(key)
        if existing is None:
            continue
        if existing == target:
            done.add(key)
        elif not is_taken(target):
            renames.append((existing, target))
            done.add(key)
    return renames, done
