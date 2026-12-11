# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `12c9a2ee`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua`, `main.lua` and `deathlink.lua` changed) and the apworld (the new `death_link_mode` and `death_link_hp_loss` options). An older seed still works, in the death mode; the client's warning that the seed's build is not its own is expected. A new seed with `death_link_mode: doom` or `hp_loss` tests the yaml side too. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 182: the three DeathLink modes, Defend after any command, and no Retry (mod build `12c9a2ee`, apworld build `c422c9ff`)

First, the battles. In round 181's log nothing started a battle in a minute of walking after a new game, and nothing in that build touches encounters.

- [ ] Walk around on the world map until a battle should have come. If none does, run `ffrap_encounters` there and send the log.

The rest needs battles. A received DeathLink now has three modes, set by `death_link_mode` in the yaml. To try each without a new seed, use the console (the client writes the seed's own mode back when it connects again):

```
ffrap_deathlink mode death
ffrap_deathlink mode doom
ffrap_deathlink mode hp 30
ffrap_deathlink test
```

Retry should be greyed out on the game over screen of a battle a DeathLink lost, leaving Load and Return to Title. The log shows `deathlink: Retry greyed out (ItemId -1 -> 99999)`, and `deathlink: Retry given back (...)` about a second after the battle is gone. Your own wipes keep Retry. Between the tests below, Load the seed's save.

- [ ] The log shows mod build `12c9a2ee`, and the client shows apworld build `c422c9ff`.

**death** (the default; round 181's checks):

- [ ] After the first DeathLink: is Retry greyed out? Try to pick it anyway, with the mouse and with the keys or pad: say whether it does anything. Say also whether anything shows next to it (an item icon or a number), and where the cursor starts.
- [ ] Load the seed's save from that screen. The log shows `Retry given back`, and no second Execution once the save is loaded. Then lose a battle on your own (`ffrap_scale 99` makes it quick): Retry is there as usual.
- [ ] On the field or in a town, run the test. Walk into a battle and pick nothing: about 2 s in, Execution, then "The party has fallen". The log shows `deathlink: no command decided in this battle yet: a new value`, `make a new value`, `add the decide data, its target and the action key`, `write the tag ...`, then `Defend: decided`.
- [ ] In a battle, run the test on the first command menu before picking anything. The same lines, the same end.
- [ ] Pick a Skill on all enemies (or any command that hits every enemy) for one member, then run the test on the next menu. The log says `the last command has another shape (...)`, then the new value's lines and `Defend: decided`.
- [ ] Pick a Skill on one enemy, then run the test. The log shows `write actionId <skill> -> 400010`, the actor and target writes, `write key 2 id <skill> -> 400010`, and `Defend: decided`, with no "new value" line.
- [ ] Use a Potion, then run the test. The log shows `write CommandId 7 -> 1`, `write isUseItem true -> false`, the key writes, and `Defend: decided`.
- [ ] Attack, then run the test (round 180's case, as a check that it still works).

**doom:**

- [ ] In a battle, run the test. The log shows `casts Doom`. Does every party member get Doom (its countdown on each), or only one? Say what the countdown shows.
- [ ] Keep fighting without winning (Defend is fine). Each member should fall after three of their own turns. When the last one falls, the battle should end on "The party has fallen" with Retry greyed out. Say whether the battle stopped on a dead member's menu first (the log then shows `Defend: decided`).
- [ ] Run the test again and win the battle before the countdown ends. Nothing more happens, and the log shows `Retry given back`.
- [ ] If you have a way to cure Doom (Esuna, a Remedy), say whether it works on it.

**hp** (`ffrap_deathlink mode hp 30`):

- [ ] With the party at full HP, run the test in a battle. The log shows `casts Knockdown for 30% of max HP`. Each member should lose 30% of their max HP. Say the numbers you see, and whether Knockdown missed anyone.
- [ ] `ffrap_deathlink mode hp 90`, then the test again: each member loses 90%. If anyone was below that, they are knocked out.
- [ ] Get the party low, then run the test so the hit knocks everyone out. The battle should end on "The party has fallen" with Retry greyed out, and nothing is sent to the other players.
- [ ] After a hit the party lives through, wait about 20 s and the log shows `the party lived through Knockdown` and `skill 571040 back to magnification 20, accuracy 100`. Then lose that battle on your own: Retry is there, and a DeathLink is sent.
- [ ] Off a battle, run the test: the message says your party loses 30% HP in the next battle, and it happens about 2 s into it.
