# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: round 133 (v0.34.0 cycle, Stage A), mod `0.64.1` (`aa8f6f0b`), world `0.33.1` (`4de507a2`). Last release: v0.33.0, mod `0.64.0` (`ccc8887b`), world `0.33.0` (`f487fd9c`), 2026-11-30 (public).

Install: copy `FFRArchipelago/Scripts` and the apworld (`dist/ff_resonance.apworld` into Archipelago's `custom_worlds`), then generate a new seed with side quests and radar treasures on. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 133

- [x] **Builds.** The log shows `version 0.64.1 (build aa8f6f0b)`, and the client shows apworld build `4de507a2`.
- [ ] **Mechabo quests are locations.** The spoiler log lists "Quest: Arise, Mechabo!", "Quest: Mechabo Evolved" and "Quest: Mechabo Unleashed". Arise should be in logic only with Dirnado open. Evolved also needs Lanzelt, Olderion and Zoldaad. Unleashed also needs Mysidia, Gronoa and the Airship.
- [ ] **Arise, Mechabo!** At the Dwarven Forge, talk to Verun, defeat two Ipooh on Dirnado's world map, and talk to him again. **Does the pop-up show the Archipelago item, not a Magicite Shard? Does the client send the check?** Does the Quests screen's Rewards list name the Archipelago item? Lid still learns Mechabo Tackle later, at Mechabo Evolved's third step.
- [ ] **Mechabo Evolved and Unleashed**, if you get that far: the same pop-up and check at the last step of each (Magicite and Magicite Cryst in the base game).
- [x] **The radar received in flight (probe).** In flight with at least one tier of treasures left, type `ffrap_radar before` in the UE4SS console. Then get a Progressive Radar while still flying (from the multiworld, or in the server window: `/send <your slot> Progressive Radar`). Type `ffrap_radar after`, and try to dig a treasure of the new tier. Then land, fly again, type `ffrap_radar changed`, and dig it again. Send the `radar probe` lines and say which digs worked.
- [ ] **Late boss rules (from v0.33.0).** When logic puts a tier C or D boss in reach (cave masters, the Sanctissimus fights, Intangir, the Rogue Magitek Weapon, Sephiroth), could you win with what you had? Note any that felt out of reach.
- [ ] **The laptop's timings.** On the laptop, play a few minutes on the field and in Dragon's Maw, and send the `perf:` lines.
