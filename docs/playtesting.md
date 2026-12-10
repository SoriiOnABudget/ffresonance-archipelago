# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.64.7` (`19c49d8c`), world `0.33.7` (`7a95ed67`), round 167, on the game as updated on 2026-12-10. The last release is v0.33.6 (tag `0.33.6`, from 405c4c8). Copy `Scripts` and the apworld, and generate a new seed (round 167 changes the boss logic).

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 167

- [ ] **First: the updated game (round 167).** The game's first update (2026-12-10) came with a new exe, so UE4SS has to find its way in again. **Does the game start with UE4SS and the mod, does the title show the Archipelago entry, and do an Archipelago new game and loading a seed's save work?** The log shows mod `0.64.7 (build 19c49d8c)`, and the client shows apworld build `7a95ed67`. If the game crashes at the start, send the crash folder.
- [ ] **Behemoth in tier D (round 167).** In the spoiler, Behemoth and the goal come after six continents, five party members, five Visions and the Airship. **When you meet him in logic, can a party with five members and five Visions beat him with good play?**
- [ ] **A Vision per party member (round 167).** Tier B bosses need three Visions, tier C four, tier D five. With `shuffle_visions` on you start with none, so the first tier B bosses come later than before. **In the spoiler, does each boss's sphere come after that many Visions? Do the early bosses still come at a fair pace?** Try one seed with `shuffle_visions: false` too.
- [ ] **The Colosseum's new shiny (round 167, idea 69).** The update added a shining spot in the Colosseum's reception that gives first-time Arena rewards the game thinks you missed. The mod gives a stand-in in place of those rewards, so the game may think every won battle was missed. On a seed's save with Arena battles won, go to the reception. **Does a shining spot show?** If it does, take a screenshot of what it lists before you close the window, and check the bag for a second Gaia Hammer (Titan's rock wants exactly one). Send the log.
- [ ] **The airship call (round 167).** The update fixed calling the airship before the story gives it. In a seed with `start_with_airship: false`, **before you receive the Airship, can you call it or find it on the world map?** **After you receive it, does it come as before?**
- [ ] **3D Resonance Movies (round 167).** The update's new setting is under Options > Gameplay. **Does it work in a seed's save, and is it left off the Archipelago page?**
- [ ] **A new usmap, for the next dump (round 167, optional).** Our usmap is from the old exe, so three of the game's tables read empty. When you have a minute: turn on UE4SS's `UsmapDumperMod`, start the game, wait 30 seconds at the title screen, close it and turn the dumper off again. Tell me where the new `Mappings.usmap` is.
