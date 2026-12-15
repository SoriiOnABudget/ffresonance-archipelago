# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `19353ae2`, apworld build `663f4af4`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 205: the Mastery Rank probe (idea 28)

One test command, `ffrap_mastery`, to learn how the game treats the skills a Vision gives for MRP. Nothing changes until you type it.

Install: copy `Scripts` only. Any save with Camille works, and no new seed is needed. **The commands write MRP into the loaded save, and the game autosaves, so use a save you don't mind changing.** Type `ffrap_mastery reset` at the end to put the game's rows back (restarting the game does it too). The MRP stays.

The commands use Camille (`13033`) and Rain (`1001`). For another member: Lasswell `1002`, Fina `1003`, Lid `1004`, Nichol `1005`, Archwitch Fina `1006`, Jake `1007`, Sakura `1008`. Camille's rank skills: 1 Restore MP when Taking Damage, 3 Preemptive Strike, 5 Blade Dance (the one that shows in battle), 7 Essence of Mundanity, 9 Hit and Run and the Master Skill, Spirit of Camille.

- [ ] The log shows mod build `19353ae2`. `ffrap_mastery 13033` logs your members' MRP and ten rows for Camille.
- [ ] Put Camille on Rain and type `ffrap_mastery point 13033 1001 394`. Camille shows rank 4 on Rain. Win a battle: she reaches rank 5 and Rain has Blade Dance.
- [ ] Type `ffrap_mastery skill 13033 5 1 -1 none`. Blade Dance is gone from Rain's abilities and from battle, and the rank is still 5. Say whether you had to open a menu or change maps first.
- [ ] Type `ffrap_mastery point 13033 1001 1194`, then `ffrap_mastery skill 13033 7 1 -1 none`, and win a battle. The rank-up to 7 shows with no skill, and nothing breaks.
- [ ] Type `ffrap_mastery skill 13033 0 1 400350 active` and move Camille to a member with no MRP on her. That member has Blade Dance in battle, and still shows rank 0. A screenshot of Camille's mastery list would help.
- [ ] Type `ffrap_mastery reset`, and Rain's rank skills come back when he wears her.
- [ ] Type `ffrap_mastery point 13033 1001 4194` and win a battle. Rain reaches rank 9 and gets Spirit of Camille. Equip it (it costs 100), take Camille off, and say whether Rain still has Blade Dance in battle. Then type `ffrap_skills 1001`.
- [ ] With Spirit of Camille still on and Camille off, type `ffrap_mastery skill 13033 5 1 -1 none`. Say whether Blade Dance goes away.
- [ ] Type `ffrap_mastery reset`, then send the log.

### Round 204: logic that counts only continents you can reach (idea 28)

The star checks passed (2026-12-15). The two logic fixes wait for a later run, on a new seed. A continent's unlock counts toward a boss, or a party skill's level, only once you can get to that continent. Odin's Shadow now needs Lux beaten first, and so does Bahamut, whose trial needs Odin.

Install: copy `Scripts` and the apworld from `dist`, then generate a new seed. `Assets` didn't change.

- [ ] New seed, starting on foot from a continent with no port or bridge (Gronoa, Pharm or Mysidia): with unlocks in but no Airship, the tracker has no tier B or C boss and no party skill past level 10 in logic.
- [ ] The tracker shows World Map: Odin's Shadow only once Lux is in logic too.
