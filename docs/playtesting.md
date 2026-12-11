# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod and world `1.1.0` (mod build `80310583`, apworld build `2125a856`, unchanged but for the version), the first build on the 1.1 line, on the game as updated on 2026-12-10. The last release is v1.0.0 (tag `1.0.0`, from e0959ea, 2026-12-11).

Install: copy `FFRArchipelago/Scripts` only. No new apworld or seed is needed for round 173. Send the `[FFRAP]` lines of `UE4SS.log` (the probe's lines start with `dlprobe:`). If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open

### Round 173: a DeathLink in a battle (idea 41)

Round 172 showed that setting HP to 0 in a battle hangs it. This round looks for a battle call that kills the party through the game's own path, so the battle ends with "The party has fallen". The candidates come from the game's code: continuous effects (Doom is effect 1071, certain instant death is effect 1357), damage, skills, the dead-state update and the game over itself. `bfind` names the classes that hold each one, with their arguments. Then I send you `ffrap_dlprobe call ...` lines to try, with no new build.

Play on a copy: save to a spare slot first and load that. A `call` runs game code with arguments it may not expect, so it can crash the game.

- [ ] The log shows `version 1.1.0 (build 80310583)`.
- [ ] **Find the battle calls.** Start a battle. On your first turn, type `ffrap_dlprobe bfind`, then `ffrap_dlprobe party`. Send the `dlprobe:` lines: each call's classes and arguments, the live objects in the battle, and the party as `unit1`, `unit2` and so on.
- [ ] **The calls I send back.** Run them one at a time, in a fresh battle each time, and note what each one does on screen.
