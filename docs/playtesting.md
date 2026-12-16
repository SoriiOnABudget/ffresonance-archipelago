# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `10f3e2fb`, apworld build `d8d364ab`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 210: each member's own skills in the abilities menu (idea 28)

With `mastery_rank_checks: each_character`, the abilities menu now lists the Mastery Rank skills of the member it's open on, and only theirs. A skill stays in the list when nobody wears its Vision.

Install: copy `Scripts` from the repo. The apworld and `Assets` didn't change, so your seed still works.

Abilities equipped with the old build stay equipped, even on a member who never got them. Take those off by hand first.

- [ ] The log shows mod build `10f3e2fb`. It has a "mastery: the ability menu is on ..." line each time the menu opens or goes to another member.
- [ ] Open the abilities menu for a member with a Mastery Rank skill from an item. The skill is in their list. Nobody else has it, unless they got their own.
- [ ] Switch between members in the menu. Each list is right, and changes within a moment.
- [ ] Take the skill's Vision off everyone. The skill is still in that member's list.
- [ ] Equip the skill with no one wearing its Vision, close the menu and start a battle. The member can use it.
- [ ] Give the Vision to another member. The first member keeps the equipped skill, and the new wearer gets only their own.
- [ ] The menu opens and scrolls as smoothly as before.

### Round 206: Mastery Ranks shuffled (idea 28)

Everything else passed (2026-12-15). This is left.

- [ ] A second, short seed with `mastery_rank_checks: any_character`: the checks and items have no member's name, a rank's check goes out once, and an item's skill works for everyone who wears the Vision.

### Round 204: logic that counts only continents you can reach (idea 28)

The star checks passed (2026-12-15). The two logic fixes wait for a later run, on a new seed. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change.

- [ ] New seed, starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
