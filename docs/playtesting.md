# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.64.6` (`a93b27f8`), world `0.33.6` (`d9227981`), round 164. The last release is v0.33.5 (tag `0.33.5`, from 10706df). Copy `Scripts` and the apworld, and generate a new seed (rounds 162 to 164 change the logic, the options and two location names).

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with `include_chamber_of_arms` on (story bosses, cave masters, optional bosses, and espers are always included now, with no `include_espers` or `include_quest_bosses` options). Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from rounds 147 to 164

- [ ] **First: the builds (round 164).** The log shows mod `0.64.6 (build a93b27f8)`, and the client shows apworld build `d9227981`.
- [ ] **The Seed tab's Quality of life section (round 164).** At the bottom of the Archipelago page's Seed tab: **does it list fast travel from dungeons, the Oblivion Palace safes and the scene skip?** Turn **AP: Instant scene skip** off on the Settings tab and back to the Seed tab: **does the scene skip line say hold to skip?**
- [ ] **Shop prices from the yaml (round 163).** With `shopsanity: true` and the default range (`shop_price_min: 500`, `shop_price_max: 10000`): **does every Archipelago slot cost between 500 and 10,000 gil, different from slot to slot, and is that what the purchase takes?** Once bought, the slot sells its own item at the game's price again.
- [ ] **Shops that do not restock (round 163).** In a seed with `restock_shop: false`: buy a slot's Archipelago item, leave the shop and open it again. **Is the slot gone (no vanilla item back), with the shop's other slots as they were?** Then check that the tracker counts a resistance accessory (Insulated Gloves and the like) for bosses only once you have received it.
- [ ] **Late power taper (round 163).** On Normal past party level 40, the `scale:` line's `attack` and `power` now go down past counted level 30: at party level 47 about 95% and 99%. **Do plain hits in the Crystal Tower (the Chameleons) and Behemoth's Flame Blast and Meteor still one-shot the party?** Do field fights past 40 still feel like a fight?
- [ ] **Two names (round 163).** "Grandshelt Castle - Lower East Wing Corridor Chest" and "World Map Radar Treasure - Grandshelt - Plateau South of Earth Shrine": **do the names match where they are?**
- [ ] **Behemoth in logic (round 162).** In a new seed, **does the tracker keep "Crystal Tower: Behemoth" and the tower's third section out of logic until you hold four continents, four party members and a group heal or a revive?** If you reach him in logic, **can a party at that point beat him?**
- [ ] **The game slowing to a crawl (round 161, idea 66).** Play a long session as before. The `perf: the last 120 s` lines now give the Lua heap, and each loop's line says `one each N ms`. At normal speed the fast tick reads about 117 ms.
  - If the game slows down again: **note the time, and say whether it stays slow after the battle or on the world map.** Send the whole `UE4SS.log`.
  - Then save, quit the game and start it again. **Is it back to normal speed?**
  - Next session, play the same stretch with `ffrap_set fastskip off`. **Does it slow down the same way?** This tells us whether the instant skip has a part in it.
