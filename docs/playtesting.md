# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `b5c6e8f6`, apworld build `03d8d770`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (new `deathlink.lua`, and `main.lua` and `game.lua`) and the apworld (`dist/ff_resonance.apworld` into `custom_worlds`). Generate a new seed with `death_link: true`. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`) and the client's log. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 180: the DeathLink build (mod build `b5c6e8f6`, apworld build `03d8d770`)

A received DeathLink in a battle: an enemy casts Execution on the party, then the mod picks Defend for the dead member whose menu comes up, and the battle ends on "The party has fallen". That works when the last command picked was an Attack, Defend or Escape. The probe steps look for a way to do the same after a Skill or Item, and before any command was picked. Off a battle, it waits for the next battle. `ffrap_deathlink test` stands in for another player's death. For the sending side, a second slot of any game with DeathLink on shows what arrives; without one, the client's log line is enough.

- [ ] The log shows mod build `b5c6e8f6`, and the client shows apworld build `03d8d770`. With the seed's save loaded, `ffrap_deathlink status` says "DeathLink on".
- [ ] In a battle, with an Attack or Defend as the last command picked: run the test. The log shows `deathlink: from a test: <enemy> casts Execution`, the party falls, then `deathlink: Defend: decided`, and "The party has fallen" comes up. Nothing is sent: the client shows no DeathLink going out.

  ```
  ffrap_deathlink test
  ```

- [ ] Pick Retry. The battle starts again with the party up (the log says "a Retry"), and nothing happens to it.
- [ ] On the field or in a town, run the test. The screen says your party falls in the next battle, and `ffrap_deathlink status` says one waits. Walk into a battle: about 2 s in, Execution, Defend, and "The party has fallen".
- [ ] In a battle, pick a single-target Skill for one member. When the next member's menu comes up, run `values` and send its lines (do older Attack or Defend values show?). Then run the test. Expected for now: the log's Defend line says the last command cannot become a Defend, and the screen says to pick any command. Leave the dead member's menu up and run `defend keep`. Say whether "The party has fallen" comes up.

  ```
  ffrap_dlprobe values
  ```

  ```
  ffrap_deathlink test
  ```

  ```
  ffrap_dlprobe defend keep
  ```

- [ ] Retry and do the same, but with `defend skill` in place of `defend keep`. Say whether "The party has fallen" comes up.

  ```
  ffrap_dlprobe defend skill
  ```

- [ ] Do both again with an Item (a Potion) as the last command: Retry, Item, test, `defend keep`; then Retry, Item, test, `defend skill`. Then once more with a Skill on all enemies, using whichever of `keep` or `skill` worked.
- [ ] Start the game again (to lose the last decided command), load the seed's save, walk into a battle, and run the test on the first command menu before picking anything. Expected: the Defend line says "no: no command decided in this game yet". Then run `values` and send its lines.
- [ ] Send `functions.txt` from the mod folder after this command. It lists the functions of the command menu and auto-battle classes, in case none of the above works.

  ```
  ffrap_functions CPP_BtlDelEventCmd CPP_BtlDelEventSystem CPP_BtlAutoCmdManager CPP_UI_BtlCmdManager CPP_VM_BtlCmd CPP_BFL_BtlCmd CPP_BtlTaskCommand CPP_BtlPauseMenu
  ```

- [ ] Get the whole party knocked out by enemies, on your own. The client log shows "Sending death to your friends" once, and the second slot (if any) dies. Retry and lose again: one more is sent.
- [ ] One member down, and the battle won: nothing is sent.
- [ ] `/deathlink` in the client turns it off (the log shows `deathlink: off`); a wipe then sends nothing. Turn it back on.
- [ ] Last, since it can crash the game: in a battle, run `arrays` and send its lines (or `ap_trace.txt` and the crash folder if the game crashes). It tests on a value it never sends whether UE4SS can grow and empty the command's lists. If it can, the mod can build a Defend from nothing.

  ```
  ffrap_dlprobe arrays
  ```
