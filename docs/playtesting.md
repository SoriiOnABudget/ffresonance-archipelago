# Playtesting checklist

Only open items that still need to be tested in game live here. Once tested, record the results in [docs/playtesting_archive.md](playtesting_archive.md) and remove completed items from this file. Automated suite tests are documented in [tests/README.md](../tests/README.md).

Current builds: mod `0.63.2` (`9e12a974`), world `0.32.2` (`061daaa7`), for round 128. Last release: v0.32.1, a hotfix for v0.32.0, mod `0.63.1` (`a6a858dc`), world `0.32.1` (`e0989726`), 2026-11-29. Before it: v0.32.0 (public), mod `0.63.0` (`2a1d876c`), world `0.32.0` (`e0989726`), 2026-11-27.

Install: copy `FFRArchipelago/Scripts` (it has a new file, `cards.lua`) and the apworld (the client changed). The seed from rounds 124 to 127 still works: no new seed is needed, only the new client. Close the Launcher and every client window first. Send the `[FFRAP]` lines of `UE4SS.log`. If the game crashes, send `Mods/FFRArchipelago/ap_trace.txt`, the crash folder, and the log before starting the game again.

## Open from round 128

- [ ] The builds: the log shows `version 0.63.2 (build 9e12a974)`, and the client `world version 0.32.2 (build 061daaa7)`.
- [ ] Custom scaling's six sliders: **AP: Enemy level (%)**, **AP: Enemy HP (%)**, **AP: Enemy power (%)**, **AP: Boss level (%)**, **AP: Boss HP (%)**, **AP: Boss power (%)**, each with its help text fitting. If you had Custom on before, Boss HP starts at your old Boss power value.
- [ ] Set Boss HP to 150 and Boss power to 50 and leave the page. The `scale:` line reads `strength custom .../150/50` and `bosses centre ... HP ...%, power ...%` with the two apart. In a boss fight (Libra) the boss has more HP but hits softer.
- [ ] Save cards (idea 11). Connect the client, then load your Archipelago save. The log has `save cards: slot N holds ... (Jones on archipelago.gg:38281)` with your slot name and server. Saves made before this build get their line this way, one load each.
- [ ] Open Load Game (from the title screen, and from System in game) and the Save screen. The Archipelago save's card has a gold line under the place name: **Archipelago: <slot name> on <server>**. Other saves' cards have none. Does it fit, and does it stay clear of the party portraits on the right? Send a screenshot. The log has `save cards: the Archipelago line on slots [...] of [...]`.
- [ ] Scroll the list up and down: each line stays on its own save's card.
- [ ] Save the Archipelago game to a new slot: that card gets the line too. Then save a game of your own over an Archipelago slot: its line goes (`save cards: slot N now holds another game`).
- [ ] `ffrap_cards` in the console lists the records; `ffrap_cards off` takes the lines away, `on` brings them back.
