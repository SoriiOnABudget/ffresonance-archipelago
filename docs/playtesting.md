# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `d29bddc0`, apworld build `c3ffc909`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts`. The apworld changed only in the option text (build `c3ffc909`), so a seed made with `c422c9ff` still works. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 191: music shuffle, new music on each area (idea 9)

Builds: mod build `e2780985`, apworld build `86efb454`.

Install: copy `Scripts` and the apworld. Generate a new seed with `music_shuffle: every_area` (the option is now a choice: `off`, `per_track` or `every_area`; `true` still means `per_track`). Send the `[FFRAP]` lines of `UE4SS.log`; the shuffle's lines start with `music:`.

- [ ] The log shows `version 1.1.0 (build e2780985)`, `music: mode every_area` and `music: shuffle on, seed <n>`.
- [ ] Walk between two areas a few times (a town and the world map). Each time you come in, the log says `music: area <id> entered: new roll <n>`. Does the music change each time?
- [ ] Battles: do they get a new theme after you change areas?
- [ ] Is the stutter gone? Round 190 had a short hitch every 5 s (`perf: a tick took ... music ...`). Now a pass should only run when you enter an area.
- [ ] Load a save of your own (not the seed's): the log says `put back`, and the music is the game's own after the next map change.
- [ ] Optional: a `per_track` seed still keeps one swap for the whole game.

**Dirnado start** is a known issue for now (idea 72): save, then load that save, and battles come.