- [ ] **The instant scene skip, the rest (round 160, idea 65).** One tap skips a scene (passed in round 161). In the seed's save, with **AP: Instant scene skip** on (the default):
  - In a part that may not be skipped (a choice on screen, or the fade at the start), **does a tap still do nothing?**
  - If a scene's pause screen offers a skip (it may come up with Escape, or on its own when the game is paused), **does one tap of 1 skip from there too?**
  - Turn **AP: Instant scene skip** off on the Archipelago page. **Is the hold back as the game has it?**
  - On a save of your own (not the seed's), **is the hold as the game has it?**
  - If a tap does not skip: during the scene, open the console and run `ffrap_fastskip`, then send the `fastskip:` lines.
- [ ] **Archwitch Fina (round 158 part two).** On the Battlefield in Fina's Psyche (map 10042), at the user's mark. **Does her sprite stand there, does walking up to it start her fight, and does winning send "Fina's Psyche: Archwitch Fina" and give a Crystal Fragment?** After the win her sprite goes, and walking there again does nothing. Log: `story boss 9037: spot started SubEv_C02_SymbolEnemy_Encount`.
- [ ] **Random battles in Fina's Psyche (round 158 part two).**
  - On the Battlefield (10042 or 10044) with random battles on: **do you get random battles there already?** If not, run `ffrap_encounters` there and send the `encounters:` line.
  - In the forest or the camp (3210 to 3212): run `ffrap_encounters`, then `ffrap_encounters add`, and walk around for a minute. **Do battles start, with the Psyche's enemies? Does the game stay up?** If none start, the game may read the map row only as the map loads: leave the map, come back, and run `ffrap_encounters add` again (the row stays on until the game restarts; the pile does not). Send every `encounters:` line. If it crashes, send `ap_trace.txt` and the crash folder: the last `encounters:` line says which step it was.
- [ ] **Scaling, each strength up one (round 159).** On mod 0.64.6, with enemy and boss strength on Normal (the default). Normal is v0.33.5's Expert. The `scale:` line at party level 12 with 3 in the party should read `enemies centre 12 (101%), 11 to 15, HP 102%, attack 102%; bosses centre 13 (109%), HP 99%, power 96%`.
  - Early on (Grandshelt's ruins, the first bosses): **do field fights take a few hits, with weaknesses worth using? Do bosses fight back?**
  - Past party level 40: **are bosses still not spongy, with the HP taper?** At 40 the line should show enemy HP about 82% and boss HP about 107% (4 in the party).
  - Try Casual (v0.33.5's Normal) and the new Expert for a while: **is each a clear step from Normal? Would two strengths be enough (idea 64)?**

- [ ] **Bosses, priority toggles, and `shuffle_summons` (round 155-156).** In the Launcher/template YAML, `include_espers` and `include_quest_bosses` are gone, `final_boss_fragments` goes up to 72, `priority_espers` sits under **Locations** (on by default), and `shuffle_summons` sits under **Items** (on by default).
  - With `shuffle_summons: true`, the welcome window lists `summons` under **Shuffled**, Carbuncle's quest is a location, and beating an esper closes the "You can now summon" popup while summons arrive as AP items.
  - On a seed with `shuffle_summons: false`, the welcome window lists `summons` under **In their usual places**, espers are still boss checks with fragments, and beating an esper or finishing Carbuncle/Nichol's Duty gives its vanilla summon and shows the "You can now summon" popup.
- [ ] **The Chamber of Arms' windows (round 155).** After an arms fight that is a location, the "regained its strength" window now reads `{Item1}` directly inside the sequence to show the Archipelago item ("You found ..."), and the "If the ancient armament was equipped" note after it closes automatically. No Potion goes into the bag, and no duplicate popup appears after the scene. **Does the first window show the item, does the second one not show, and does the scene end normally?** Log: `arms pop-up for boss:<group>: text set` and `summon pop-up for the arms note closed after ...`.
- [ ] **Boss sprites on the fast tick (round 157).** On v0.33.4 (mod build `0b44554f`).
  - Walk onto the Zoldaad Castle balcony (map 5100). **Does Lazarov's sprite show about 1 s after the field is up (it took about 4.5 s)?** Same for Leviathan in Lake Dorr.
  - Walk straight at Lazarov. **Does the fight start as you reach him, not after you walk through him?**
  - **In his battle, is the white-coated Lazarov gone from the balcony wall behind it?** Same for Wave Lopros (Cave of Waters). Log: `story boss: 1 sprites taken down while the field is away`.
  - Open and close the main menu next to a boss sprite. **Is the sprite back within about half a second, with no white square?**
- [ ] **The Arena from rank 3 on (round 147).** Arena units now take the lower of two HP curves. Set the scaling to normal/normal. **Can a party at the scaling's level win rank 3 and rank 4 fights with good play? Are ranks 1 and 2 no harder than before?**
