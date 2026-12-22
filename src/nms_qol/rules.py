"""Access rules: is an inventory reachable right now?

Pure logic. The game adapter builds a WorldState from live game memory and asks
these functions before offering or performing anything. Default is deny.

Where the base game is more permissive than we are, we are deliberately
stricter (see "Deliberate restrictions"). Never more permissive.

Base game behaviour, as described by the project owner (not yet verified in-game):

  Teleport Receiver (starship tech): lets the player open the current ship's
      inventory from anywhere.
  Matter Beam (freighter tech): lets the player open the freighter's core cargo
      (general and tech inventories) from anywhere in the universe. It also lets
      the player open storage containers built on the freighter, but only while
      the freighter is in the player's system.

Deliberate restrictions:

  * Containers on the freighter are reachable only while the player is aboard
    the freighter. We do not use the matter-beam-in-same-system path, because
    we cannot yet read where the freighter is.
  * Without the Teleport Receiver, the ship is reachable only if the player is
    at the ship. Until that can be read from the game, `at_ship` defaults to False.
  * Containers in bases are reachable only while interacting with them.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class InventoryKind(Enum):
    PLAYER = auto()  # exosuit and multitool
    SHIP = auto()  # the player's current starship
    FREIGHTER_CORE = auto()  # freighter general + tech inventories
    FREIGHTER_CONTAINER = auto()  # a storage container built on the freighter
    BASE_CONTAINER = auto()  # a storage container built in a base


@dataclass(frozen=True)
class WorldState:
    """Snapshot of the facts the rules need. Build one per decision, don't cache."""

    # Ship
    ship_has_teleport_receiver: bool = False
    at_ship: bool = False  # in or next to the current ship; not readable yet
    # Freighter
    freighter_has_matter_beam: bool = False
    player_on_freighter: bool = False
    # Containers
    interacting_with_container: bool = False


@dataclass(frozen=True)
class Access:
    allowed: bool
    reason: str  # always set, so the UI can say why something is unavailable


def _deny(reason: str) -> Access:
    return Access(False, reason)


_ALLOW = Access(True, "ok")


def can_access(kind: InventoryKind, state: WorldState) -> Access:
    """Can the mod open this kind of inventory right now?"""
    if kind is InventoryKind.PLAYER:
        return _ALLOW

    if kind is InventoryKind.SHIP:
        if state.ship_has_teleport_receiver:
            return _ALLOW
        if state.at_ship:
            return _ALLOW
        return _deny("Ship has no teleport receiver and you are not at the ship")

    if kind is InventoryKind.FREIGHTER_CORE:
        if state.freighter_has_matter_beam:
            return _ALLOW
        if state.player_on_freighter:
            return _ALLOW
        return _deny("Freighter has no matter beam and you are not aboard")

    if kind is InventoryKind.FREIGHTER_CONTAINER:
        if state.player_on_freighter:
            return _ALLOW
        return _deny("Freighter containers are only available while aboard the freighter")

    if kind is InventoryKind.BASE_CONTAINER:
        if state.interacting_with_container:
            return _ALLOW
        return _deny("Not interacting with this container")

    return _deny("Unknown inventory kind")
