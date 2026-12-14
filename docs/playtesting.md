# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `9e4d18d6`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua` changed). The apworld is the same as round 182's, so keep the seed. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 185: the Dirnado start's regions and rate boxes (mod build `9e4d18d6`, apworld build `c422c9ff`)

- [ ] The log shows mod build `9e4d18d6`.

**Dirnado start.** Round 184 read the same encounter settings before and after the map change. `ffrap_encounters` now also lists the rate boxes and world map regions holding the player, and the map and point the player last arrived by.

- [ ] New game at the foot of Dirnado. Before entering any town, walk a little and run `ffrap_encounters`.
- [ ] Enter Dirnado and leave it, walk until a battle comes, and run `ffrap_encounters` again. Send the log.
- [ ] If you have a seed that starts somewhere else (Lanzelt or Olderion), run `ffrap_encounters` right after that new game too, for comparison.
