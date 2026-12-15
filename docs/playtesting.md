# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `7244e689`, apworld build `663f4af4`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 204: every star, and logic that counts only continents you can reach (idea 28)

Three star problems from round 203 are fixed. Only the first star of a row was being drawn, so Camille's second blue star never showed. The cards in the Vision lists were skipped, so they kept the game's gold stars. The line above a Vision's starting skills had lost its first star. Every row now has three stars, and a star with nothing to show is gray.

Two logic fixes need a new seed. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change. The old seed still works for the star checks, but the client will warn about the build.

- [ ] The log shows mod build `7244e689` and apworld build `663f4af4`, and no `star row not drawn` line.
- [ ] A Vision with two items in and no awakenings (Camille in your last seed) has two small blue stars and no gold one, both in her details and at the moogle.
- [ ] The same stars show on the cards in the Equipment Vision list and the moogle's list. Scroll both lists: the stars stay with their Visions.
- [ ] In the Awakening Level tab, the line above the starting skills has three gray stars. The line for level 1 marks only the first star, level 2 the first two, and level 3 all three.
- [ ] As the moogle's list opens, each card shows the Magicite for the Vision's next awakening: a Shard for a Vision with no gold star, even with items in. The log's `the moogle's screen opened` line ends with `prices read again`.
- [ ] Menus with many Visions still feel smooth.
- [ ] New seed, starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
