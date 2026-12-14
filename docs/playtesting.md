# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `d29bddc0`, apworld build `c3ffc909`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts`. The apworld changed only in the option text (build `c3ffc909`), so a seed made with `c422c9ff` still works. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 189: music shuffle (idea 9)

Builds: mod build `94b12489`, apworld build `1c8c5700` (versions unchanged, 1.1.0).

Install: copy `Scripts` (a new file, `music.lua`) and the apworld. Generate a new seed with `music_shuffle: true`. Send the `[FFRAP]` lines of `UE4SS.log`; the shuffle's lines start with `music:`.

- [ ] The log shows `version 1.1.0 (build 94b12489)` and `music: shuffle on, seed <n>`.
- [ ] Once in game, the log has `music: probe:` lines, then `music: map: ... music fields: ...` and `music: battle: ...`. Send them all, even if the music does not change: they say where the game keeps its music.
- [ ] After `shuffled N music fields`, enter a town and a dungeon you know. Does their music differ from the usual? The log's `music: map <id>: <field> <old> -> <new>` line names what was set for each map.
- [ ] Start a few battles, a boss too. Does the battle music change?
- [ ] Load a save of your own (not the seed's): the log says `put back`, and the music is the game's own after the next map change.
- [ ] Any hitch when the probe runs (once, a moment after loading)? Any crash: send `ap_trace.txt` and the crash folder.

**Dirnado start** is a known issue for now (idea 72): save, then load that save, and battles come.
