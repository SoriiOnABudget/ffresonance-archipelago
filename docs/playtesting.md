# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `49cb9d82`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`deathlink.lua`, `game.lua` and `main.lua` changed). The apworld is the same as round 182's, so keep the seed. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 187: hp_loss on the enemy's own turn (mod build `49cb9d82`, apworld build `c422c9ff`)

- [ ] The log shows mod build `49cb9d82`.

**hp_loss.** A received DeathLink in the hp mode now waits for the next enemy's turn and swaps that enemy's own skill for Knockdown at the seed's percent. Use the seed with `death_link_mode: hp_loss` (30% by default), or `ffrap_deathlink mode hp` on any DeathLink seed. `ffrap_deathlink test` sends one from the console.

- [ ] In a battle at full HP, run `ffrap_deathlink test`. The log shows `<AI> uses Knockdown as its action` when an enemy takes its turn. Does each member lose about the seed's percent of max HP, and does it stay for the rest of the battle?
- [ ] Before any enemy acts, Retry should still work: lose the battle on purpose right after `ffrap_deathlink test` if you can (or skip this one). The log should show `sent: The party was wiped out`, then `a Retry before an enemy acted: Knockdown waits for the next battle`.
- [ ] Run `ffrap_deathlink test` on the field. In the next battle, the first enemy to act casts Knockdown.
- [ ] Run `ffrap_deathlink test` in a battle and win it before any enemy acts (a first strike, if you get one). The log shows `the battle ended before an enemy acted: Knockdown waits for the next battle`, and the next battle's first enemy casts it.
- [ ] With members at low HP, a hit that knocks out the whole party ends the battle with Retry greyed out, and nothing is sent.
- [ ] The next battle after a DeathLink's Knockdown has its normal enemy skills (no Knockdown from enemies that don't have it).

**Dirnado start.** Olderion starts get battles at once, so this is Dirnado's alone. Its encounter boxes and table look the same as Olderion's.

- [ ] On a Dirnado start, save, then load that save without moving. Do battles come before any map change?
