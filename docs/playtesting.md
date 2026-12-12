# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `ed2ba987`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua`, `main.lua` and `deathlink.lua` changed). The apworld is the same as round 182's, so keep the seed. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 183: Retry switched off, the HP loss pinned, and the Dirnado start's battles (mod build `ed2ba987`, apworld build `c422c9ff`)

- [ ] The log shows mod build `ed2ba987`.

**Retry.** Its row now also gets a Type the menu has no action for, so picking it should do nothing.

- [ ] Run `ffrap_deathlink mode death`, then `ffrap_deathlink test` in a battle. On the game over screen, Retry is greyed out. Pick it with the mouse, and with the keys or pad: nothing happens, and Load and Return to Title still work. The log shows `Retry greyed out and switched off (ItemId -1 -> 99999, Type 2 -> 0)`.
- [ ] After Load, the log shows `Retry given back (ItemId 99999 -> -1, Type 0 -> 2)`. Lose a battle on your own: Retry is there and works.

**HP loss.** After Knockdown hits, the mod now writes each member's new HP into their field HP too, on the guess that the battle restores HP from there at each member's turn.

- [ ] `ffrap_deathlink mode hp 30`, then the test in a battle with the party at full HP. The log shows `Knockdown hit <name>: HP <before> -> <after>; field HP <was> -> <after>` for each member. Keep fighting for a few turns (Defend is fine): does the HP stay down this time? If it comes back, the log shows `<name>'s HP rose again after the hit`; send the log either way.
- [ ] Win that battle and open the menu: the HP there is the HP the party ended the battle with.
- [ ] `ffrap_deathlink mode hp 90` with the party low, so the hit knocks everyone out: the battle ends on "The party has fallen" as in round 182, and the log has no `Knockdown hit` line for a member knocked out.

**Dirnado start.** On a new game at the foot of Dirnado, no battle comes until a map change. `ffrap_encounters` now lists the encounter boxes holding the player, and those the game has marked as holding the player.

- [ ] Start a new game of a seed that starts at Dirnado (or any new game that has no battles). Before entering any town or cave, run `ffrap_encounters`. The log line ends with `N encounter boxes, marked as the player's [...], holding the player [...]`. Say whether you are on a chocobo.
- [ ] Walk around for a bit. If no battle comes, run `ffrap_encounters overlap`, then walk again: does a battle come now? Run `ffrap_encounters` once more and send the log.
- [ ] Then enter a town and leave it, and run `ffrap_encounters` once more on the world map, for comparison.
