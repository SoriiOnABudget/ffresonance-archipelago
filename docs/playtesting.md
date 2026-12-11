# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `7d868546`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: nothing new for round 175; keep mod build `7d868546`. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`), and the files the steps name, from `Mods/FFRArchipelago/`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 175: end the battle after a DeathLink (idea 41)

Round 174 killed the party with the game's own skills, but a death while the command menu is open leaves the menu waiting on a dead member. Doom worked because its death comes during an action. This round tries two things: putting the enemy's skill in the turn order so it lands on the enemy's own turn, and reading the battle's turn classes so I can find how the game moves past a dead member's input. No new build.

Play on a copy, and load it again before each try. Start each try on your own command menu, with everyone alive. After a call, take turns as normal and note what happens: when the enemy uses the skill, whether the party dies, and whether "The party has fallen" shows.

- [ ] **Doom, to the end.** `ffrap_dlprobe call eai1 ActivateSkill 500710 unit1,unit2 true true` (one target per member). Keep fighting without healing. When the last member falls to Doom, does "The party has fallen" show?
- [ ] **Execution in the turn order.** `ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 false false`. Does the enemy use it on its next turn, and does the battle end in defeat?
- [ ] **The same, ordered.** In a fresh battle: `ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 true false`.
- [ ] **The battle's turn classes.** In a battle, with your command menu open, type:
  - `ffrap_functions CPP_BtlTaskCommand CPP_BtlTaskBeginTurn CPP_BtlTaskLose CPP_BtlTaskEnd CPP_BtlInput CPP_BtlCmdStack CPP_BtlJobManager CPP_BtlJobSkipAction CPP_BtlUnitManager CPP_BtlDelEventGameOver CPP_BtlEventManager CPP_BtlManager CPP_BFL_Battle CPP_BtlUnitParameter`
  - `ffrap_inspect CPP_BtlTaskCommand`
  - `ffrap_inspect CPP_BtlInput`

  Send `functions.txt`, `inspect_CPP_BtlTaskCommand.tsv` and `inspect_CPP_BtlInput.tsv`.
