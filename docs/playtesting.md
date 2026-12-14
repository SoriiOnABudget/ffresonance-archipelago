# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `d29bddc0`, apworld build `c422c9ff`), on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `Scripts` (`game.lua` and `main.lua` changed). The apworld is the same as round 182's, so keep the seed. Send the `[FFRAP]` lines of `UE4SS.log` (DeathLink's lines start with `deathlink:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 188: the DeathLink banner (mod build `d29bddc0`, apworld build `c422c9ff`)

- [ ] The log shows mod build `d29bddc0`.

**The banner.** The name an enemy's skill shows in battle now reads "DeathLink: <name>" for a DeathLink's skill. `ffrap_deathlink mode <death|doom|hp>` switches the mode, and `ffrap_deathlink test` sends one.

- [ ] hp: in a battle, `ffrap_deathlink test`. When the enemy acts, does the banner read **DeathLink: Knockdown**? The log shows `deathlink: banner: DeathLink: Knockdown`.
- [ ] doom: the same, **DeathLink: Doom**.
- [ ] death: the same, **DeathLink: Execution**.
- [ ] An enemy's own skills in that battle and the next keep their own names.
- [ ] If a banner keeps the plain name, send the log: look for `deathlink: no DeathLink label:`.

**Dirnado start** is a known issue for now (idea 72): save, then load that save, and battles come.
