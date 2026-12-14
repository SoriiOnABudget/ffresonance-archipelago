# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.2` (mod build `f19e2e31`, apworld build `3f837b4a`), on the game as updated on 2026-12-10. The last release is v1.1.1 (tester pre-release, tag `1.1.1`, from 0724e7a, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 196: the music shuffle, merged and cut down (idea 9)

The contributor's music shuffle (PR #2) is merged, and `music.lua` now writes the two fields it found by name, with no probe. Install `Scripts` and the apworld, and generate new seeds (1.1.1 yamls still work).

- [ ] The log shows `version 1.1.2 (build f19e2e31)` and the client's apworld build `3f837b4a`.
- [ ] `music_shuffle: per_track`: `music: shuffle on, seed ...`, then `music: map: N tracks shuffled` (about 56) and `music: battle: N tracks shuffled` (about 29, once the battle table is loaded). No `write failed` lines.
- [ ] per_track: towns and fields play other music than the base game from the second map on, a track plays the same new track wherever it plays, and battles only get battle themes.
- [ ] `music_shuffle: every_area`: `area ... entered: new roll N` on each area, new music going back and forth between two areas, and no stutter on arrival.
- [ ] Load one of your own saves after the seed's save: `music: map: put back ...` and the game's own music. Back on the seed's save, the shuffle comes back.
- [ ] `music_shuffle: off` (or a 1.1.1 yaml): no `music:` lines and the game's own music.
- [ ] On UE4SS v3.0.1 (`python tools/ue4ss_switch.py use <v3 name>`): the per_track checks above. The contributor tested only v4.0.0.
- [ ] With `shuffle_party_skills` on in the same seed: a level-up still sends its skill check and the Level Up window still shows the scouted rewards.
