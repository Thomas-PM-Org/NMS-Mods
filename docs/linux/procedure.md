# Procedure: running pyMHF + NMS.py under Proton (Linux)

> Historical. This worked on 2026-12-22, then became unstable and Linux was shelved. See [README.md](README.md) for the decision and [findings.md](findings.md) for what went wrong.

**Status when written: worked for read-only inventory access.** Verified on Kubuntu with native Steam, Proton - Experimental (prefix version 11.0-100), nmspy 187408.1, pymhf 0.2.6, Python 3.13.1 (Windows build, inside the game's prefix).

Known limitation: registering any pyMHF hotkey (`@on_key_pressed`) makes the game ignore the keyboard under Wine (mouse still works). Confirmed by test: with the spike's hotkey removed, the keyboard works. Mods must not use pyMHF hotkeys here; use timers or other triggers.

## How it works

NMS.py and pyMHF are Windows-only (`pywin32`, `pymem`, `cyminhook`, `keyboard`). They attach to `NMS.exe` through Windows APIs. Under Linux that means running **Windows Python inside the game's Proton prefix**. Everything below runs through `proton run`, not `protontricks` (protontricks failed here because current Steam keeps `appcache/appinfo` as a directory, not `appinfo.vdf`).

## One-time setup

1. Download the Windows 64-bit Python installer (3.13) from python.org into `~/Downloads`.
2. Set the variables (every new terminal):
   ```
   export STEAM_COMPAT_DATA_PATH=~/.local/share/Steam/steamapps/compatdata/275850
   export STEAM_COMPAT_CLIENT_INSTALL_PATH=~/.local/share/Steam
   PROTON=~/.local/share/Steam/steamapps/common/"Proton - Experimental"/proton
   CFG=$STEAM_COMPAT_DATA_PATH/pfx/drive_c/users/steamuser/AppData/Roaming/pymhf/nmspy
   ```
3. Run the installer inside the prefix with an **absolute path**, ticking "Add python.exe to PATH":
   `"$PROTON" run ~/Downloads/python-3.13.1-amd64.exe`
4. Install NMS.py. Console output from `proton run` disappears when the window closes, so capture it:
   ```
   "$PROTON" run "$STEAM_COMPAT_DATA_PATH/pfx/drive_c/users/steamuser/AppData/Local/Programs/Python/Python313/python.exe" -c "import subprocess,sys; r=subprocess.run([sys.executable,'-m','pip','install','nmspy'],capture_output=True,text=True); open('Z:/tmp/pip.txt','w').write(r.stdout+r.stderr)"
   tail -30 /tmp/pip.txt
   ```
5. Write the pyMHF config. Do **not** use `pymhf config`: its menu is unreadable in Wine's console.
   ```
   mkdir -p "$CFG"; rm -f "$CFG/.config_in_progress"
   cat > "$CFG/pymhf.local.toml" <<'EOF'
   [pymhf.local_config]
   mod_dir = 'Z:\home\<you>\<path to repo>\spike'
   start_paused = false
   exe = "Z:/home/<you>/.local/share/Steam/steamapps/common/No Man's Sky/Binaries/NMS.exe"
   EOF
   ```
   The absolute `exe` matters: without it pyMHF asks the game process for its path (`S:\...`), which does not resolve from our session.
6. Enable "Scaled by the system" for legacy (X11) applications in KDE Display settings, or the Wine console is tiny on HiDPI.

## Every run (order matters)

1. Launch NMS from Steam. Wait at the main menu.
2. `"$PROTON" run cmd.exe` opens a Windows prompt in the prefix. This **deletes the `s:` drive link** the running game needs for its working directory.
3. Only now recreate it: `ln -s ~/.local/share/Steam $STEAM_COMPAT_DATA_PATH/pfx/dosdevices/s:`
4. In the cmd window: `python -m pymhf run nmspy`
5. Expect `Found an already running instance`, `Python injected`, `Exe hash is: ...`, `pyMHF injection complete!`.
6. Load a save. The spike logs inventories every 30 s.

pyMHF's own game launch (`steam://rungameid`) hangs under Wine; always attach to an already running game. Any pyMHF error kills the game process, so expect to relaunch NMS after a failure.

## Results

- Attach, injection, hooks and the periodic mod timer all work.
- Inventories read correctly from `cGcPlayerState`: personal, ship, ship tech, vehicle and named containers, with item ids and amounts.
- Procedural item ids (generated tech and weapons) contain non-text bytes and print as `\x80` escapes.
- Ship tech inventory contains `SHIP_TELEPORT` entries, so the teleport-receiver rule can be derived from game memory. See the spike's `_log_ship_teleport`.
- `maTeleportEndpoints` raised an error on first read; the spike now logs the full exception.
- Registering a pyMHF hotkey (the `keyboard` library's global hook) made the game ignore the keyboard; removing it fixed it. Confirmed.
- Teleport-receiver rule: active ship (`miPrimaryShip`) tech inventory held `SHIP_TELEPORT` with `FullyInstalled=True` and amount -1. Not yet checked against a ship that lacks the receiver.
- `maTeleportEndpoints` returns a negative vector length (`__len__() should return >= 0`), so that field's offset or layout does not match this game build. Do not rely on it.
- `mInventories[n]` follows NMS.py's `InventoryChoice` order after all; see `src/nms_qol/inventory_map.py` for the mapping and how each entry was established. Slots 12 to 21 are the ten storage containers.
- NMS.py has no field for where the freighter is (only its transform matrix and an `IsOnboardOwnFreighter` check). The freighter 'same system' rule cannot be read directly yet.

## Logs

The pyMHF log window also writes a file, `pymhf-<timestamp>.log`, into the log directory. With our config that is the game's `Binaries` folder:
`ls -t ~/.local/share/Steam/steamapps/common/"No Man's Sky"/Binaries/pymhf-*.log | head -3`
