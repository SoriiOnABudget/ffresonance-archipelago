# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`9b13ca59`), world `0.32.2` (`17d001e0`), for round 128. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change, so the seed from rounds 124 to 127 still works. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 128

- [ ] The builds: the log shows `version 0.63.2 (build 9b13ca59)`, and the client `world version 0.32.2 (build 17d001e0)`.
- [ ] Custom scaling's six sliders: **AP: Enemy level (%)**, **AP: Enemy HP (%)**, **AP: Enemy power (%)**, **AP: Boss level (%)**, **AP: Boss HP (%)**, **AP: Boss power (%)**, each with its help text fitting. If you had Custom on before, Boss HP starts at your old Boss power value.
- [ ] Set Boss HP to 150 and Boss power to 50 and leave the page. The `scale:` line reads `strength custom .../150/50` and `bosses centre ... HP ...%, power ...%` with the two apart. In a boss fight (Libra) the boss has more HP but hits softer.
