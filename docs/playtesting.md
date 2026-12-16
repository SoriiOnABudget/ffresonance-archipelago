# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `7886577e`, apworld build `73906f07`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. `Assets` hasn't changed since round 211. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

One seed covers everything below, on the builds above. Set `mixed_skill_chaos: true`, `shuffle_mastery_ranks: chaos`, `mastery_rank_checks: any_character`, `starting_continent: gronoa` and `start_with_airship: false`.

### Round 212: mixed chaos (idea 28)

Characters and Visions share one pool of skills. The first check needs no new seed. It settles whether a character can learn a passive, which so far is only known from the game's code.

- [ ] Load any save and type `ffrap_skills give 1001 1292` in the console, which teaches Rain Haste Opener. Start a battle: Rain has Haste from the start. `ffrap_skills take 1001 1292` removes it, and the next battle starts without Haste. If you save in between, the skill stays in that save until you take it off.
- [ ] The log shows the builds above, and the new seed connects with no errors.
- [ ] A character who receives a Vision's active ("Rain: Blade Dance") has it in the battle menu, and it works.
- [ ] A character who receives a passive ("Rain: HP +20%") has its effect with no AP spent. Say whether a menu lists it.
- [ ] A Vision with a party member's skill: the skill shows in the Vision's battle command and works.
- [ ] A Vision whose level has a passive where the game has an active, or the other way: its Awakening Level tab looks right, and the skills work.
- [ ] A signature move on another Vision (Cloud's Braver on Amelia, for example) works in battle.
- [ ] A party member's skill or an awakening skill on a Mastery Rank: the Mastery Bonuses list names it, and it can be equipped and used.
- [ ] Save, close the game and load again: the learned skills and passives are still there, once each.
- [ ] Universal Tracker opens the seed and its logic looks as before.

### Round 206: Mastery Ranks shuffled (idea 28)

Everything else passed (2026-12-15). This is left.

- [ ] With `mastery_rank_checks: any_character`: the checks and items have no member's name, a rank's check goes out once, and an item's skill works for everyone who wears the Vision.

### Round 204: logic that counts only continents you can reach (idea 28)

The star checks passed (2026-12-15). The two logic fixes are left. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

- [ ] Starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
