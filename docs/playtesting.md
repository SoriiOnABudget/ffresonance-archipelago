# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`8a217013`), world `0.32.2` (`17d001e0`), for rounds 124 and 125. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change, so round 124's seed still works. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from rounds 124 and 125

- [ ] The builds: the log shows `version 0.63.2 (build 8a217013)`, and the client `world version 0.32.2 (build 17d001e0)`.
- [ ] The Settings tab, Custom scaling off (round 125, ideas 49 and 56). The scaling rows read, in order: **AP: Custom scaling** (Off), **AP: Enemy scaling**, **AP: Enemy strength**, **AP: Boss scaling**, **AP: Boss strength**. No sliders. If you had a strength set before, both strengths show it. Each row's help text fits at the bottom of the screen.
- [ ] Separate strengths: set Enemy strength to Casual and Boss strength to Expert, and leave the page. The log's `scale: party level ...` line says `strength enemies casual, bosses expert`. The Seed tab's last line ends `(enemies Casual, bosses Expert)`. Fight a battle: the `battle: won` line names the same.
- [ ] Separate switches: turn Boss scaling off. The Seed tab reads "Scaling: enemies follow your party's level, bosses keep the game's levels (...)", and a boss fights at the game's own level (Libra, or the boss's name plate). Then Enemy scaling off with Boss scaling on: "Scaling: bosses follow your party's level, other enemies keep the game's levels (...)". Both off: "Scaling: off, enemies keep the game's levels".
- [ ] Custom scaling: turn it on and leave the page, then open it again. Now the strengths are gone and five sliders show: **Enemy level (%)**, **Enemy HP (%)**, **Enemy attack (%)**, **Boss level (%)**, **Boss power (%)**. They start at the strengths you had (for Normal: 92, 85, 100, 103, 105). The log had `apmenu: the Custom sliders follow the strengths: ...` the time before. Does the page change without the reopen, or only after it? Does the gamepad skip any rows?
- [ ] Custom values: move a slider (say Enemy HP to 50) and leave the page. The scale line says `strength custom 92/50/100/103/105`, and enemies are softer. Turn Custom off: the strengths come back at the next open, and the scale line names them again.
- [ ] After a game restart, every one of these settings is as you left it (`settings: ...` near the top of the log).
