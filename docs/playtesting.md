# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `354c60ac`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: nothing new; keep mod build `354c60ac`. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`), and the files the steps name, from `Mods/FFRArchipelago/`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

Nothing open. The DeathLink probe is done (rounds 172 to 179); the next round comes with the DeathLink build.
