# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.3` (mod build `37903158`, apworld build `0b746d75`), on the game as updated on 2026-12-10. The last release is v1.1.2 (tester pre-release, tag `1.1.2`, from 7b27ae4, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 198: Vision awakening, vanilla (idea 28)

Install: copy `Scripts` and the apworld from `dist`, and generate a new seed with `shuffle_vision_awakening: vanilla` and `shuffle_visions: true` (leave `vision_awakening_items` at `progressive`). Each Vision's awakenings 1 to 3 are locations now, 78 in all. The moogle still takes the Magicite and sends the check; the skills an awakening adds come only from that Vision's Progressive awakening items.

- [ ] The log shows mod build `37903158` and apworld build `0b746d75`, then `awakening: N rows written (the seed's)` soon after the save loads.
- [ ] Before any awakening item: a Vision's skill list in the menu shows only its own unawakened skills.
- [ ] Awaken a Vision to level 1 at the moogle. The screen opens and looks as before, takes the Magicite Shard, and the awakening goes up. The log has `check awaken:<vision>:1` and the item feed shows what it held. The Vision does not get its level 1 skills from this.
- [ ] Send yourself that Vision's Progressive awakening (server console: `/send <your slot> Progressive <Vision> Awakening`). Within a few seconds its level 1 skills show in the menu and work in battle. A second copy adds level 2's, even if the Vision is still at awakening 1.
- [ ] The skills stay through a map change, a fast travel and a battle, and on another member wearing the Vision.
- [ ] Load a save that is not the seed's (or a plain New Game): the log has `rows written (the game's)`, and its Visions' awakenings work as in the base game.
- [ ] Optional: a seed with `vision_awakening_items: one_per_level`. `/send` an "<Vision>: Awakening 2" alone: only level 2's skills show.

