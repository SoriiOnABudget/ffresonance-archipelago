# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`14e1934e`), world `0.32.2` (`061daaa7`), for round 130. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change since round 128, so keep that one and the same seed. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 130

- [ ] The builds: the log shows `version 0.63.2 (build 14e1934e)`, and the client `world version 0.32.2 (build 061daaa7)`.
- [ ] The welcome window on demand first. Load your Archipelago save, stand on the field, and run `ffrap_welcome` in the UE4SS console. A game dialog opens with an OK button: "Welcome to Archipelago, <slot name>!", your goal, the scaling line, the continents line, and where the Archipelago entry is. Does the text fit the window? Send a screenshot. The log has `welcome: write the message ...`, `welcome: OpenDialog ...`, `welcome: open true` and `welcome: shown`. If the game crashes, send the log: the last `welcome:` line names the step.
- [ ] Press OK: the window closes, the game goes on, and the log has `welcome: closed; the borrowed row's message emptied`.
- [ ] Fast travel to a place you have not visited, if the Map screen offers one: the game's own "cannot" window still shows as before (it borrows that row).
- [ ] A new Archipelago game from the title (a new seed, or the same one in a spare slot): about a second after you stand at the arrival, the welcome window opens by itself.
