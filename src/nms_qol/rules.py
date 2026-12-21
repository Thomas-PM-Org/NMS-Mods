"""Access rules: is an inventory reachable right now?

Pure logic. The game adapter builds a WorldState from live game memory and asks
these functions before offering or performing anything. Default is deny.

The rules below mirror what the base game enforces. Items marked UNVERIFIED
were taken from the project owner's description and still need checking in-game.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class InventoryKind(Enum):
    PLAYER = auto()
    SHIP = auto()
    FREIGHTER = auto()
    FREIGHTER_STORAGE = auto()
    LOCAL_CONTAINER = auto()  # storage unit / chest the player is standing at


@dataclass(frozen=True)
class WorldState:
    """Snapshot of the facts the rules need. Build one per decision, don't cache."""

    # Freighter
    freighter_owned: bool = False
    freighter_in_current_system: bool = False
    freighter_has_matter_beam: bool = False
    # Ship
    ship_has_teleport_receiver: bool = False
    # Local interaction
    interacting_with_container: bool = False


@dataclass(frozen=True)
class Access:
    allowed: bool
    reason: str  # always set, so the UI can say why something is unavailable


def _deny(reason: str) -> Access:
    return Access(False, reason)


_ALLOW = Access(True, "ok")


def can_teleport_to_ship(state: WorldState) -> Access:
    # UNVERIFIED: whether other conditions (e.g. same system) also apply.
    if not state.ship_has_teleport_receiver:
        return _deny("Ship has no teleport receiver")
    return _ALLOW


def can_access(kind: InventoryKind, state: WorldState) -> Access:
    """Can the player reach this kind of inventory for transfers right now?"""
    if kind is InventoryKind.PLAYER:
        return _ALLOW

    if kind in (InventoryKind.FREIGHTER, InventoryKind.FREIGHTER_STORAGE):
        # UNVERIFIED: rule as stated by the project owner.
        if not state.freighter_owned:
            return _deny("No freighter")
        if state.freighter_in_current_system or state.freighter_has_matter_beam:
            return _ALLOW
        return _deny("Freighter is in another system and has no matter beam")

    if kind is InventoryKind.LOCAL_CONTAINER:
        if state.interacting_with_container:
            return _ALLOW
        return _deny("Not interacting with this container")

    if kind is InventoryKind.SHIP:
        # TODO: define on-foot reachability of ship inventory. Deny until verified.
        return _deny("Ship inventory access rule not yet defined")

    return _deny("Unknown inventory kind")
