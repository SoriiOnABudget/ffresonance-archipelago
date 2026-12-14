# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.1` (mod build `607e19a5`, apworld build `bb272613`), on the game as updated on 2026-12-10. The last release is v1.1.0 (tester pre-release, tag `1.1.0`, from 99a58a7, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 190: skills in the Level Up window, finer level logic, and two probes (idea 28)

Install `Scripts` and the apworld, and generate a new seed with `shuffle_party_skills: vanilla` (the location names changed, so an old seed's checks won't match). Skill locations are now just "Rain Level 3". Levels up to 10 are in logic from the start; each ten levels after that needs one more continent.

- [ ] The log shows `version 1.1.1 (build 607e19a5)`, and the client shows apworld build `bb272613`.
- [ ] After a battle with a level up, the Level Up window's skill list shows the skills you've received for that member, each at its level, along with their Limit Bursts. Skills you haven't received aren't in it.
- [ ] A skill received before the member reaches its level: when they reach it, the Level Up window may mark it New. Check the Abilities menu: it's listed once, not twice.

**Probe 1, the battle menu after a skill goes away.** The mod takes a skill off a member when it's one of theirs you haven't received. I want to know whether the battle menu copes when that skill was the last one the member used. Use a save you don't mind losing.

1. On your seed's save, on the field, open the console and give Rain Cure: `ffrap_skills give 1001 210010`. Cure isn't one of Rain's own skills, so the mod leaves it on him until you take it off.
2. Get into a battle. Have Rain cast Cure, and make it the last thing he does in that battle.
3. After the battle, on the field, take it off: `ffrap_skills take 1001 210010`. The log shows Rain's lists after it.
4. Start another battle. On Rain's turn, open his command menu, then his skill list. Pick something and use it.

- [ ] Does Rain's menu open where it should, and can he act? Send the `skills:` lines and say where the cursor was.

**Probe 2, one member using another's skill (for chaos mode).** About half the skills are tied to their member in the game's data (Fina's Pray, Rain's Tackle). Chaos mode can only move those if another member can use them. Save first: a battle may hang or crash. `ffrap_skills give <member> <skill>` gives one, and `ffrap_skills take <member> <skill>` takes it off again (the mod leaves another member's skill alone). Members: Rain 1001, Lasswell 1002, Fina 1003, Lid 1004, Nichol 1005, Archwitch Fina 1006, Jake 1007, Sakura 1008. The member before the skill gets it, so swap in whoever is in your party:

| Give | Command | What it tests |
|---|---|---|
| Rain's Tackle to Fina | `ffrap_skills give 1003 401080` | a small physical skill |
| Rain's Banishing Raid to Nichol | `ffrap_skills give 1005 401050` | a big animated one |
| Fina's Pray to Rain | `ffrap_skills give 1001 403090` | a support skill |
| Lid's Mechabo Kick to Jake | `ffrap_skills give 1007 404080` | Lid's mech, which others don't have |
| Sakura's Stygian Scythe to Lasswell | `ffrap_skills give 1002 407070` | a magic attack |

- [ ] For each one you try: does it show in the battle menu, does its animation play, does it do its job (damage, buff), and does the battle go on afterward? A short note per skill is plenty. If one hangs or crashes, send the log and `ap_trace.txt`.
