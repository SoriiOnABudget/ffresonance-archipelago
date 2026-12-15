# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `52cc031d`, apworld build `d8d364ab`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 207: the Mastery Bonuses list shows checks and skills (idea 28)

With Mastery Ranks shuffled, a Vision's Mastery Bonuses list has two kinds of new lines.

- Skill lines come first, one for each shuffled rank. A skill you've received looks like the game's own line and is lit. One you haven't has a lock and is dim.
- Check lines sit at their ranks, with the Archipelago logo and what the check holds ("Player2's Hookshot", in the item's color). A check is lit once the rank is reached.

Install: copy `Scripts` from the repo. The apworld and `Assets` didn't change, so your round 206 seed still works.

- [ ] The log shows mod build `52cc031d`, and then `mastery list: hooks registered` once the seed's save has loaded.
- [ ] Opening a Vision's details doesn't freeze the game, as the first build did. If it does, send `Mods/FFRArchipelago/ap_trace.txt` before starting the game again: its last line names the step.
- [ ] Open a Vision's details for the member who wears it, and go to Mastery Bonuses. The lines are there as the window opens, with no flicker and no "AP+0". Please send a screenshot, and the log's `mastery list:` line.
- [ ] The whole list fits in the window. It has 15 lines with the cutoff at 7, and the mod draws it a little smaller to make room.
- [ ] Each check line shows the right item and color. The lines for ranks this member has reached are lit, and the others are dim.
- [ ] Get an item for this member and Vision with `/send`, then open the list again. The skill's line is lit, with its icon and AP cost.
- [ ] Open the same Vision's details for another member. The lines change to that member's own checks and skills. A skill they have on a Vision someone else is wearing shows a blue star.
- [ ] Earn a rank in a battle. The battle result's Mastery Bonuses list shows the same lines, with the new check lit.
- [ ] The moogle's awakening screen and its Mastery Bonuses list still work.
- [ ] The member's AP and the other stats are the same as before (the new lines are worth AP+0).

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
