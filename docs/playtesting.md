# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `d29bddc0`, apworld build `c3ffc909`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts`. The apworld changed only in the option text (build `c3ffc909`), so a seed made with `c422c9ff` still works. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 190: music shuffle, second try (idea 9)

Builds: mod build `f3a75b16`, apworld build `1c8c5700` (unchanged since round 189, so the round 189 seed still works).

Install: copy `Scripts`. Keep the seed from round 189, or make a new one with `music_shuffle: true`. Send the `[FFRAP]` lines of `UE4SS.log`; the shuffle's lines start with `music:`.

- [ ] The log shows `version 1.1.0 (build f3a75b16)` and `music: shuffle on, seed <n>`.
- [ ] The log has `music: map: 13 tables, row struct MAP_DATA, music fields: ...` with at least one field (round 189 found none), and the same for `battle:`.
- [ ] It says `shuffled N music values`, and `music: probe:` lines show the structs, the sound manager's BGM functions and the first rows' music.
- [ ] Walk into a town, a dungeon and the world map. Is the music different from the usual? The log's `music: playing <id> (map <id>)` lines name what plays each time it changes.
- [ ] Fight a few battles, a boss too. Is the battle music different?
- [ ] Load a save of your own (not the seed's): the log says `put back`, and the music is the game's own after the next map change.
- [ ] Any crash: send `ap_trace.txt` and the crash folder.

**Dirnado start** is a known issue for now (idea 72): save, then load that save, and battles come.
