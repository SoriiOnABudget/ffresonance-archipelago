# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `4444f742`, apworld build `d8d364ab`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 206: Mastery Ranks shuffled (idea 28)

A Vision's Mastery Rank skills (ranks 1, 3, 5, 7 and 9) are checks and items now, off by default. The check needs the rank. The skill needs only its item.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change.

Use these options: `shuffle_mastery_ranks: vanilla`, `mastery_rank_checks: each_character`, and leave `mastery_rank_cutoff` at 7. `ffrap_mastery point <vision> <unit> <MRP>` speeds it up: it writes a member's MRP for a Vision you own, and the check goes out within a few seconds. Ranks 1, 3, 5 and 7 take 10, 95, 395 and 1195 MRP with most Visions. `/send` in the server's console gives you an item early. Below, A and B are two of your members, and the Vision is any one you have.

- [ ] The log shows mod build `4444f742` and apworld build `d8d364ab`.
- [ ] Put the Vision on A and win a battle. The Mastery Rank 1 check goes out with A's name on it, such as "Camille Mastery Rank 1 (Rain)", and A gets no rank skill.
- [ ] Get A's item for one of that Vision's ranks (`/send <you> Camille: Mastery Rank 5 (Rain)`). A can use the skill right away, whatever A's rank is. The Vision's Mastery Bonuses list shows it at MR 0.
- [ ] Move the Vision to B. B doesn't have the skill, in the menus or in battle, and the log says `mastery: a Vision changed hands`. Move it back, and A has it again.
- [ ] Give B enough MRP for rank 3 with `ffrap_mastery point`. B's own rank 1 and rank 3 checks go out, and A's rank 3 check doesn't.
- [ ] Rank 9 is past the cutoff, so it still gives its skill and the Master Skill. Give A 4195 MRP (5245 is enough for any Vision), win a battle, and equip the Spirit. With the Vision off everyone, A still has the rank skills A's items gave. Say what A gets if B wears the Vision at the same time. It should be B's skills.
- [ ] Universal Tracker: A's rank 1 checks are in logic for each Vision you have. Rank 3 needs a second continent you can reach.
- [ ] Load a save that isn't the seed's. Its Visions have their rank skills at the usual ranks.
- [ ] A second, short seed with `mastery_rank_checks: any_character`: the checks and items have no member's name, a rank's check goes out once, and an item's skill works for everyone who wears the Vision.

### Round 204: logic that counts only continents you can reach (idea 28)

The star checks passed (2026-12-15). The two logic fixes wait for a later run, on a new seed. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change.

- [ ] New seed, starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
