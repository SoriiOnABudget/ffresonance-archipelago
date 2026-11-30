# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`e12b7a1f`), world `0.32.2` (`f487fd9c`), for round 131. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts` and the apworld (the client sends two more settings). The same seed still works. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 131

- [ ] The builds: the log shows `version 0.63.2 (build e12b7a1f)`, and the client `world version 0.32.2 (build f487fd9c)`.
- [ ] `ffrap_welcome` on your Archipelago save (with the new client connected). The window now reads: the welcome with your slot name; "Goal: win the last battle at the top of the Crystal Tower."; "The tower's top needs N party members, N Visions and N Crystal Fragments." (only the ones your yaml asks for); "Shuffled: party members, Visions, key items." (and "In their usual places: ..." for any your yaml leaves vanilla); "Optional checks: ..." with any that are off after "Off:"; and the Archipelago entry line. Do these match your yaml? Does it all fit? Send a screenshot.
