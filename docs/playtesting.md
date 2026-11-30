# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`85f036b5`), world `0.32.2` (`061daaa7`), for round 129. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts`. The apworld did not change since round 128, so keep that one and the same seed. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 129

- [ ] The builds: the log shows `version 0.63.2 (build 85f036b5)`, and the client `world version 0.32.2 (build 061daaa7)`.
- [ ] Open Load Game (from the title screen, and from System in game) and the Save screen. The Archipelago save's card has a gold line under the place name: **Archipelago: <slot name> on <server>**. Other saves' cards have none. Does it fit, and does it stay clear of the party portraits on the right? Send a screenshot. The log has `save cards: the Archipelago line on slots [...] of [...]`. If there is still no line, the log should have `save cards: <why>`: send it.
- [ ] Scroll the list up and down: each line stays on its own save's card.
- [ ] Save the Archipelago game to a new slot: that card gets the line too. Then save a game of your own over an Archipelago slot: its line goes (`save cards: slot N now holds another game`).
- [ ] `ffrap_cards` in the console lists the records; `ffrap_cards off` takes the lines away, `on` brings them back.
