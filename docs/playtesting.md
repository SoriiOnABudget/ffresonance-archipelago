# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.4` (mod build `4bedabbc`, apworld build `605c8c19`), on the game as updated on 2026-12-10. The last release is v1.1.3 (tester pre-release, tag `1.1.3`, from 38a153c, 2026-12-16).

Install: copy `Scripts`, `Assets` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 213: Normal's band, the low-level cap, small parties, late Cave Masters (ideas 65 and 68)

Copy `Scripts` and the apworld, and generate a new seed. Play on vanilla skills (no `mixed_skill_chaos`) unless a check says otherwise. The `scale:` line in the log gives each band.

- [ ] The log shows mod `1.1.4` (build `4bedabbc`) and the client apworld build `605c8c19`.
- [ ] A level 1 start off Grandshelt (Mysidia, Pharm or Gronoa) on Normal: enemies are at level 1 (`1 to 1` in the `scale:` line), and the first fights can be won. Say how hard they hit.
- [ ] A Grandshelt start on Normal at party level 3 to 5: field enemies take more than one or two hits, and the first boss is a real fight (round 159's report, which this round must not bring back).
- [ ] Party level 20 to 30 on Normal with four members, in a region ahead of the party: enemies sit two levels over the centre at most. Say how long hallway fights take, and whether they still feel spongy.
- [ ] With three members, the `scale:` line's enemy HP and attack are 6% lower than with four (one empty slot).
- [ ] Salome's Crystal Fragment and fight come into logic only with five members and four continents; Jotunn's and Malboro Varietas's only with six continents and the Airship.
- [ ] Optional, on a `mixed_skill_chaos` seed: Casual, for enemies and bosses, feels like vanilla Normal.

### Round 212: mixed chaos (idea 28)

Everything else passed (2026-12-16). This one goes to the v1.1.3 testers. It needs a seed with `mixed_skill_chaos: true`.

- [ ] A character who receives a passive ("Rain: HP +20%") has its effect with no AP spent. Say whether a menu lists it.
