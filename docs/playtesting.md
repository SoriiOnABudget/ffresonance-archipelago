# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `dcf193a1`, apworld build `659007f7`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 200: Vision awakening, vanilla, with a stand-in skill (idea 28)

In round 199 an awakening row with no skills was no awakening to the moogle: a Shard lit Lightning's first star but saved nothing. Now a level whose item has not arrived keeps one stand-in skill, a copy of the Vision's first unawakened active (Froststrike for Lightning), so the moogle still sees an awakening there.

Install: copy `Scripts` and the apworld from `dist`. The round 199 seed still works (the yaml did not change), so a new seed is optional.

- [ ] The log shows mod build `dcf193a1` and apworld build `659007f7`, then `awakening: N slots written (the seed's)` soon after the save loads.
- [ ] In a Vision's details (Awakening Level tab), each one-star to three-star section shows one skill, the same as the Vision's first unawakened one.
- [ ] Awaken a Vision at the moogle with one Magicite Shard: it gets one star, not three, the star is still there after leaving the screen, and the log has `check awaken:<vision>:1` only. The moogle offers the next awakening.
- [ ] Send yourself that Vision's Progressive awakening (server console: `/send <your slot> Progressive <Vision> Awakening`). Within a few seconds the one-star section shows its real skills, usable in battle.
- [ ] A second copy fills the two-star section, grayed out until the second star. Awakening to two stars (a Magicite) sends `awaken:<vision>:2` and makes those skills usable.
- [ ] Awaken a Vision whose item has not arrived: in battle it has its stand-in skill once or twice in its list, and nothing else from that level. Say how a doubled skill looks.
- [ ] The skills stay through a map change, a fast travel and a battle, and on another member wearing the Vision.
- [ ] Load a save that is not the seed's (or a plain New Game): the log has `slots written (the game's)`, and its Visions' awakening sections show their skills as in the base game.
