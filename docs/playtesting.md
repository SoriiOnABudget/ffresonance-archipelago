# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `b6034d00`, apworld build `ebce8b47`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 211: chaos for Mastery Ranks (idea 28)

`shuffle_mastery_ranks: chaos` deals the skills of every rank up to the cutoff out among the Visions. Every character gets the same deal. A skill can land on any rank, active or passive. Bartz keeps Dual Spellblade, which only works with his own skills.

Install: copy `Scripts` from the repo and the apworld from `dist`, then generate a new seed with `shuffle_mastery_ranks: chaos`. `Assets` didn't change. With `mastery_rank_checks: any_character`, the same seed covers round 206's check too.

- [ ] The log shows mod build `b6034d00` and client build `ebce8b47`.
- [ ] A Vision's Mastery Bonuses list names other Visions' rank skills, dim and with a lock.
- [ ] Receive a rank's item. The skill the list named for that rank lights up, and its wearer can use it in battle.
- [ ] The abilities menu offers that skill too, with its Vision on or off.
- [ ] Try one dealt active and one dealt passive. Both work.
- [ ] Set the cutoff below 9: ranks past it still show the Vision's own skills.
- [ ] Universal Tracker still opens the seed, with the rank checks in logic as before.

### Round 206: Mastery Ranks shuffled (idea 28)

Everything else passed (2026-12-15). This is left.

- [ ] A second, short seed with `mastery_rank_checks: any_character`: the checks and items have no member's name, a rank's check goes out once, and an item's skill works for everyone who wears the Vision.

### Round 204: logic that counts only continents you can reach (idea 28)

The star checks passed (2026-12-15). The two logic fixes wait for a later run, on a new seed. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change.

- [ ] New seed, starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
