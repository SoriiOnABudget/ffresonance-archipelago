# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `6df608c4`, apworld build `fb55a09a`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 200: Vision awakening, vanilla, with a stand-in skill (idea 28)

In round 199 an awakening row with no skills was no awakening to the moogle: a Shard lit Lightning's first star but saved nothing. Now a level whose item has not arrived keeps one stand-in skill, a copy of the Vision's first unawakened active (Froststrike for Lightning), so the moogle still sees an awakening there.

Install: copy `Scripts` and the apworld from `dist`. The round 199 seed still works (the yaml did not change), so a new seed is optional.

- [x] The log shows mod build `dcf193a1` and apworld build `659007f7`, then `awakening: N slots written (the seed's)` soon after the save loads.
- [x] In a Vision's details (Awakening Level tab), each one-star to three-star section shows one skill, the same as the Vision's first unawakened one.
- [x] Awaken a Vision at the moogle with one Magicite Shard: it gets one star, not three, the star is still there after leaving the screen, and the log has `check awaken:<vision>:1` only. The moogle offers the next awakening.
- [x] Send yourself that Vision's Progressive awakening (server console: `/send <your slot> Progressive <Vision> Awakening`). Within a few seconds the one-star section shows its real skills, usable in battle.
- [x] A second copy fills the two-star section, grayed out until the second star. Awakening to two stars (a Magicite) sends `awaken:<vision>:2` and makes those skills usable.
- [x] Awaken a Vision whose item has not arrived: in battle it has its stand-in skill once or twice in its list, and nothing else from that level. Say how a doubled skill looks.
- [x] The skills stay through a map change, a fast travel and a battle, and on another member wearing the Vision.
- [x] Load a save that is not the seed's (or a plain New Game): the log has `slots written (the game's)`, and its Visions' awakening sections show their skills as in the base game.

### Round 201: Vision awakening chaos (idea 28)

`shuffle_vision_awakening: chaos` deals every Vision skill out among the Visions, unawakened ones included. Actives go to active slots and passives to passive slots. Passives that only work with their own Vision's skills stay put (Amelia's Dual Guns, Zidane's Steal passives, Noctis's Warp-Strike ones and so on). Awakening works as in vanilla: stars from the moogle, skills from the item.

Install: copy `Scripts` and the apworld from `dist`, and generate a new seed with `shuffle_vision_awakening: chaos` and `shuffle_visions: true`.

- [ ] The log shows mod build `6df608c4` and apworld build `fb55a09a`, then `awakening: N slots written (the seed's)` soon after the save loads.
- [ ] A Vision's unawakened skills (Awakening Level tab) are not its base game ones, and match the kinds the slots had: actives where it had actives, passives where it had passives. Amelia still has Dual Guns.
- [ ] Each locked level shows one stand-in skill, the same as the first active in that Vision's unawakened list.
- [ ] Equip a Vision and fight: a dealt active and a dealt passive from its unawakened list both work.
- [ ] Awaken a Vision at the moogle (one star, one check), then send its Progressive awakening: that level shows its dealt skills, and they work in battle.
- [ ] Load a save that is not the seed's: the log has `slots written (the game's)`, and the Visions show their base game skills, unawakened ones included.

