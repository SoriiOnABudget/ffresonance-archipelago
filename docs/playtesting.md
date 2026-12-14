# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.1` (mod build `0de0a629`, apworld build `c3ffc909`), on the game as updated on 2026-12-10. The last release is v1.1.0 (tester pre-release, tag `1.1.0`, from 99a58a7, 2026-12-14).

Install: copy `Scripts` and the apworld from `dist`. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

Nothing open. DeathLink passed in rounds 186 to 188 and shipped in v1.1.0; shuffled party skills (idea 28) start in 1.1.1.

**Dirnado start** is a known issue for now (idea 72): save, then load that save, and battles come.
