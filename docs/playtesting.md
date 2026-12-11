# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `d8b3391a`, apworld build `03d8d770`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (new `deathlink.lua`, and `main.lua` and `game.lua`) and the apworld (`dist/ff_resonance.apworld` into `custom_worlds`). Generate a new seed with `death_link: true`. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`) and the client's log. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 180: the DeathLink build (mod build `d8b3391a`, apworld build `03d8d770`)

A received DeathLink in a battle: an enemy casts Execution on the party, then the mod picks Defend for the dead member whose menu comes up, and the battle ends on "The party has fallen". Off a battle, it waits for the next battle. `ffrap_deathlink test` stands in for another player's death. For the sending side, a second slot of any game with DeathLink on shows what arrives; without one, the client's log line is enough.

- [ ] The log shows mod build `d8b3391a`, and the client shows apworld build `03d8d770`. With the seed's save loaded, `ffrap_deathlink status` says "DeathLink on".
- [ ] In a battle, after picking at least one Attack or Defend this session: run the test. The log shows `deathlink: from a test: <enemy> casts Execution`, the party falls, then `deathlink: Defend: decided`, and "The party has fallen" comes up. Nothing is sent: the client shows no DeathLink going out.

  ```
  ffrap_deathlink test
  ```

- [ ] Pick Retry. The battle starts again with the party up (the log says "a Retry"), and nothing happens to it.
- [ ] On the field or in a town, run the test. The screen says your party falls in the next battle, and `ffrap_deathlink status` says one waits. Walk into a battle: about 2 s in, Execution, Defend, and "The party has fallen".
- [ ] Start the game again (to lose the last decided command), load the seed's save, walk into a battle, and run the test on the first command menu before picking anything. Say what happens: the log's `deathlink: Defend:` line (expected "no: no command decided in this game yet"), and whether the screen says to pick any command, and whether picking one ends the battle.
- [ ] In a battle, use a Skill or an Item, then run the test. Expected: the log's Defend line says the last command cannot become a Defend, the screen says to pick any command, and picking one ends the battle.
- [ ] Get the whole party knocked out by enemies, on your own. The client log shows "Sending death to your friends" once, and the second slot (if any) dies. Retry and lose again: one more is sent.
- [ ] One member down, and the battle won: nothing is sent.
- [ ] `/deathlink` in the client turns it off (the log shows `deathlink: off`); a wipe then sends nothing. Turn it back on.
