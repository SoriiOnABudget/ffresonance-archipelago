# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.64.4` (`0b44554f`), world `0.33.4` (`05c3d94f`), round 157. The last release is v0.33.3 (mod `0.64.3` build `5080c185`, apworld `0.33.3` build `e9f9e585`, 2026-12-06, tag `0.33.3`).

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with `include_chamber_of_arms` on (story bosses, cave masters, optional bosses, and espers are always included now, with no `include_espers` or `include_quest_bosses` options). Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from rounds 147 to 157

- [ ] **Builds (round 157).** The log shows `version 0.64.4 (build 0b44554f)`, and the client shows apworld build `05c3d94f` (unchanged: copy only `Scripts`).
- [ ] **Bosses, priority toggles, and `shuffle_summons` (round 155-156).** In the Launcher/template YAML, `include_espers` and `include_quest_bosses` are gone, `final_boss_fragments` goes up to 72, `priority_espers` sits under **Locations** (on by default), and `shuffle_summons` sits under **Items** (on by default).
  - With `shuffle_summons: true`, the welcome window lists `summons` under **Shuffled**, Carbuncle's quest is a location, and beating an esper closes the "You can now summon" popup while summons arrive as AP items.
  - On a seed with `shuffle_summons: false`, the welcome window lists `summons` under **In their usual places**, espers are still boss checks with fragments, and beating an esper or finishing Carbuncle/Nichol's Duty gives its vanilla summon and shows the "You can now summon" popup.
- [ ] **The Chamber of Arms' windows (round 155).** After an arms fight that is a location, the "regained its strength" window now reads `{Item1}` directly inside the sequence to show the Archipelago item ("You found ..."), and the "If the ancient armament was equipped" note after it closes automatically. No Potion goes into the bag, and no duplicate popup appears after the scene. **Does the first window show the item, does the second one not show, and does the scene end normally?** Log: `arms pop-up for boss:<group>: text set` and `summon pop-up for the arms note closed after ...`.
- [ ] **Boss sprites on the fast tick (round 157).** Install only `Scripts`; the round 156 seed is fine.
  - Walk onto the Zoldaad Castle balcony (map 5100). **Does Lazarov's sprite show about 1 s after the field is up (it took about 4.5 s)?** Same for Leviathan in Lake Dorr.
  - Walk straight at Lazarov. **Does the fight start as you reach him, not after you walk through him? Does the win show the item pop-up?** (Round 156's log said `chest pop-up for boss:9029: no chest pop-up on screen` after the win.)
  - **In his battle, is the white-coated Lazarov gone from the balcony wall behind it?** Same for Wave Lopros (Cave of Waters). Log: `story boss: 1 sprites taken down while the field is away`.
  - Open and close the main menu next to a boss sprite. **Is the sprite back within about half a second, with no white square?**
- [ ] **The Arena from rank 3 on (round 147).** Arena units now take the lower of two HP curves. Set the scaling to normal/normal. **Can a party at the scaling's level win rank 3 and rank 4 fights with good play? Are ranks 1 and 2 no harder than before?**
