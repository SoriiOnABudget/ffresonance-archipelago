# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `e27ee162`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install for round 178: copy `Scripts` (mod build `e27ee162`). Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`), and the files the steps name, from `Mods/FFRArchipelago/`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 178: decide Defend for the dead member (idea 41)

Round 177 showed that the battle sends the dead update by itself after Execution, for both members, and still opens the dead member's menu. Sending it again did nothing. What does end the battle is Defend picked on that menu (round 176). This round copies a Defend as the game decides it and sends it again for the dead member whose menu is up, with no button pressed.

Install: copy `Scripts` only. Play on a copy and load it again before each part. Copy each command line on its own. Please write what you saw under each line.

- [ ] The log shows `version 1.1.0 (build e27ee162)`.
- [ ] **Turn the command log on.** Once the save is loaded, before a battle:
  ```
  ffrap_dlprobe decidewatch
  ```
- [ ] **Log some commands.** In a battle, pick Defend with the first member, then Attack with the next, then Skills or Items with anyone. Each one shows in the log as a `decide` line.
- [ ] **Execution, then a Defend sent for the dead member.** In a fresh battle, pick **Defend** with your first member (this is the command the probe copies). On the next party menu, type:
  ```
  ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 true true
  ```
  When the menu comes up for a dead member, type:
  ```
  ffrap_dlprobe decide
  ```
  Does "The party has fallen" show? If the menu is still there, pick Defend by hand as before, and note what happened.
- [ ] Send the `[FFRAP]` lines of `UE4SS.log` (the `dlprobe:` lines).
