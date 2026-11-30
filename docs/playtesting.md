# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: round 134 (v0.34.0 cycle, Stage A fixes and the first Stage B bosses), mod `0.64.1` (`2ede553e`), world `0.33.1` (`e22cc0ea`). Last release: v0.33.0, mod `0.64.0` (`ccc8887b`), world `0.33.0` (`f487fd9c`), 2026-11-30 (public).

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with radar treasures on. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 134

- [x] **Builds.** The log shows `version 0.64.1 (build 2ede553e)`, and the client shows apworld build `e22cc0ea`.
- [ ] **The radar received in flight.** Get a Progressive Radar while flying. The log should show `radar: N treasure points shown`. **Can you dig the new tier's treasures right away, with no landing?**
- [ ] **The Adamantite chests.** The spoiler lists "Gronoa - Rugged Mountain Path - Adamantite Chest" and the two Oblivion Palace chests at 80 and 89 shards. Open the Rugged Mountain Path's: **the pop-up shows the Archipelago item, not Adamantite, and the check goes out.**
- [ ] **Five new bosses.** For each one you reach: **does the fight start, does the win send both the boss and its Crystal Fragment, and does the pop-up show the item? After the win, does the door work as a door?** The spoiler names them "Cave of Waters: Wave Lopros", "Water Shrine: Alluvion", "Zoldaad Castle: Emperor of Zoldaad", "Arcane Library: Byblos" and "Crystal Tower: Dante".
  - Wave Lopros: the door into the Cave of Waters' back chamber.
  - Alluvion: a door in the Water Shrine, where the story fought her.
  - The Emperor: the throne room's door in Zoldaad Castle (logic asks for the Throne Room Key).
  - Byblos: the Arcane Library's bookshelf, which should now be there to interact with.
  - Dante: the Crystal Tower's door before Behemoth's floor.
- [ ] **Two bosses on a map that has one already (Stage B.2a).** "Mobliz Shipyard: Guardian" starts at the ground floor's zone where the story fought him (Adrastea's zones still start her). "Sanctissimus Shrine: Lasswell" is his pawn, now shown on the map: talk to him. **Does each fight start, and does each win send its own boss and fragment (not the other boss's)?** In the story Lasswell's duel is Rain alone; here the whole party fights.
- [ ] **Location names.** The spoiler has "Mysidia - Magiapolis - Potion Factory Chest" (was North Hall SW Corner: is that the Potion Factory's chest?) and four "Dirnado - Dilmagia Shipyard - ..." locations.
- [ ] **Elfdrit and the Forest Path's Tellus.** You said they still trigger badly. Next time, say where you walked and what happened, and send the `story boss:` lines from that visit (they say whether the zone was turned on).
- [ ] **The boss pawn probe, third try: a pawn of our own (`ffrap_bosspawn spawn`).** Save first: this may crash the game. In a dungeon with no NPC near (Gronoa Shrine, where Elfdrit is, is ideal), face open ground and type `ffrap_bosspawn spawn 380`. **Does Elfdrit appear in front of you, and is he still there a few seconds later?** If nothing shows or the game crashes, try `ffrap_bosspawn spawn 380 BP_MapUnit_NPC_Fixation` after reloading. Then try a town too. Send screenshots and the `boss pawn:` lines (the line "2 s later" says whether the pawn stayed).
- [ ] **Late boss rules (from v0.33.0).** When logic puts a tier C or D boss in reach (cave masters, the Sanctissimus fights, Intangir, the Rogue Magitek Weapon, Sephiroth, and now Dante), could you win with what you had? Note any that felt out of reach.
- [ ] **The laptop's timings.** On the laptop, play a few minutes on the field and in Dragon's Maw, and send the `perf:` lines.
