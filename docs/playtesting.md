# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `29c80ef8`, apworld build `03d8d770`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua` and `main.lua` changed). The apworld and the seed from round 180 stay. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 181: DeathLink with any last command (mod build `29c80ef8`, apworld build `03d8d770`)

A received DeathLink should now end the battle by itself whatever was picked before. After an Attack, Defend or Escape, the mod rewrites that command as Defend (as in round 180). After a Skill or Item on one target, it rewrites it as Defend under the Skills command (round 180's `defend skill`). Before any command in the battle, and after anything else (a Skill on all enemies), it makes a new command of its own. That last part is new and has not run in game yet. Each test below should end on "The party has fallen" with nothing for you to pick. "Pick any command" on screen means it failed.

```
ffrap_deathlink test
```

- [ ] The log shows mod build `29c80ef8`.
- [ ] On the field or in a town, run the test. Walk into a battle and pick nothing: about 2 s in, Execution, then "The party has fallen". The log shows `deathlink: no command decided in this battle yet: a new value`, `make a new value`, `add the decide data, its target and the action key`, `write the tag ...`, then `Defend: decided`.
- [ ] Retry, and run the test on the first command menu before picking anything. The same lines, the same end.
- [ ] Retry, pick a Skill on all enemies (or any command that hits every enemy) for one member, then run the test on the next menu. The log says `the last command has another shape (...)`, then the new value's lines and `Defend: decided`.
- [ ] Retry, pick a Skill on one enemy, then run the test. The log shows `write actionId <skill> -> 400010`, the actor and target writes, `write key 2 id <skill> -> 400010`, and `Defend: decided`, with no "new value" line.
- [ ] Retry, use a Potion, then run the test. The log shows `write CommandId 7 -> 1`, `write isUseItem true -> false`, the key writes, and `Defend: decided`. After the Retry, check the Potion count in the Items menu: say whether it is one less than before that battle.
- [ ] Retry, Attack, then run the test (round 180's case, as a check that it still works).
