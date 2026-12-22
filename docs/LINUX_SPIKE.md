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
2. Download the **Windows** 64-bit Python installer (3.13 recommended) from https://www.python.org/downloads/windows/ into `~/Downloads`, e.g. `python-3.13.1-amd64.exe`. This is not the Linux Python you already have.
3. Run it inside the game's prefix, using the **absolute path** (protontricks-launch resolves relative names against the current directory):
   `protontricks-launch --appid 275850 ~/Downloads/python-3.13.1-amd64.exe`
   In the installer, tick **"Add python.exe to PATH"** before clicking Install.
4. Check it landed: `protontricks -c "wine python --version" 275850`. Note the `wine` prefix: `protontricks -c` runs a *Linux* shell with the prefix set, so a bare `python` there is your Linux Python.
5. Install the packages into the prefix's Python: `protontricks -c "wine python -m pip install nmspy" 275850`
6. Put `spike/dump_inventories.py` in the NMS.py mods folder.
7. Start NMS from Steam and get into a save.
8. Start pyMHF **inside the same prefix**: `protontricks -c "wine python -m pymhf run nmspy" 275850`.
9. Press F9 in game, or wait 30 s, and read the pyMHF log.

## Pass criteria

- [ ] pyMHF attaches and logs hooks firing
- [ ] `player_state` becomes available after loading a save
- [ ] Log shows your real inventories (names, sizes, item counts)
- [ ] Teleport endpoints count is readable

## If it fails

Fall back to the Windows path (dual-boot is available) and keep developing against the same code. The logic layer in `src/nms_qol/` is OS-independent, so only the thin game adapter is affected. Record where it failed below so we can decide whether Linux is worth more effort.

## Results

_(fill in)_
