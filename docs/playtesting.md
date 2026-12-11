# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `354c60ac`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install for round 179: copy `Scripts` (mod build `354c60ac`). Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`), and the files the steps name, from `Mods/FFRArchipelago/`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 179: send the game's own Defend for the dead member (idea 41)

Round 178 crashed when `decide` wrote a whole list into the game's command, but it showed the way. After Rain's Defend and an Execution wipe, the game's last command was already Rain's Defend, the very one the dead Rain's menu needed. `decide` now changes single values in place, only where they differ, and sends the game's own command.

Install: copy `Scripts` only. Play on a copy and load it again before each part. Copy each command line on its own. Please write what you saw under each line. If the game crashes, send the crash folder too.

- [ ] The log shows `version 1.1.0 (build 354c60ac)`.
- [ ] **Turn the command log on.** Once the save is loaded, before a battle:
  ```
  ffrap_dlprobe decidewatch
  ```
- [ ] **Execution, then the game's Defend.** In a battle, pick **Defend** with your first member. On the next party menu, type:
  ```
  ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 true true
  ```
  When the menu comes up for a dead member, type:
  ```
  ffrap_dlprobe decide
  ```
  Does "The party has fallen" show? If the menu is still there, pick Defend by hand, and note what happened.
- [ ] **The other member's Defend.** The same again, but pick Defend with your *second* member before the Execution call (so the dead member whose menu comes up is likely not the one who defended), then `decide`. The log should show `write data 1 actionUnitUniqueId`. Does "The party has fallen" show?
- [ ] Send the `[FFRAP]` lines of `UE4SS.log` (the `dlprobe:` lines).
