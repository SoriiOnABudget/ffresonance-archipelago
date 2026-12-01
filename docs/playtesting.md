# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: round 138 (v0.34.0 cycle, shopsanity), mod `0.64.1` (`a066d926`), world `0.33.1` (`9efabe96`). Round 137's checks below were made on mod `f6cfc8da`, world `f8df934a`; they hold on the new builds.

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with radar treasures on. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 137

- [x] **Builds.** The log shows `version 0.64.1 (build f6cfc8da)`, and the client shows apworld build `f8df934a`. Copy `Scripts` and the apworld, and generate a new seed: the location names changed.
- [x] **The new names.** The spoiler's names have no continent, such as "Town of Duggle - East-Central Street Chest". World map shinies and radar treasures read "World Map Shiny - Gronoa - North Bluff NW of Gaberada" and "World Map Radar Treasure - Dirnado - ...". Visions have no "(Vision)". **Do any names read wrong or clash?**
- [x] **The welcome window.** On a new start it lists the Arena, the Chamber of Arms, espers and merchant ships as on or off. **Does the text still fit?**
- [ ] **Behemoth (round 137).** In leg 2 the walkway from the Crystal Tower's second section to its third let you through with no fight. It is a boss location now ("Crystal Tower: Behemoth", tier B, with a Crystal Fragment). **Does walking onto the walkway start the fight? After the win, does the walkway take you on, and do the check and fragment go out?** The log line is `story boss: map 3280 group 9051`. A sprite of Behemoth should stand on the walkway.
- [ ] **Battle sprites.** Every boss on the map now uses its battle sprite, as Byblos and Siren did. **Does each look right and stand on the floor?** Byblos is moved 350 towards the camera, out of the shelves. Sprites now come within 8,000 (it was 3,000): **does Ignis show before you reach him?** A boss with no sprite at all logs `sprite: ...` with why.
- [ ] **Adrastea's walk.** The zone's own walk target is cleared too now (`m_MoveTargetPoint`). **Does the fight start where you stand?**
- [ ] **The reward pop-up's font.** A quest reward on a black screen (Victoria Revivified) showed its names in the wrong font. They now take the game's SystemText font when the HUD is not up. **Does it match the "You found:" line?**
- [ ] **Logic.** Ifrit and Shiva ask for the Airship. Mysidia, Ever Blooming asks for Byblos. The Pharm shiny on the small islet ESE of Dragon's Maw asks for both Dragon's Maw bosses: a tester said in round 74 that the airship lands by its north door, so **can the airship reach that islet, or not?**
- [ ] **The Arena's battles (round 137).** With `arena_ranks: 1` or more, each battle of those ranks is a location ("Colosseum: Fledgling Battle 3" and so on) holding its first-time reward. The Colosseum's menu shows a Potion as the first-time reward now. Win a new battle: **does its check go out, and does the reward pop-up show the Archipelago item?** The log has `arena: N first-time rewards give the stand-in` on arrival and `check arena:N` after a win. With `include_espers` on and any ranks, Fledgling Battle 5 gives a Potion in place of the Gaia Hammer, which is in the pool once.
- [ ] **The Chamber of Arms' weapons (round 137).** With `include_chamber_of_arms` on, an awakening gives a Potion in place of its weapon (log: `arms: N awakened weapons give the stand-in`), and the awakened weapons are in the pool. Alpherg (the Greatsword's pedestal, Ragnarok) is a location with `arena_ranks: 1`, Sadalsuud (the Cuirass's) with 2. **Does the win's pop-up show the Archipelago item, and do the check and fragment go out?**
- [ ] **Sanctissimus's steles (round 137).** On arrival the log says `sanctissimus: 4 steles marked read`. **Can you walk straight into Dad Bomb, the Test Rider, Yakhanati and the Arch Gargoyles without reading their steles?**
- [ ] **Victoria's Shrine greyed out.** In leg 2 the first visit was a few seconds, too short to count as walked in (the round 117 rule), so the mod marked it unseen until the next visit. Yet fast travel to it worked. **If a place shows grey but fast travel still goes there, say which, and whether you stood in it for a few seconds.**
- [ ] **No "Learned from the story" line** in the item feed. It is still in the log.
- [ ] **Shops, fourth pass (round 138 part five).** Copy `Scripts` only (mod build `a066d926`; the apworld is the same, `9efabe96`). The current seed is fine.
  - Buy several slots in one visit. **Does each bought line vanish, and the rest stay in order with their names?** The shop now writes its slots only after you close it.
  - **Leave and open the shop again: do the bought lines sell their own items, in their own places?**
  - **Do the slots' Held counts read "-"?**
  - **Is the hover box gone on a slot's line, and still there on the shop's own items?** It is made see-through, so a slot's line should show no box at all.
  - **Are the game's own names left-aligned again** after a line has shown an Archipelago name?
  - The log has `perf:` lines: in part four `patches: shops` took up to half a second now and then. They are split now (`patches: shops, records`, `patches: shops, names`, `fast: shop`): send them.
- [ ] **Late boss rules (from v0.33.0).** When logic puts a tier C or D boss in reach (cave masters, the Sanctissimus fights, Intangir, the Rogue Magitek Weapon, Sephiroth, and now Dante), could you win with what you had? Note any that felt out of reach.
- [ ] **The laptop's timings.** On the laptop, play a few minutes on the field and in Dragon's Maw, and send the `perf:` lines.
