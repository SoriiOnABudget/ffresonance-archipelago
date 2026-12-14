# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.1` (mod build `6271b384`, apworld build `cba5b5a0`), on the game as updated on 2026-12-10. The last release is v1.1.0 (tester pre-release, tag `1.1.0`, from 99a58a7, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 192: the Level Up colors, instantly (idea 28)

Install `Scripts` only. The apworld is the same as round 191's, so your seeds still work.

- [ ] The log shows `version 1.1.1 (build 6271b384)`, and the client shows apworld build `cba5b5a0`.
- [ ] `level up: hooks registered (...)` shows once in the whole session, even after map loads and battles.
- [ ] After a battle with a level up, the Level Up window's skill rows are colored as soon as the list shows, not one at a time. Leaving the window right away leaves no stutter on the field.
- [ ] Each window logs one `level up: <member>'s list` line and one `level up: N scouted rows, N coloured in N ms` line. Send me the ms numbers: they're how long the colors held the window up.

**Left over from round 191 (the chaos seed):**

- [ ] If you can, try `party_skill_items: progressive` on a chaos seed too. Each "Progressive Rain Skill" teaches the skill dealt to Rain's next slot, which can be anyone's skill.
- [ ] Universal Tracker, if you use it: the skill locations' logic matches what you see.
