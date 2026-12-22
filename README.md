# NMS-Mods

Quality-of-life inventory management mods for No Man's Sky.

## Ground rules

1. **QoL only, no gameplay advantage.** A mod may make an action faster or less tedious. It must never make an action *possible* that the base game wouldn't allow at that moment.
2. **Every feature goes through the shared rules module** (`src/nms_qol/rules.py`). No feature decides on its own whether an inventory is reachable.
3. **Read-only first.** New features start as read-only (display, search, sort preview) before they are allowed to move items.
4. **Single-player first.** Do not ship anything that writes inventory state until it has been tested for behaviour in multiplayer sessions.

## Layout

| Path | What |
|---|---|
| `src/nms_qol/` | Pure-Python logic. No game imports, so it is unit-testable on any OS. |
| `src/nms_qol/rules.py` | Shared access rules: "is this inventory reachable right now?" |
| `tests/` | Tests for the logic layer. Run with `pytest`. |
| `spike/` | Throwaway experiments that need the running game. |
| `docs/DESIGN.md` | Architecture and the no-advantage rule set. |
| `docs/linux/` | The Linux/Proton experiment: decision, findings, and the procedure that worked. |

## Platform

Windows 11 (native) is the supported platform. We got the hooking framework reading real inventories under Linux/Proton, but it became unstable and was shelved; see [docs/linux/README.md](docs/linux/README.md). Revisit if Hello Games adds mod support or a native Linux build.

## Status

Spike phase. The spike reads all of a player's inventories from the running game and the rules module encodes the access rules. No feature moves items yet.
