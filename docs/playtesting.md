# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`5c23f7b5`), world `0.32.2` (`17d001e0`), for rounds 122 and 123. Last release: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27. Hotfix v0.32.1 (mod `0.63.1` `a6a858dc`, world `0.32.1` `e0989726`) is packaged from `release/0.32`, not released yet.

Install: copy `FFRArchipelago/Scripts`, and copy `dist/ff_resonance.apworld` into `custom_worlds`. The apworld changed only in the client (Universal Tracker), so round 121's seed still works; a new seed is fine too. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from rounds 122 and 123

- [ ] The builds: the log shows `version 0.63.2 (build 5c23f7b5)`, and the client `world version 0.32.2 (build 17d001e0)`.
- [ ] Grandshelt's capital on the Map screen (round 123, a tester's report). Walk into the capital from the world map and stand there for a few seconds. The log has `fast travel: map 2010 walked in`, `2011` and `2017`, and on a save that lost it, `fast travel: maps ... marked visited again`. Leave, open the Map screen: is the capital shown, and does fast travel go there? Do the same for the castle (`2012`, `3020`).
- [ ] Adrastea in Mobliz Shipyard (map 3060). On round 121's seed, the shipyard's Magic Pot already set Adrastea's flag, so first type `ffrap_flag 1252 off` in the UE4SS console (the check stays sent). Then walk up to the third lift on the ground floor. Does the fight start just before the lift's blocking box? The log's `story boss: map 3060 ...` line should end with `zone 47 moved from -940, 12019, 0 to -400, 13780, 40` (or `in place`); send it either way. After the win: are you still in the shipyard, and what pop-up showed?
- [ ] The shipyard's Magic Pot: beat it (top floor, near the chests). No `check boss:9016` this time, and the pot stays gone after leaving and coming back.
- [ ] A story boss's pop-up: after any story boss win (Adrastea, Aether in the Wind Shrine, and so on), what showed on screen: a Potion, the Archipelago item, or nothing? The log has had no `chest pop-up for boss:...` line with the text set for a story boss yet.
- [ ] No Lid lines in flight: with a Progressive Radar, dig a few treasures. Lid says nothing after any dig. The log has `radar: Lid's lines after N digs turned off` once.
- [ ] Story skills in Level Up: in the Level Up screen, Lid's list shows `Lv.30 Enterprise Airstrike`, Fina's `Lv.40 Holy`, Rain's `Lv.43 The Power Within`. The log has `story skills: 3 level table rows list them`. Once a character reaches the level, is the skill in their abilities, and does it work in battle?
- [ ] The Seed tab: the last line reads "Scaling: enemies follow your party's level, so no area is out of reach (...)" with your strength. Turn scaling off on the Settings tab: it reads "Scaling: off, enemies keep the game's levels (Settings tab)".
- [ ] Universal Tracker in the client: with `tracker.apworld` in `custom_worlds`, open **Final Fantasy Resonance Client**. The log says "Universal Tracker found", the window has a **Tracker** tab, and it lists locations in logic once connected. Checks still go out, and items still come in. Without `tracker.apworld`, the client works as before.
