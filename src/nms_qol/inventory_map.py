"""Meaning of the slots in cGcPlayerState.mInventories.

The slot order follows NMS.py's InventoryChoice enum. Status says how each entry
was established, so nobody mistakes a guess for a fact:

  "dump"  - matches the contents of a real inventory dump (2026-12-22)
  "enum"  - taken from the enum only; no matching inventory seen in the dump
  "open"  - unresolved

Pure data, no game imports.
"""

SLOTS = {
    0: ("Personal (general)", "dump"),  # substances, 84 items
    1: ("Personal tech", "dump"),  # JET1, ENERGY, upgrades
    2: ("Personal cargo", "enum"),
    3: ("Multitool tech", "dump"),  # UT_CANNON, SCAN1
    7: ("Freighter", "dump"),  # star charts, products
    8: ("Freighter tech", "dump"),  # F_TELEPORT, F_HYPERDRIVE, ...
    9: ("Freighter cargo", "enum"),
    26: ("Cooking ingredients", "dump"),  # plants, food
}
# Slots 12..21 are Chest1..Chest10: the ten universal storage containers. A
# player can build each one in a base or on the freighter. The dump shows ten
# player-named containers there (Main, Farm, Spec, Prec, Upgr, Trade, Ship,
# Misc, Fish, Exp); the owner says some are on the freighter and some in bases.
# OPEN: which container is placed where. NMS.py does not expose it yet, and the
# freighter-container rule depends on it.
CHEST_FIRST, CHEST_LAST = 12, 21
for _i in range(CHEST_FIRST, CHEST_LAST + 1):
    SLOTS[_i] = (f"Storage container {_i - CHEST_FIRST + 1}", "dump")


def describe(index: int) -> tuple[str, str]:
    """Return (label, status) for a mInventories index."""
    return SLOTS.get(index, (f"Unmapped slot {index}", "open"))


# Tech ids, as they appear in the tech inventories.
#
# SHIP_TELEPORT: seen with FullyInstalled=True in the active ship's tech
#   inventory (mShipInventoriesTechOnly[miPrimaryShip]). Not yet checked against
#   a ship that lacks the Teleport Receiver.
TELEPORT_RECEIVER_TECH_ID = "SHIP_TELEPORT"
# F_TELEPORT: seen in the freighter tech inventory (mInventories[8]). CANDIDATE
#   for the Matter Beam, because the owner describes the Matter Beam as the
#   freighter teleport tech. Unconfirmed: also compare with the full list of
#   freighter tech ids (the spike now dumps it in full).
MATTER_BEAM_TECH_ID = "F_TELEPORT"
