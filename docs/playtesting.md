# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `7d868546`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `FFRArchipelago/Scripts` only. No new apworld or seed is needed for round 174. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 174: kill the party in a battle with the game's own death skills (idea 41)

Round 173 found `ActivateSkill` on each battle unit's AI. This round has a unit use one of the game's death skills, so the game kills the party itself and, I hope, ends the battle with "The party has fallen". The skills: 501090 "Vanish" kills its own user, 501620 is certain death on a target, 503140 "Execution" hits a group, and 500710 is Doom.

Play on a copy: save to a spare slot first, and load it again before each try. A `call` can crash the game. After each call, take a turn if nothing happens (the skill may wait in the turn order), then type `ffrap_dlprobe party`. Note what you see each time: an animation, a death, the defeat screen, or a hang.

- [ ] The log shows `version 1.1.0 (build 7d868546)`.
- [ ] **Read the battle.** On your first turn in a battle, type `ffrap_dlprobe bfind`, then `ffrap_dlprobe party`. `ActivateSkill`'s `Targets` should now say `ArrayProperty<ObjectProperty<CPP_BtlUnit>>`. If it names anything else, stop there and send me the log. `party` now lists the enemies too, as `enemy1` and so on.
- [ ] **Vanish on one member.** `ffrap_dlprobe call ai1 ActivateSkill 501090 unit1, true true` (the comma after `unit1` makes it a list of one). Does `unit1` die the way a KO looks, and can the battle go on?
- [ ] **Vanish on everyone.** In a fresh battle, the same for each member: `ai1 ... unit1,`, then `ai2 ... unit2,`, and so on. When the last one falls, do you get "The party has fallen"?
- [ ] **An enemy's certain death.** In a fresh battle: `ffrap_dlprobe call eai1 ActivateSkill 503140 unit1,unit2 true true` (one target for each member, as many as there are). Then try `501620` in place of `503140`.
- [ ] **Doom.** In a fresh battle: `ffrap_dlprobe call eai1 ActivateSkill 500710 unit1, true true`. Does the countdown show, and does the member fall when it ends?
