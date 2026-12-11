# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `f386c208`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `FFRArchipelago/Scripts` only. No new apworld or seed is needed for round 172. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 172: the DeathLink probe (idea 41)

The probe tries each way the off-line survey found to put the party down (IDEAS.md, idea 41). Nothing runs unless you type it. Every command writes its steps to the log before it runs them, and reads the party's HP back after.

Setting HP to 0 can leave a save in a bad state, and the game autosaves on map changes. **Play this on a copy:** save to a spare slot first and load that. A recovery point or the Load menu puts things back.

- [ ] The log shows `version 1.1.0 (build f386c208)`.
- [ ] **Find the calls.** On the field, type `ffrap_dlprobe find`, then `ffrap_dlprobe party`. Send the `dlprobe:` lines: they name the class and arguments of each HP and death call, and the party's HP.
- [ ] **Low HP on the field.** Type `ffrap_dlprobe hp 1`. Open the menu: **does each party member show 1 HP?** If the log says the call raised or no class has it, try `ffrap_dlprobe hp 1 save` (the save row) and say which one worked.
- [ ] **The whole party at 0 on the field.** Type `ffrap_dlprobe hp 0` (or `hp 0 save` if only the save row worked). **Does anything happen at once?** Open the menu: **what does it show** (0 HP, a KO mark, can you use a Potion or a Phoenix Down on them)? Then walk into a battle: **does it start, with the party down, or end at once?** If you get a game over, **what does Retry do,** and with what HP?
- [ ] **One member at 0.** Load your copy, then `ffrap_dlprobe hp 0 1001` (Rain only; `party` lists the ids). Walk into a battle: **does Rain start it knocked out?**
- [ ] **In a battle.** On your first turn, type `ffrap_dlprobe party`, then `ffrap_dlprobe hp 0`. **Do the HP bars change, and does the battle end at the end of the turn?** The log's `battle unit` lines say whether the battle saw the new HP.
- [ ] **The debug death call, in a battle.** Load your copy and start a battle. Type `ffrap_dlprobe debug` (the first party member). **Does that member fall?** This calls the game's debug menu code, which a release build may have emptied or may not expect: it could crash.
- [ ] **The field game over.** On the open field, not in a town scene, type `ffrap_dlprobe gameover`. It plays the Mobliz countdown's failure row (`C02_CountDown_GameOver_02`). **What plays, what does the screen say, which options does it give, and where does each one take you?**
