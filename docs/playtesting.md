# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.1` (mod build `c428e6d4`, apworld build `ee87a27a`), on the game as updated on 2026-12-10. The last release is v1.1.0 (tester pre-release, tag `1.1.0`, from 99a58a7, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 189: shuffled party skills (idea 28, vanilla mode)

Install `Scripts` (it has a new file, `skills.lua`) and the apworld. Generate a seed with `shuffle_party_skills: vanilla` and the rest at their defaults (cutoff 40, one item per skill). Fina in the starting party helps: her Cure is a good skill to watch.

- [ ] The log shows `version 1.1.1 (build c428e6d4)`, and the client shows apworld build `ee87a27a`.
- [ ] After the Archipelago new game, each starting member has only their Limit Bursts in the Abilities menu. The log has `skills: taken off (not received yet)` and a `check skill:<unit>:<skill>` line for each skill up to the member's level.
- [ ] A battle with members who have no skills but their Limit Bursts: the command menu works, Attack and Items work, and a Limit Burst works once its gauge is full. Nothing hangs.
- [ ] A skill item received (from the multiworld, or `/send <you> Fina: Cure` on the server) shows in the item feed. The member has it in the Abilities menu and can use it in battle.
- [ ] A level up past a shuffled skill's level: the Level Up screen does not list it, the member does not learn it, and its check goes out.
- [ ] A member received later joins without their shuffled skills (and with any you already received for them), and every skill check up to their level goes out.
- [ ] Save, go back to the title and load: received skills stay, the others stay gone.
- [ ] A plain New Game (not the seed's): characters learn their skills by level as usual, and the Level Up screen lists them.
- [ ] Probe for the battle menu: give a member a skill, use it in a battle so it is their last command, then take it off in the console with `ffrap_skills take <unit> <skill>` (Rain is 1001, Fina 1003; the mod logs each member's lists with `ffrap_skills`). On a seed with skills shuffled, take one you have not received, or the mod gives it back. In the next battle, open that member's command menu. Does it work? Send the `skills:` lines.
- [ ] If you can: a second seed with `party_skill_items: progressive`. The first Progressive Rain Skill teaches Fire, the second Tackle.
- [ ] If Archwitch Fina is in the seed: her Witching Hour item gives both Witching Hour and End Witching Hour.

**Dirnado start** is a known issue for now (idea 72): save, then load that save, and battles come.
