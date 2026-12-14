# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `530f407b`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua` and `main.lua` changed). The apworld is the same as round 182's, so keep the seed. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 186: Knockdown on the enemy's own turn (mod build `530f407b`, apworld build `c422c9ff`)

- [ ] The log shows mod build `530f407b`.

**HP loss on the enemy's own turn.** On its turn an enemy picks its skill with `SetSkill` and then its targets. `ffrap_dlprobe swap <skill>` changes that pick once, on the next enemy's turn, so the battle runs the skill as that enemy's own action instead of one the mod forces in. Knockdown hits for 20% here, its own value.

- [ ] In a battle with the party at full HP, run `ffrap_dlprobe swap 571040`. Defend until an enemy acts. Does that enemy cast Knockdown, and on whom? The log shows `swap: <AI>'s skill <id> -> 571040` and `swap: targets picked for skill 571040`.
- [ ] Keep fighting until every member has had a turn (Defend is fine). Does the damage stay this time? Run `ffrap_dlprobe party` and send the log.
- [ ] If no `swap:` line shows up, send the log anyway: it lists each `SetSkill` call the enemies made while the swap was armed.
- [ ] If Knockdown worked, try Missile the same way in a new battle: `ffrap_dlprobe swap 500740`.

**Dirnado start.** The region, the arrival and the rate boxes read the same before and after the map change.

- [ ] On an Olderion start (or any start that isn't Dirnado), do battles come before your first map change?
