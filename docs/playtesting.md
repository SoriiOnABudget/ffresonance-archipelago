# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `36beef41`, apworld build `3f837b4a`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 197: the Vision awakening probe (idea 28, step 3)

Install: copy `Scripts` and the apworld (the world is 1.1.3 now; its build did not change). Any save works, a seed's or your own, and no new seed is needed. The probe changes the game's tables until the game restarts or `ffrap_awake reset`. `point` writes the save, so after it load without saving unless you want the change.

In the commands, V is a Vision a member wears with `awakeningPoint` 0, and W is another Vision you own. `data/game/vision_awakening.tsv` lists every Vision's skills by level and slot.

- [ ] The log shows `version 1.1.3 (build 36beef41)` and the client's apworld build `3f837b4a`.
- [ ] `ffrap_awake` logs `owned (awakeningPoint): ...`, `equipped: ...` (member:Vision) and your Visions' rows (`13017 L1 mp1: A414200 A220020 ...`). Pick V and W from it.
- [ ] Turn on: `ffrap_awake mastery V 1 0`. Look at V's skills in the Vision menu, then in a battle with the member who wears V. Do V's level 1 skills show and work while V is unawakened?
- [ ] If they do not: `ffrap_awake reset`, then `ffrap_awake level V 1 0`, and look again.
- [ ] Turn off: `ffrap_awake reset`, `ffrap_awake point V 1`, check that V's level 1 skills show, then `ffrap_awake mastery V 1 4`. Are they gone from the menu and the battle?
- [ ] The moogle with a row changed: `ffrap_awake reset`, `ffrap_awake mastery V 2 0`, `ffrap_grant item 25000`, then awaken V at the moogle. Does the screen open and show the levels as before? Does it take the Magicite Shard? Does `ffrap_awake` show V's `awakeningPoint` one higher? This is how the check will be seen.
- [ ] A skill from another Vision (chaos): `ffrap_awake reset`, `ffrap_awake skill V 0 1 414200`, which puts Amelia's Rapid Fire in V's first unawakened slot. If V is Amelia, use `420110` (Camille's Watera Blade). Does it show and work in battle?
- [ ] A party member's skill: `ffrap_awake skill V 0 2 401080` (Rain's Tackle) or `403090` (Fina's Pray). Use it in battle with someone who is not that member. Does it work, and does the battle go on?
- [ ] A passive in an empty slot: `ffrap_awake skill V 0 8 1275 passive` (Magic Attack +30%). Does it show on V, and does the member's Magic go up?
- [ ] Changing Visions: with a probe write on, move V to another member and back. Do the changed skills follow V?
- [ ] A map change and a few minutes of play: are the probe's values still there (`ffrap_awake V`)? A `table loaded again` line means the game reloaded the table and the probe wrote it again.
- [ ] `ffrap_awake reset` puts the game's skills back.
