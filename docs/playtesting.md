# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `7b3ca2f5`, apworld build `793c1113`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 203: the stars show what's awakened and what's received (idea 28)

The same Vision could show different stars in different menus, because the game counted a received awakening as a star everywhere except at the moogle. Now every row of stars shows both things in every menu. A gold star is an awakening done at the moogle, and a small blue star in the middle means that awakening's item has arrived. One star can have both. In a Vision's skill list, the line above each level has only that level's stars: one for level 1, two for level 2. The line above the unawakened skills has none.

Install: copy `Scripts` and `Assets` (the blue star is a new image). The apworld didn't change, and the round 201 seed still works.

- [ ] The log shows mod build `7b3ca2f5`, and no `awakening: no blue stars` or `star row not drawn` line.
- [ ] Amelia shows the same stars in the moogle's list, the moogle's detail screen, the Equipment Vision list and the Vision's detail window.
- [ ] A Vision with an item and no awakening has a gray star with a blue star in it. One awakened with no item has a plain gold star. One with both has a gold star with a blue star in it.
- [ ] The Awakening Level tab: each level's line has that many stars, with the same marks. Open one Vision's details, then another's: the second shows its own.
- [ ] Scroll the moogle's Vision list: the stars follow their Visions. They can change a moment (about 0.1 s) after a card appears.
- [ ] Awaken a Vision at the moogle: the star's animation plays as before, then the star stays gold.
- [ ] Load a save that is not the seed's: only the game's own stars, with no blue ones.
