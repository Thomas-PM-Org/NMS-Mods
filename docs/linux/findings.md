# Findings: running pyMHF + NMS.py on Linux

Chronological record of every obstacle met on 2026-12-22. Each entry says what happened, what we believe caused it, and how sure we are.

Confidence: **confirmed** (a change fixed it or the source proves it), **likely** (fits the evidence, not isolated), **unknown**.

Environment: Kubuntu 26.04, KDE Plasma 6 on Wayland, native Steam, Proton - Experimental (prefix last used with version 11.0-100), nmspy 187408.1, pymhf 0.2.6, Windows Python 3.13.1 inside the prefix.

## 1. protontricks could not be used

- **Symptom:** `protontricks-launch` failed on a relative installer path, then with `FileNotFoundError` for `appcache/appinfo.vdf`.
- **Cause (likely):** the installed Steam keeps app info in an `appinfo/` directory, not the old single `appinfo.vdf` file, and the distro's protontricks expects the old layout. The relative-path failure was a documentation error (it resolved against the current directory).
- **Resolution:** skip protontricks; call Proton directly with `STEAM_COMPAT_DATA_PATH`, `STEAM_COMPAT_CLIENT_INSTALL_PATH` and `proton run`.

## 2. Windows console output disappears

- **Symptom:** `proton run python.exe --version` flashed a console window and closed it.
- **Cause (confirmed):** console programs get their own Wine console window that closes on exit.
- **Resolution:** have Python write to a file under `Z:/tmp`, or open a persistent prompt with `proton run cmd.exe`.

## 3. Interactive pyMHF commands need a real console

- **Symptom:** with output captured to a file, pyMHF crashed with `NoConsoleScreenBufferError`.
- **Cause (confirmed):** pyMHF's prompts use a library that needs a real Windows console; capturing output removed it.
- **Resolution:** run those commands in the `cmd.exe` window.

## 4. pyMHF menus are unreadable

- **Symptom:** the configuration menu printed raw escape codes.
- **Cause (likely):** Wine's console does not interpret the colour and cursor codes the prompt library sends.
- **Resolution:** skip the menu and write `pymhf.local.toml` by hand (format in [procedure.md](procedure.md)).

## 5. Tiny console window

- **Cause (likely):** Wine windows run through XWayland and are not scaled.
- **Resolution (confirmed):** KDE Display settings, "Legacy applications (X11)": "Scaled by the system".

## 6. pyMHF cannot launch the game

- **Symptom:** after `Running from steam`, the game process existed but never showed a window and used almost no CPU. pyMHF printed nothing further.
- **Cause (unknown):** in the source, pyMHF starts the game with a `steam://rungameid` URL and then waits to find `NMS.exe` among Steam's child processes. Under Wine that search apparently never succeeds, but we did not prove where it stalls.
- **Aftermath:** the game then also failed to show a window when launched normally, until leftover Wine processes were cleared. Cause of that: unknown, probably the stuck session.
- **Resolution:** do not use pyMHF's launch path. Start the game from Steam first, then attach. pyMHF checks for an already running `NMS.exe` and injects into it.

## 7. Attach failed on the game's executable path

- **Symptom:** `FileNotFoundError` for `S:\steamapps\common\No Man's Sky\Binaries\NMS.exe`; pyMHF then killed the game.
- **Cause (confirmed):** pyMHF asks the game process for its path. The game's session has an `S:` drive for the Steam library; our `cmd.exe` session does not.
- **Resolution:** set an absolute `exe` in the config using the `Z:` drive. With it set, pyMHF skips asking the process.

## 8. The `s:` drive link is deleted

- **Symptom:** creating `dosdevices/s:` by hand worked until the next `proton run`, which removed it.
- **Cause (likely):** `proton run` re-initialises the prefix's drive links each time it starts.
- **Related failure (likely):** with `s:` gone, pyMHF's injected code failed on import with `'.' does not exist`, since the game's working directory lives on `S:`.
- **Workaround:** create the link after the `cmd.exe` window opens, not before.
- **Why it matters:** this means a second Proton session was changing a running game's prefix. It is the leading suspect for the instability in section 10. Unverified.

## 9. Keyboard stopped working in game

- **Symptom:** mouse worked, keyboard did not, once pyMHF was attached. Clicking the game window did not help.
- **Cause (confirmed):** registering a pyMHF hotkey installs the `keyboard` library's global hook. With the spike's single hotkey removed, keyboard input returned.
- **Resolution:** mods must not use pyMHF hotkeys under Wine.
- **Side effect (cosmetic):** the game's taskbar icon merged with pyMHF's window in Plasma.

## 10. Late instability

- **Symptom (reported by the project owner):** the game began crashing around the steps that open the `cmd.exe` session and recreate the `s:` link. We did not capture a crash log.
- **Cause (unknown):** consistent with section 8, but not isolated.
- **Outcome:** Linux shelved.

## Data findings worth keeping (these hold on Windows too)

- `cGcPlayerState` offsets for the inventory arrays are correct for the tested build: item ids and amounts matched the game.
- `mInventories` follows NMS.py's `InventoryChoice` order; see `src/nms_qol/inventory_map.py`.
- Procedural item ids contain non-text bytes and print as `\x80` escapes.
- `maTeleportEndpoints` returned a negative vector length: that field's offset does not match this build. Do not rely on it.
- NMS.py has no field for the freighter's location.
