# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `51e16bdd`, apworld build `793c1113`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 202: an awakening's item works without the stars (idea 28)

In round 201 Amelia's Progressive awakening showed her level 1 skills, but locked until the moogle gave her a star. Now the item alone makes them usable. While the moogle's awakening screen is open, the game's star rules come back so an awakening still gives one star; they're switched off again when you leave.

Install: copy `Scripts` and the apworld from `dist`. The round 201 seed still works (the yaml did not change).

- [ ] The log shows mod build `51e16bdd` and apworld build `793c1113`, then `awakening: N slots written (the seed's)` soon after the save loads.
- [ ] Amelia (item, no stars): her level 1 skills have no lock in the Awakening Level tab, and they work in battle.
- [ ] Open the moogle's awakening screen: the log has `awakening: the moogle's screen opened`. Leave it: `... closed`. Amelia's level 1 is unlocked again after.
- [ ] At the moogle, awaken a Vision whose next item has already arrived: one star, one check (`check awaken:<vision>:<level>`), and the moogle offers the next awakening.
- [ ] Awaken a Vision whose item hasn't arrived: one star, and its row still shows only the stand-in.
- [ ] Equip a Vision with a received level and fight: a dealt active from that level works.
- [ ] Load a save that is not the seed's: the log has `slots written (the game's)`, and the Visions show their base game skills, unawakened ones included, with levels above the stars locked.
