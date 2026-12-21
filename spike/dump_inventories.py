"""Spike: read-only dump of player inventories via NMS.py / pyMHF.

UNTESTED. Written against the nmspy 187408.1 / pymhf 0.2.6 sources, never run
against the game. Purpose: prove we can (1) get hooked into the game, (2) read
the player state, (3) see inventory contents. Nothing here writes to the game.

Install: drop this file in your NMS.py mods folder, then run `pymhf run nmspy`.
Trigger: press F9 in game, or wait for the periodic dump (see AUTO_DUMP_SECONDS).
The periodic dump exists because global key hooks may not work under Wine/Proton.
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


def _dump() -> None:
    ps = gameData.player_state
    if ps is None:
        logger.info("player_state not available yet (game not loaded into a save?)")
        return

    try:
        loc = ps.mLocation
        logger.info(
            f"location: reality_index={loc.RealityIndex} "
            f"galactic_address={loc.GalacticAddress}"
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
                for i in range(min(used, MAX_ITEMS_LOGGED)):
                    el = store.mStore[i]
                    logger.info(f"    {str(el.Id)} x{el.Amount}/{el.MaxAmount}")
            except Exception:
                logger.exception(f"failed reading {group_name}[{idx}]")

    try:
        logger.info(f"teleport endpoints: {len(ps.maTeleportEndpoints)}")
    except Exception:
        logger.info("could not read teleport endpoints (std.vector API may differ)")


class InventorySpike(Mod):
    __author__ = "NMS-Mods"
    __description__ = "Read-only inventory dump (spike)"
    __version__ = "0.0.1"

    def __init__(self):
        super().__init__()
        self._last_auto = 0.0

    @on_key_pressed("f9")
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
