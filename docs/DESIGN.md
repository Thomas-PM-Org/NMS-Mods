# Design

## Architecture

Two layers, deliberately separated:

- **Logic layer** (`src/nms_qol/`): plain Python, no game imports. Takes a `WorldState` snapshot and answers questions ("can I transfer to the freighter right now?"). Fully unit-testable on Linux with no game installed.
- **Game adapter** (per-mod, runs inside the game via pyMHF + NMS.py): reads memory, builds a `WorldState`, calls the logic layer, and only then acts.

Features never read game memory to make access decisions directly. They ask the rules module.

## The no-advantage rule set

Each rule must mirror what the base game already enforces. Rules we have so far, as stated by the project owner:

| Rule | Status |
|---|---|
| Cannot teleport to a ship unless it has a teleport receiver | Implemented, unverified in-game |
| Cannot transfer to freighter storage unless the freighter is in the same system or has the matter beam | Implemented, **semantics unverified** (see below) |

Open questions to settle against the real game before trusting a rule:

- Does the matter beam work from any system, or only within some range?
- Is "same system" the right test for freighter access, or does the freighter also have to be the *active* one?
- Which ship inventories are reachable while on foot, and from how far away?
- Local storage containers: presumably only while interacting with that container. Confirm.

If a rule can't be verified, the safe default is **deny**.

## Why a rules module and not per-feature checks

A transfer feature, a search feature and a "send all to X" feature all need the same answer to "is X reachable?". One implementation means a single place to audit for accidental advantage.

## Risks

- NMS has no official mod API. Game updates move function addresses and can break hook-based mods until NMS.py catches up.
- Writing inventory state can corrupt saves. Back up saves before testing anything that writes.
- Multiplayer: do not assume item moves are safe to apply while other players are in the session.
