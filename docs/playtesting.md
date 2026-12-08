# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.64.5` (`44ea9ff5`), world `0.33.5` (`bd759a82`), round 158 part two. The last release is v0.33.4 (mod `0b44554f`, world `05c3d94f`; 2026-12-07, tag `0.33.4`, from 84cf501). Round 158 part two adds a location (Archwitch Fina): copy `Scripts` and the new apworld, and generate a new seed.

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with `include_chamber_of_arms` on (story bosses, cave masters, optional bosses, and espers are always included now, with no `include_espers` or `include_quest_bosses` options). Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from rounds 147 to 158

- [ ] **First: the builds (round 158 part two).** The log shows mod `0.64.5 (build 44ea9ff5)`, and the client shows apworld build `bd759a82`.
- [ ] **Leviathan on a loaded save (round 158 part two).** Save in Lake Dorr, quit to the title, load that save, and walk straight to Leviathan. **Does the battle show the lake, and can you finish it?** Log: `story boss: 1 stage rows set before a map load (on demand)` or `... set tick (on demand)` near the save's load. On a save of your own (not the seed's), the log says `(the game's own)`.
- [ ] **Archwitch Fina (round 158 part two).** On the Battlefield in Fina's Psyche (map 10042), at the user's mark. **Does her sprite stand there, does walking up to it start her fight, and does winning send "Fina's Psyche: Archwitch Fina" and give a Crystal Fragment?** After the win her sprite goes, and walking there again does nothing. Log: `story boss 9037: spot started SubEv_C02_SymbolEnemy_Encount`.
- [ ] **Random battles in Fina's Psyche (round 158 part two).**
  - On the Battlefield (10042 or 10044) with random battles on: **do you get random battles there already?** If not, run `ffrap_encounters` there and send the `encounters:` line.
  - In the forest or the camp (3210 to 3212): run `ffrap_encounters`, then `ffrap_encounters add`, and walk around for a minute. **Do battles start, with the Psyche's enemies? Does the game stay up?** If none start, the game may read the map row only as the map loads: leave the map, come back, and run `ffrap_encounters add` again (the row stays on until the game restarts; the pile does not). Send every `encounters:` line. If it crashes, send `ap_trace.txt` and the crash folder: the last `encounters:` line says which step it was.
- [ ] **Scaling, harder early and less spongy late (round 158).** On mod build `7f1a9d65`, with enemy and boss strength on Normal. The `scale:` line at party level 12 with 3 in the party should read `enemies centre 12 (97%), 11 to 13, HP 90%, attack 90%; bosses centre 12 (101%), HP 90%, power 90%`.
  - Under party level 20: **do field fights take a few more hits now, without being a slog?**
  - Past party level 40: **do enemies and bosses go down faster than on v0.33.4, with their hits still dangerous?** At 40 the line should show enemy HP about 71% and boss HP about 97% (4 in the party).
  - Try Expert for a while: **is it a step harder than the new Normal?**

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
