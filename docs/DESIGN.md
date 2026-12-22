# Design

## Platform

**Windows 11 (native) is the supported platform.** The Linux/Proton route was tried and shelved; see [linux/README.md](linux/README.md). The mod hooks the running game with pyMHF and NMS.py.

## Architecture

Two layers, deliberately separated:

- **Logic layer** (`src/nms_qol/`): plain Python, no game imports. Takes a `WorldState` snapshot and answers questions ("can I open the freighter containers right now?"). Fully unit-testable on any OS with no game installed.
- **Game adapter** (per-mod, runs inside the game via pyMHF + NMS.py): reads memory, builds a `WorldState`, calls the logic layer, and only then acts.

Features never read game memory to make access decisions directly. They ask the rules module.

## The no-advantage rule set

Each rule mirrors, or is stricter than, what the base game enforces. Never more permissive. Source for the base-game behaviour is the project owner's description; none of it is verified in-game yet.

| Inventory | Base game | Mod rule |
|---|---|---|
| Player (exosuit, multitool) | always | always |
| Current ship | anywhere, with the Teleport Receiver | Teleport Receiver installed, or the player is at the ship |
| Freighter core (general + tech) | anywhere in the universe, with the Matter Beam | Matter Beam installed, or the player is aboard the freighter |
| Containers on the freighter | Matter Beam and freighter in the player's system | **only while the player is aboard the freighter** (deliberately stricter) |
| Containers in bases | while interacting | while interacting |

"Ship" means the active starship; corvettes are treated like any other ship.

Why stricter for freighter containers: the mod's main job is automatic sorting that the owner currently does by boarding the freighter and doing it by hand. Requiring presence aboard matches that, and it avoids needing to know where the freighter is.

If a rule can't be verified, the safe default is **deny**.

## What the game adapter can read today

| Fact | Source | Status |
|---|---|---|
| Ship has Teleport Receiver | `SHIP_TELEPORT` in `mShipInventoriesTechOnly[miPrimaryShip]`, `FullyInstalled` | seen; not tested against a ship without it |
| Freighter has Matter Beam | `F_TELEPORT` in `mInventories[8]` (freighter tech) | candidate id; unconfirmed |
| Player is aboard the freighter | `cGcPlayerEnvironment.IsOnboardOwnFreighter` exists in NMS.py | not yet called or hooked |
| Player is at the ship | unknown | not readable yet, so the rule denies |
| Which container is on the freighter | unknown (containers are one of ten universal slots, 12 to 21 in `mInventories`) | not readable yet |
| Player interacting with a container | unknown | not readable yet |
| Freighter location | no field in NMS.py | not needed under the current rules |

## Open questions

- Matter Beam tech id: is it `F_TELEPORT`? Compare with the full freighter tech list.
- How to tell which of the ten containers is built on the freighter, and which are in bases. Without this the freighter-container rule has to deny.
- How to read "player is aboard the freighter" safely (hooking versus calling a game function).
- How to detect "interacting with a container" and "at the ship".
- Which game function decides whether the game lets you open an inventory. Reading its answer would mirror the game's own rule exactly and may be better than re-deriving rules from memory.

## Why a rules module and not per-feature checks

A transfer feature, a search feature and a "sort everything" feature all need the same answer to "is X reachable?". One implementation means a single place to audit for accidental advantage.

## Risks

- NMS has no official mod API. Game updates move function addresses and can break hook-based mods until NMS.py catches up. One field offset (`maTeleportEndpoints`) is already wrong for the tested build.
- Writing inventory state can corrupt saves. Back up saves before testing anything that writes.
- Multiplayer: do not assume item moves are safe to apply while other players are in the session.
- Mods must not register pyMHF hotkeys if Wine support is ever revisited (see the Linux findings). On Windows this has not been tested either way.
