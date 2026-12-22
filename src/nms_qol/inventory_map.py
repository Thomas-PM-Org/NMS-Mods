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
# Slots 12..21 are Chest1..Chest10. The dump shows ten player-named containers
# there (Main, Farm, Spec, Prec, Upgr, Trade, Ship, Misc, Fish, Exp).
# OPEN: whether each container is on the freighter or in a base. The freighter
# access rule depends on this.
CHEST_FIRST, CHEST_LAST = 12, 21
for _i in range(CHEST_FIRST, CHEST_LAST + 1):
    SLOTS[_i] = (f"Storage container {_i - CHEST_FIRST + 1}", "dump")


def describe(index: int) -> tuple[str, str]:
    """Return (label, status) for a mInventories index."""
    return SLOTS.get(index, (f"Unmapped slot {index}", "open"))
