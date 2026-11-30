# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`7621a6db`), world `0.32.2` (`17d001e0`), for round 126. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change, so the seed from rounds 124 and 125 still works. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 126

- [ ] The builds: the log shows `version 0.63.2 (build 7621a6db)`, and the client `world version 0.32.2 (build 17d001e0)`.
- [ ] Custom scaling at a tab switch (the default). On the Settings tab, turn **AP: Custom scaling** on, then switch to the Seed tab and back to Settings. Do the five sliders show in place of the two strengths? The log has `apmenu: Custom scaling on: its rows shown, the others hidden` and `apmenu: 7 rows written; the list changes at a tab switch or the next open`. Turn it off and switch tabs again: the strengths come back.
- [ ] Custom scaling at once (a test switch). In the UE4SS console run `ffrap_apmenu live on`, open the Archipelago page, and flip **AP: Custom scaling** on and off a few times, with the keyboard and with a gamepad. The rows should change at once, with the cursor still on Custom scaling. Does the screen flash to the Seed tab? Can a gamepad still reach every row? Send the `apmenu:` lines (`TabSelect 1 true, 0 true; list items A -> B; cursor to row 5`). If the game crashes, send the crash folder and the log: the last `apmenu:` line names the step.
- [ ] The sliders start from the strengths in force. With Custom off, set **AP: Enemy strength** to Expert, then turn Custom on in the same visit. The log's `the Custom sliders follow the strengths:` line starts `100/105/115`, and the Enemy sliders show 100, 105 and 115.
- [ ] Log lines: with **AP: Boss scaling** off, the `scale: party level ...` line reads `...; bosses off; MRP as level ...` with no boss numbers. With Custom on, it reads `strength custom 88/75/90/100/100` (whole numbers, no `.0`).
