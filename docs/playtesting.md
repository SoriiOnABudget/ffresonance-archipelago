# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`835b0b16`), world `0.32.2` (`17d001e0`), for round 127. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change, so the seed from rounds 124 to 126 still works. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 127

- [ ] The builds: the log shows `version 0.63.2 (build 835b0b16)`, and the client `world version 0.32.2 (build 17d001e0)`. Near the top: `apmenu: switch press hook registered`.
- [ ] Custom scaling flips at once, with no console command now. On the Settings tab, flip **AP: Custom scaling** on and off a few times with the keyboard, then with a gamepad, then with the mouse. How long does each take to show now? The log has `apmenu: Custom scaling read as on, N ms after the key press` (no time for a mouse click), then the `TabSelect` line. The cursor stays on Custom scaling. Can a gamepad still reach every row?
- [ ] The Custom scaling help text at the bottom reads "On: set enemy and boss levels and power with sliders, in place of the two strengths." and fits.
