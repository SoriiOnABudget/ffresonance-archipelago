# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `7d868546`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: nothing new for round 176; keep mod build `7d868546`. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`), and the files the steps name, from `Mods/FFRArchipelago/`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 176: which event tells the battle a member died (idea 41)

Execution kills the party, but the battle does not count it as a wipe: the next turn goes to a dead member. Doom's death does count. The battle keeps its own list of who is dead, fed by an event. This round logs those events for each kind of death so I can see what Execution's death skips. No new build.

Commands are in code blocks: copy each line on its own. Play on a copy and load it again before each part.

- [ ] **Turn the event log on.** Once the save is loaded, before a battle, type:
  ```
  ffrap_bossfight watch CPP_BtlDelEventUnit CPP_BtlDelEventCmd CPP_BtlDelEventSystem CPP_BtlDelEventGameOver CPP_BtlDelEventResult
  ```
  The log should list `watch: hooking ...` lines. If the game crashes here, stop and send the crash folder.
- [ ] **A normal death.** In a battle, let an enemy knock out one member by damage (Defend with the other). Note roughly when it happened.
- [ ] **A Doom wipe.** In a fresh battle:
  ```
  ffrap_dlprobe call eai1 ActivateSkill 500710 unit1,unit2 true true
  ```
  Fight on without healing until "The party has fallen".
- [ ] **An Execution wipe.** In a fresh battle:
  ```
  ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 true true
  ```
  When the menu comes up for a dead member, pick **Defend** and say what happens: does "The party has fallen" show, or does the next member's menu come up?
- [ ] **Each member's own death.** In a fresh battle, one line per member, each member's own AI on itself:
  ```
  ffrap_dlprobe call ai1 ActivateSkill 501090 unit1, true true
  ```
  ```
  ffrap_dlprobe call ai2 ActivateSkill 501090 unit2, true true
  ```
  Then take turns. Does each member fall on their own turn, like Doom, and does the last one end the battle?
- [ ] Send the `[FFRAP]` lines of `UE4SS.log` (the `watch:` and `dlprobe:` lines), with a note of which part came when.
