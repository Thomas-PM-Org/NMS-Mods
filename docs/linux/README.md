# Linux experiment

**Decision (2026-12-22): development continues on native Windows 11. Linux is unsupported.**

We tried to run the hooking framework (pyMHF with NMS.py) under Steam Proton on Linux. It got far enough to read real inventories from the running game, then became unstable. Rather than keep spending effort on the compatibility layer, the project moves to Windows and this directory records what was learned, so that nobody has to repeat it and so that it can be picked up again.

## Outcome in one paragraph

On Kubuntu with native Steam and Proton - Experimental, we attached pyMHF to a running NMS, loaded NMS.py's hooks, and read every inventory from `cGcPlayerState` with correct item ids and amounts. That proves the mod approach works. What did not work reliably is the process around it: pyMHF cannot launch the game itself under Wine, the attach procedure depends on fragile prefix manipulation, and by the end the game was crashing around the time the attach steps were being performed.

## What worked

- Windows Python and all of NMS.py's Windows-only dependencies installed inside the game's Proton prefix from prebuilt wheels, no compiling.
- Attaching to an already running game, injection, hook loading and a mod timer.
- Reading inventories, the active ship's tech (including the Teleport Receiver) and the freighter's tech.

## What did not

- pyMHF launching the game through Steam (it hangs).
- Interactive pyMHF menus (unreadable in Wine's console).
- Any pyMHF hotkey (the game stops accepting keyboard input).
- Stability: by the end, crashes during the attach sequence.

Details, causes and confidence levels are in [findings.md](findings.md). The working procedure as it stood is in [procedure.md](procedure.md).

## Ideas not tried

None of these are verified; they are the next things we would test, roughly in order of likelihood.

1. Call Proton's bundled `wine` directly with the prefix, instead of `proton run`. `proton run` appears to reset the prefix's drive links each time it starts, which the running game seems to depend on. This is the leading suspect for the late instability, but that is a hypothesis.
2. Start the game and pyMHF in the same Proton session, for example through a Steam launch option wrapper, so no second session touches the prefix.
3. Use pyMHF's `pid` option instead of attaching by executable name.
4. Disable pyMHF's GUI and log windows to reduce what Wine has to host.
5. A dedicated non-Steam Wine prefix. This loses Steam's integration and is the least attractive.

## When to revisit

- Hello Games ships official mod support or a native Linux build.
- NMS.py or pyMHF gain documented Wine/Proton support.
- Someone finds a reproducible cause for the crashes.

## What this means for the code

The mod logic is split so the platform matters as little as possible: `src/nms_qol/` is plain Python with no game imports and runs anywhere. Only the thin game adapter (hooks, memory reads) is platform-specific, and that is Windows-only for now.
