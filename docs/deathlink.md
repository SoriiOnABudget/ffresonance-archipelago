# DeathLink

Idea 41. The `death_link` option (off by default). `/deathlink` in the client turns it on or off for a session.

## What it does

- **Sending:** when the whole party falls in a battle, a DeathLink goes to every other player with DeathLink on. At most one is sent per battle. A member who starts a battle knocked out does not count, and neither does one member down. A Retry starts the battle again with the party up, and counts as a new battle.
- **Receiving in a battle:** an enemy casts Execution on the party, and the game ends the battle with its own "The party has fallen" screen (Retry, Load, Return to Title). A battle lost this way sends nothing back.
- **Receiving anywhere else** (field, town, menu, scene, shop): the DeathLink is held, and the mod says so on screen. It applies a couple of seconds into the next battle. A second one in a battle already lost is dropped.

A lost battle ends on the game over screen, so a reserve member is no way out.

## The bridge (mod protocol 3)

The mod's `hello` line carries the protocol: `hello <version> 3`. The apworld's `MOD_PROTOCOL` stays 2, so an older mod still connects. With `death_link` on and an older mod, the client logs a warning, and DeathLink does nothing in game.

**Config, `ap_in.txt`:** `cfg deathlink 1|0`. Written with the seed's other `cfg` lines when the seed has `death_link` on, and again when `/deathlink` turns it on or off. The mod uses the last such line. A seed without DeathLink writes none, so the mod treats it as off.

**A wipe, `ap_out.txt`:** `death <sequence> <unix time> <cause>`, after the mod's `seed` line. `sequence` starts at 1 for each new `ap_out.txt`. The client sends a DeathLink for each new line, but not for:

- a line from another seed;
- a line already handled (`/resync` reads the file again);
- a line dated more than 10 s before it connected;
- more than one DeathLink every 5 s.

The mod never reports a battle a received DeathLink lost, so the client needs no echo guard of its own. A held DeathLink can be applied minutes after the client wrote it.

**A received DeathLink, `ap_death_in.txt`:** `<session> <sequence> <unix time> <source> <cause>`. One line, rewritten (not appended) for each DeathLink from another player. The sequence only grows. The mod acts on a line for the linked save's session whose sequence is above the last it handled. On loading, it skips a line older than one minute. The client deletes the file when it starts a session or disconnects.

## In the mod

`Scripts/deathlink.lua` does the above. It runs in the main tick, with the seed's save only (`sessionSave()`). Its battle hooks are in `game.lua` ("Battle (DeathLink)"), from the probe of rounds 172 to 179 (IDEAS.md idea 41):

- **The party:** the `CPP_BtlUnit` actors whose `m_pAI` is `CPP_BtlUnitAIFriendlies`. An enemy's AI is its own class, such as `BP_BtlUnitAI_005Goblin_C`. `m_pUnitParameter` (`CPP_BtlUnitParameter`) has `GetHitPoint`, `GetMaxHitPoint` and `IsDead`. `G.BattleSides()` reads them once per tick.
- **Step 1, Execution:** the first living enemy's AI runs `ActivateSkill(503140, party, true, true)`. Skill 503140 is a certain death on every target that ignores resistance, and the two `true`s put it at the head of the order. The battle kills the party itself, so it runs its own dead state updates.
- **Step 2, Defend:** with the whole party down, the battle opens the next dead member's command menu and waits (rounds 174 to 177). Once the party has been down about 1.5 s, the mod decides Defend for that member. A decided command goes to `CPP_BtlDelEventCmd.OnExecuteDecideCommand` as a `CPP_BtlCmdDecideDelegateVal`, and the handler keeps the last one in `m_pCmdValue`. The mod rewrites that value in place, one field at a time (skill 400010, actor and target the menu's uid, key `1:400010`), and sends it. The battle then runs its defeat check (round 179).

Two limits of step 2:

- Writing a Lua table over an array of structs crashed the game in UE4SS (round 178), and UE4SS cannot resize the arrays. Attack, Defend and Escape have one decide data, one target and one action key, so the value can become a Defend. Skills and Items have two keys, and the mod leaves them alone.
- A game with no command decided yet has no `m_pCmdValue`.

In both cases the mod says "pick any command to end the battle": any command on the dead member's menu ends it the same way (round 176).

Setting HP was dropped. The PR scanned `CPP_BtlUnitParameter` for the HP's offsets and wrote 0 there; the game's own `SetPlayableUnitHitPoint(id, 0)` hangs a battle (round 172). On the field it puts the party down, but the next battle starts with it down and Retry starts it down again, so Load is the only way out. That is why a DeathLink off a battle waits for the next one.

## Console

`ffrap_deathlink [status | test [name]]`:

- `status`: whether DeathLink is on, whether one is held, and in a battle the party's HP.
- `test`: a DeathLink now, as if another player had died. In a battle it loses the battle; elsewhere it waits for the next one.

`ffrap_dlprobe decide [uid]` and `decidewatch` (the round 178 and 179 probe) are still there for troubleshooting step 2. Round 180 adds `ffrap_dlprobe defend [keep|skill]`, `values` and `arrays`, to find a way past the two limits above.

On the contributor's install, UE4SS could not hook the game console (UE4SS.log: `[.ProcessConsoleExec.] Failed to add hook`), so no `ffrap_` command reached the mod. Testing there used temporary key bindings, left out of the mod because `RegisterKeyBind` callbacks run Lua off the game thread.

## Tests

`tests/mod/test_deathlink.py` (`deathlink.lua`, and the party, Execution and Defend in `game.lua`), the DeathLink section of `tests/mod/test_main.py` (the wiring in `main.lua`), `tests/client/test_death_link.py`, and `TestDeathLink` in the world's generation tests.
