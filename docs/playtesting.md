# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `7886577e`, apworld build `73906f07`), on the game as updated on 2026-12-10. The last release is v1.1.3 (tester pre-release, tag `1.1.3`, from 38a153c, 2026-12-16).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### PopTracker map tracker beta (idea 47)

Pack v1.1.4 build `360d3eb9`, mod and apworld 1.1.4. Install and use: [docs/poptracker.md](poptracker.md). Say which layout you use (1440p or compact) and send a screenshot with anything that looks wrong.

- [ ] The title bar shows the build above after loading the pack.
- [ ] The map tab follows you: walk into a town, a dungeon, and back to the world map.
- [ ] Green and red checks match what you can reach. Name any check that is red but reachable, or green but locked, and how you got there.
- [ ] Each check's pin sits where the chest, shiny or shard is in the game. Name any that are off.
- [ ] Party members, Visions and key items light up when received.
- [ ] A Vision's stars match its awakening level in the save (0 to 3), after an upgrade too.
- [ ] Story and cave bosses light up when beaten, and checks past a beaten boss turn green.
- [ ] The whole Items tab fits your screen in the layout you picked.

### Round 212: mixed chaos (idea 28)

Everything else passed (2026-12-16). This one goes to the v1.1.3 testers. It needs a seed with `mixed_skill_chaos: true`.

- [ ] A character who receives a passive ("Rain: HP +20%") has its effect with no AP spent. Say whether a menu lists it.
