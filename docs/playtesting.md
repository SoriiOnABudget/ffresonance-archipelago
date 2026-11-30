# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`b2010ab2`), world `0.32.2` (`f487fd9c`), for round 132. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change since round 131. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 132

- [ ] The builds: the log shows `version 0.63.2 (build b2010ab2)`, and the client `world version 0.32.2 (build f487fd9c)`.
- [ ] `ffrap_welcome`: each item has a blank line before the next, and the last reads "You can check your settings and progress in the Archipelago menu." Does the taller window still fit the screen? Send a screenshot.
