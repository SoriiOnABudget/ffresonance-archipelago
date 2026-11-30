# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: the v0.33.0 release, mod `0.64.0` (`ccc8887b`), world `0.33.0` (`f487fd9c`), 2026-11-30 (public). Before it: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change since round 131. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 132

- [ ] `ffrap_welcome`: each item has a blank line before the next, and the last reads "You can check your settings and progress in the Archipelago menu." Does the taller window still fit the screen? Send a screenshot.
