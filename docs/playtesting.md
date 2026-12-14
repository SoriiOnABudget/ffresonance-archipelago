# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.1` (mod build `a1e641b6`, apworld build `cba5b5a0`), on the game as updated on 2026-12-10. The last release is v1.1.0 (tester pre-release, tag `1.1.0`, from 99a58a7, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 191: scouted rewards in the Level Up window, and chaos mode (idea 28)

Install `Scripts` and the apworld. Generate two new seeds: one with `shuffle_party_skills: vanilla` and one with `shuffle_party_skills: chaos`. Keep the rest as you like.

- [ ] The log shows `version 1.1.1 (build a1e641b6)`, and the client shows apworld build `cba5b5a0`.

**The Level Up window (either seed).** After a battle with a level up, the window's skill list now shows what each of that member's skill checks holds, in place of the skill's name.

- [ ] Each row reads like the other scouts: another slot's item is "Name's Item", colored by its kind, and one of your own items shows just its name. Rows past the member's new level stay greyed out, and their Limit Bursts look as before.
- [ ] Levels reached in that battle are marked New. A row for a skill past the level cutoff still shows the skill.
- [ ] The log has `level up: hooks registered (...)` once, and a `level up:` line with the number of scouted rows for each window. The colors can come in a moment after the list. Say if that looks bad.
- [ ] After the window, the member hasn't learned any skill you haven't received. Check the Abilities menu.

**Chaos mode (the chaos seed).** Each member's skills are dealt out among the members first. Item names say who learns what: "Sakura: Tackle" teaches Sakura Rain's Tackle. Locations are still "Rain Level 3".

- [ ] Receive a few skill items for skills that started on another member. Each shows on the member named in the item, in the Abilities menu and in battle, and works. The log's `skills: learned` lines name them.
- [ ] A member never shows a skill they haven't received, even one that's another member's own (a member who joins at a high level is a good test).
- [ ] If you can, try `party_skill_items: progressive` on a chaos seed too. Each "Progressive Rain Skill" teaches the skill dealt to Rain's next slot, which can be anyone's skill.
- [ ] Universal Tracker, if you use it: the skill locations' logic matches what you see.
