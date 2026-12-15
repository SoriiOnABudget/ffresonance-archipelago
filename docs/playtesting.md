# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `4df92025`, apworld build `d8d364ab`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 209: each awakening's check in the Awakening Level tab (idea 28)

A Vision's Awakening Level tab now shows what each awakening's check holds, with the Archipelago logo, beside that level's stars. The line is lit once you've awakened the Vision that far, and dim until then.

Install: copy `Scripts` from the repo. The apworld and `Assets` didn't change, so your seed still works if it has `shuffle_vision_awakening` on. This build has round 208's changes too.

- [ ] The log shows mod build `4df92025`, and no "check line not drawn" line.
- [ ] Open a Vision's Awakening Level tab. The one, two and three star rows each have the logo and an item. The row with no stars has none. A screenshot helps.
- [ ] The item sits beside the stars without touching them, and long names shrink to fit.
- [ ] Switch between Visions and scroll the list. Each Vision shows its own checks.
- [ ] Awaken a Vision at the moogle. That level's line lights up there and in the equipment menu.
- [ ] The blue and gold stars are right as before.

### Round 208: bigger locks, the logo in the Level Up window, faster checks (idea 28)

- The locks in the Mastery Bonuses list are twice the size.
- The Level Up window's scouts have the Archipelago logo, as in the Mastery Bonuses list.
- The mod used to look for new Mastery Rank, awakening and skill level checks every 5 seconds. It now looks as soon as the result screen shows one, when you're back on the field, and twice a second while the moogle's awakening screen is open.

Round 209's build has these changes, so there's nothing more to install.

- [ ] The locks in the Mastery Bonuses list are easy to see, and the skill names haven't moved.
- [ ] Level up in a battle with party skills shuffled (your seed needs `shuffle_party_skills`). Each scout has the logo and fits in its row, long names too. A screenshot helps.
- [ ] Reach a Mastery Rank in a battle. The check goes out during the result screen, or within a second of being back on the field.
- [ ] Awaken a Vision at the moogle. The check goes out within a second.
- [ ] The game runs as smoothly as before, on the field and in menus.

### Round 206: Mastery Ranks shuffled (idea 28)

The main checks passed (2026-12-15). These are left. The first two work on the same seed.

- [ ] Universal Tracker: a member's rank 1 checks are in logic for each Vision you have. Rank 3 needs a second continent you can reach.
- [ ] Load a save that isn't the seed's. Its Visions have their rank skills at the usual ranks, and their Mastery Bonuses lists are the game's own.
- [ ] A second, short seed with `mastery_rank_checks: any_character`: the checks and items have no member's name, a rank's check goes out once, and an item's skill works for everyone who wears the Vision.

### Round 204: logic that counts only continents you can reach (idea 28)

The star checks passed (2026-12-15). The two logic fixes wait for a later run, on a new seed. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change.

- [ ] New seed, starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
