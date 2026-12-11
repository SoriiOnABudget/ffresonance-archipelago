# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `6c308307`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: nothing new for round 176; keep mod build `6c308307`. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`), and the files the steps name, from `Mods/FFRArchipelago/`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 177: tell the battle the party is dead (idea 41)

After every action the battle sends each unit's dead state to a handler (`OnExecuteUpdateDeadState`), and the command menu keeps its own list from it. A DeathLink kill needs one more decided command before the battle sees the wipe. This round logs every one of those updates, then sends them for the dead members myself while the menu is open. If that closes the menu into "The party has fallen", the DeathLink is done.

Copy each command line on its own. Play on a copy and load it again before each part.

- [ ] The log shows `version 1.1.0 (build 6c308307)`.
- [ ] **Turn the dead-state log on.** Once the save is loaded, before a battle:
  ```
  ffrap_dlprobe deadwatch
  ```
- [ ] **Read the ids.** In a battle, on your first command menu:
  ```
  ffrap_dlprobe uids
  ```
  Take one turn as normal (Attack), then type it again. Each member has a uid: the lines with unit `1001` (Rain), `1007` (Jake) and the like. Note them for the next part.
- [ ] **Execution, then the update.** In a fresh battle, on your command menu:
  ```
  ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 true true
  ```
  When the menu comes up for a dead member, type `uids` again, then send the update for every member's uid, such as:
  ```
  ffrap_dlprobe dead 0,1
  ```
  (use your members' uids from `uids`). Does the menu close, and does "The party has fallen" show? If nothing changes, pick Defend as before.
- [ ] Send the `[FFRAP]` lines of `UE4SS.log` (the `dlprobe:` lines).
