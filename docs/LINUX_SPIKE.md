# Linux spike: can pyMHF + NMS.py run under Proton?

**Status: untested.** Nothing below has been verified. This file is the test plan; fill in the results as you go.

## Why this is uncertain

NMS.py runs on pyMHF, which depends on Windows-only packages (`pywin32`, `pymem`, `cyminhook`, `keyboard`, `pywinctl`). It attaches to `NMS.exe` through Windows APIs. NMS under Linux is `NMS.exe` running in Wine via Proton, so the plan is to run **Windows Python and pyMHF inside the same Wine prefix as the game**, not native Linux Python.

Known risks, in the order they are likely to bite:

1. Windows Python / `pywin32` won't install or import under Wine.
2. pyMHF can't find or open the game process (process enumeration, `OpenProcess`, remote injection) across Wine.
3. The `keyboard` global hook doesn't fire (that's why the spike also has a timer-based dump).
4. The game binary doesn't match the version NMS.py has patterns for. Run `pymhf cmd check --exe="NMS.exe" nmspy` to see whether the patterns match your build.
5. The DearPyGui GUI window doesn't render. Disable it in the pyMHF config if needed (`[pymhf.gui] shown = false`).

## Steps

Prerequisites: Steam, NMS installed and run at least once under Proton (so the prefix exists), `protontricks` installed.

1. Find the prefix: `~/.local/share/Steam/steamapps/compatdata/275850/pfx`
2. Install Windows Python into that prefix (64-bit, 3.10 to 3.13; NMS.py says 3.14 is not yet supported). Use `protontricks-launch --appid 275850 python-installer.exe`.
3. In the same prefix, install the packages: `protontricks -c "python -m pip install nmspy" 275850` (adjust to however Python landed in the prefix).
4. Put `spike/dump_inventories.py` in the NMS.py mods folder.
5. Start NMS from Steam and get into a save.
6. Start pyMHF **inside the same prefix**: `protontricks -c "python -m pymhf run nmspy" 275850`.
7. Press F9 in game, or wait 30 s, and read the pyMHF log.

## Pass criteria

- [ ] pyMHF attaches and logs hooks firing
- [ ] `player_state` becomes available after loading a save
- [ ] Log shows your real inventories (names, sizes, item counts)
- [ ] Teleport endpoints count is readable

## If it fails

Fall back to the Windows path (dual-boot is available) and keep developing against the same code. The logic layer in `src/nms_qol/` is OS-independent, so only the thin game adapter is affected. Record where it failed below so we can decide whether Linux is worth more effort.

## Results

_(fill in)_
