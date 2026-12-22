"""Spike: read-only dump of player inventories via NMS.py / pyMHF.

Verified on Linux (Proton Experimental) against nmspy 187408.1 / pymhf 0.2.6: attaches,
reads real inventories. See docs/linux/procedure.md. Purpose: prove we can (1) get hooked into the game, (2) read
the player state, (3) see inventory contents. Nothing here writes to the game.

Install: drop this file in your NMS.py mods folder, then run `pymhf run nmspy`.
Trigger: the periodic dump (see AUTO_DUMP_SECONDS). F9 is available via USE_HOTKEY but is
off by default because the key hook appeared to break keyboard input under Wine/Proton.
"""

import logging
import time

from pymhf import Mod
from pymhf.core.hooking import on_key_pressed

from nmspy.common import gameData
from nmspy.decorators import main_loop

logger = logging.getLogger("inventory_spike")

AUTO_DUMP_SECONDS = 30  # set to 0 to disable the periodic dump
MAX_ITEMS_LOGGED = 5  # per inventory, to keep the log readable
# Inventories logged in full (every item). mInventories[8] is the freighter tech
# inventory; we need its complete list to find the matter beam tech id.
FULL_DUMP = {("mInventories", 8)}

# pyMHF implements hotkeys with the `keyboard` library, which installs a global
# low-level keyboard hook. Under Wine/Proton that coincided with the game
# ignoring all keyboard input, so the hotkey is OFF by default. The periodic
# dump above is the trigger instead. Flip this to test whether the hook is the cause.
USE_HOTKEY = False


def _maybe_hotkey(func):
    return on_key_pressed("f9")(func) if USE_HOTKEY else func


def _log_ship_teleport(ps) -> None:
    """Which ship is active, and does its tech inventory contain the teleport receiver?

    Feeds WorldState.ship_has_teleport_receiver in nms_qol.rules.
    """
    try:
        primary = ps.miPrimaryShip
        tech = ps.mShipInventoriesTechOnly[primary]
        found = []
        for i in range(len(tech.mStore)):
            el = tech.mStore[i]
            if str(el.Id) == "SHIP_TELEPORT":
                found.append(f"amount={el.Amount} fully_installed={el.FullyInstalled}")
        logger.info(f"primary ship index={primary}; SHIP_TELEPORT in its tech inventory: {found or 'no'}")
    except Exception:
        logger.exception("could not check ship teleport receiver")


def _dump() -> None:
    ps = gameData.player_state
    if ps is None:
        logger.info("player_state not available yet (game not loaded into a save?)")
        return

    try:
        loc = ps.mLocation
        ga = loc.GalacticAddress
        logger.info(
            f"location: reality_index={loc.RealityIndex} system_index={ga.SolarSystemIndex} "
            f"planet_index={ga.PlanetIndex} voxel=({ga.VoxelX},{ga.VoxelY},{ga.VoxelZ})"
        )
    except Exception:
        logger.exception("could not read location")

    groups = (
        ("mInventories", ps.mInventories),
        ("mShipInventories", ps.mShipInventories),
        ("mShipInventoriesCargo", ps.mShipInventoriesCargo),
        ("mShipInventoriesTechOnly", ps.mShipInventoriesTechOnly),
        ("mVehicleInventories", ps.mVehicleInventories),
    )
    for group_name, stores in groups:
        for idx, store in enumerate(stores):
            try:
                used = len(store.mStore)
                if used == 0:
                    continue  # skip unused slots in the fixed-size arrays
                name = str(store.mInventoryName) or "<unnamed>"
                logger.info(
                    f"{group_name}[{idx}] name={name!r} "
                    f"size={store.miWidth}x{store.miHeight} "
                    f"capacity={store.miCapacity} items={used}"
                )
                for i in range(used if (group_name, idx) in FULL_DUMP else min(used, MAX_ITEMS_LOGGED)):
                    el = store.mStore[i]
                    logger.info(f"    {str(el.Id)} x{el.Amount}/{el.MaxAmount}")
            except Exception:
                logger.exception(f"failed reading {group_name}[{idx}]")

    _log_ship_teleport(ps)

    try:
        logger.info(f"teleport endpoints: {len(ps.maTeleportEndpoints)}")
    except Exception:
        logger.exception("could not read teleport endpoints")


class InventorySpike(Mod):
    __author__ = "NMS-Mods"
    __description__ = "Read-only inventory dump (spike)"
    __version__ = "0.0.1"

    def __init__(self):
        super().__init__()
        self._last_auto = 0.0

    @_maybe_hotkey
    def on_f9(self):
        _dump()

    @main_loop.after
    def tick(self):
        if not AUTO_DUMP_SECONDS:
            return
        now = time.monotonic()
        if now - self._last_auto >= AUTO_DUMP_SECONDS:
            self._last_auto = now
            _dump()
