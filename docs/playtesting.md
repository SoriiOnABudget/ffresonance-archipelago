# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `4ff7a165`, apworld build `b71be65c`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 199: Vision awakening, vanilla, with the game's stars (idea 28)

Round 198's gate moved the moogle's thresholds, and one Shard gave Firion three stars. Now the moogle and the stars are the game's own, and a level whose item has not arrived has an empty skill list. A level's skills need its item and the stars.

Install: copy `Scripts` and the apworld from `dist`, and generate a new seed with `shuffle_vision_awakening: vanilla` and `shuffle_visions: true` (leave `vision_awakening_items` at `progressive`).

- [ ] The log shows mod build `4ff7a165` and apworld build `b71be65c`, then `awakening: N slots written (the seed's)` soon after the save loads.
- [ ] In a Vision's details (Awakening Level tab), the one-star to three-star sections show no skills. The unawakened skills are there as usual.
- [ ] Awaken a Vision at the moogle with one Magicite Shard: it gets one star, not three, and the log has `check awaken:<vision>:1` only. Its one-star section stays empty.
- [ ] Send yourself that Vision's Progressive awakening (server console: `/send <your slot> Progressive <Vision> Awakening`). Within a few seconds the one-star skills show, usable in battle.
- [ ] A second copy fills the two-star section, grayed out as the game draws a level not reached yet. Awakening to two stars at the moogle (a Magicite) sends `awaken:<vision>:2` and makes those skills usable.
- [ ] The skills stay through a map change, a fast travel and a battle, and on another member wearing the Vision.
- [ ] Load a save that is not the seed's (or a plain New Game): the log has `slots written (the game's)`, and its Visions' awakening sections show their skills as in the base game.
