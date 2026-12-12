# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `d420aa21`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua`, `main.lua` and `deathlink.lua` changed). The apworld is the same as round 182's, so keep the seed. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 184: a cast whose damage stays, and the Dirnado start's encounter state (mod build `d420aa21`, apworld build `c422c9ff`)

- [ ] The log shows mod build `d420aa21`.

**HP loss.** The battle keeps the party's HP in a copy of its own, and Knockdown cast the way the mod casts it only changes what's shown. The field HP write is gone (a Retry started at the written HP). These tests use the probe command, so they need no seed settings. Use one fresh battle per test, with the party at full HP. After each, keep fighting until every member has had a turn (Defend is fine), and say whether the damage stayed. Knockdown hits for 20% here, its own value.

- [ ] Missile, the same way the mod casts: `ffrap_dlprobe call eai1 ActivateSkill 500740 unit1, true true`. It hits the first member for 30% of max HP. Does that damage stay, or come back too?
- [ ] Knockdown, not at the head of the order: `ffrap_dlprobe call eai1 ActivateSkill 571040 unit1,unit2 true false`.
- [ ] Knockdown, no order change: `ffrap_dlprobe call eai1 ActivateSkill 571040 unit1,unit2 false false`. Say when it lands (at once, or on that enemy's turn).
- [ ] Knockdown as a counter: `ffrap_dlprobe call eai1 SetCounterSkillId 571040,`, then attack the first enemy. Does it counter with Knockdown, and does that damage stay?
- [ ] If the party has more than two members, use `unit1,unit2,unit3` and so on.

**Dirnado start.** The encounter boxes were fine in round 183, so `ffrap_encounters` now also reads each walker's encounter threshold and ratio, the map's last encounter spot, and the encounter sensor.

- [ ] New game at the foot of Dirnado. Before entering any town, walk a little and run `ffrap_encounters`.
- [ ] Enter Dirnado and leave it, walk a little, and run `ffrap_encounters` again. Send the log.
