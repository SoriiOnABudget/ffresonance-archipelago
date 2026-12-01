# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: round 137 (v0.34.0 cycle, fixes from round 134 leg 2), mod `0.64.1` (`a72719d5`), world `0.33.1` (`37dd0547`). Last release: v0.33.0, mod `0.64.0` (`ccc8887b`), world `0.33.0` (`f487fd9c`), 2026-11-30 (public).

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with radar treasures on. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 137

- [ ] **Builds.** The log shows `version 0.64.1 (build a72719d5)`, and the client shows apworld build `37dd0547`. Copy `Scripts` and the apworld, and generate a new seed: the location names changed.
- [ ] **The new names.** The spoiler's names have no continent, such as "Town of Duggle - East-Central Street Chest". World map shinies and radar treasures read "World Map Shiny - Gronoa - North Bluff NW of Gaberada" and "World Map Radar Treasure - Dirnado - ...". Visions have no "(Vision)". **Do any names read wrong or clash?**
- [ ] **The welcome window.** On a new start it lists the Arena, the Chamber of Arms, espers and merchant ships as on or off. **Does the text still fit?**
- [ ] **Behemoth (round 137).** In leg 2 the walkway from the Crystal Tower's second section to its third let you through with no fight. It is a boss location now ("Crystal Tower: Behemoth", tier B, with a Crystal Fragment). **Does walking onto the walkway start the fight? After the win, does the walkway take you on, and do the check and fragment go out?** The log line is `story boss: map 3280 group 9051`. A sprite of Behemoth should stand on the walkway.
- [ ] **Battle sprites.** Every boss on the map now uses its battle sprite, as Byblos and Siren did. **Does each look right and stand on the floor?** Byblos is moved 350 towards the camera, out of the shelves. Sprites now come within 8,000 (it was 3,000): **does Ignis show before you reach him?** A boss with no sprite at all logs `sprite: ...` with why.
- [ ] **Adrastea's walk.** The zone's own walk target is cleared too now (`m_MoveTargetPoint`). **Does the fight start where you stand?**
- [ ] **The reward pop-up's font.** A quest reward on a black screen (Victoria Revivified) showed its names in the wrong font. They now take the game's SystemText font when the HUD is not up. **Does it match the "You found:" line?**
- [ ] **Logic.** Ifrit and Shiva ask for the Airship. Mysidia, Ever Blooming asks for Byblos. The Pharm shiny on the small islet ESE of Dragon's Maw asks for both Dragon's Maw bosses: a tester said in round 74 that the airship lands by its north door, so **can the airship reach that islet, or not?**
- [ ] **No "Learned from the story" line** in the item feed. It is still in the log.
- [ ] **Late boss rules (from v0.33.0).** When logic puts a tier C or D boss in reach (cave masters, the Sanctissimus fights, Intangir, the Rogue Magitek Weapon, Sephiroth, and now Dante), could you win with what you had? Note any that felt out of reach.
- [ ] **The laptop's timings.** On the laptop, play a few minutes on the field and in Dragon's Maw, and send the `perf:` lines.
