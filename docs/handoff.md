# Handoff: where things stand (2026-12-01)

A note for the next agent picking up this work. Read `CLAUDE.md` first: it has the working rules, the release process and the lessons that each cost a round. This note covers what the last session did, what is open, and what to do next.

## State

- Branch `main`, clean, nothing pushed (the user pushes).
- Versions: world `0.33.1`, mod `0.64.1`, both already bumped for the v0.34.0 cycle. Do not bump them again until the user releases.
- Current builds: mod `5a1856ee`, apworld `9efabe96`. Get them with:

```powershell
python -c "import sys; sys.path.insert(0,'tools'); import package_release as p; print(p.mod_build(p.MOD))"
```

```powershell
python tools/build_apworld.py
```

- Tests: `python tests/run_all.py` (all pass at `72f7c46`). One fast-tick test in `tests/mod/test_main.py` (`assert shows() == [True]`, near the "fast tick reads a flip of Custom" section) failed once and passed on every rerun. Watch it; it may be timing-dependent.

## What the last session built

| Commits | What |
|---|---|
| `b7ac280` (round 136) | Espers (`include_espers`) and merchant ships (`include_merchant_ships`). |
| `a5fd92b` (round 137 part one) | Location names without continents (world map shinies and radar treasures read "World Map Shiny - <continent> - <place>"); no "(Vision)" suffix; Behemoth is a boss location again (flag 1260, his walkway); Lasswell's duel out; battle sprites for every boss; Byblos's sprite shifted towards the camera; sprite range 8,000; Adrastea's zone walk target cleared (`m_MoveTargetPoint`); reward pop-up font falls back to SystemText; welcome window lists the newer options; "Learned from the story" only in the log; logic: Ifrit and Shiva need the Airship, Ever Blooming needs Byblos, the islet ESE of Dragon's Maw needs both its bosses. |
| `37f7371` (round 137 part two) | Arena battles' first-time rewards as locations (`arena:<ID>`, with `arena_ranks`); Chamber of Arms awakened weapons in the pool (win rows give the stand-in); Alpherg and Sadalsuud added; Sanctissimus steles marked read on arrival (flags 617 to 620). |
| `15e2a19` to `72f7c46` (round 138, parts one to seven) | Shopsanity: `include_shops`, 534 slots. See below. |
| `a937860` (round 138 part eight) | Sell tab fix (`IsBuy` check and restoring recycled rows) and opt-in first-frame UI hook probe (`ffrap_shop instant on`). |
| Round 138 part nine (mod `5a1856ee`) | Shop `instant` hooks turned on by default; `ClearBuyItemSelect` `list` hook removes bought slots before list rebuild and re-whites `DA_ShopCorrectPriceTextData` after every purchase; opt-in `ffrap_popup instant on` probe for `WBP_DialogBox_C` AP item pop-ups. |

## Shopsanity: how it works now

- **Locations:** `shop:<shop>:<item>`, every slot of a shop open at story 8000 (`tools/gen_apworld_data.py`: `SHOP_MAPS`, `ITEM_SHOP_MAPS`, `COLOSSEUM_SHOPS`). The Colosseum's slots need Arena rank 1 (and later ranks per proof).
- **Stand-ins:** each slot sells a consumable its shop does not sell (`FFRArchipelago/Scripts/shops.lua`, generated), at a price ratio that keeps the slot's own price (`tests/tools/test_shop_standins.py` checks every price with float32). This avoids "Equip now?" and stat comparisons.
- **Detecting a purchase:** the save's `shop` list (`SaveData_ShopItem`: ShopID, ItemId, MaxOrderNum, CurrentBuyNum) records items with a limit. A slot's stand-in has limit 1; bought 1 with limit 1 is a new purchase. The mod sends the check, takes the stand-in back (`G.TakeItem`, `AddInventory` with -1), and empties the slot's table entry (ItemId -1, `G.ShopRemoveSlot`) so the next list build leaves it out. Once the shop closes, the record's limit goes to 2 (`HANDLED`) and the slot sells its own item again (`G.ShopListPatch`).
- **UI (fast tick, 0.1 s + instant hooks):** names replaced with coloured rows (`G.ShopNameColors` through `G.ColourBlock`, at most 3 new rows a pass); Held column "-"; the hover box made see-through or suppressed via `bAllowDisplayTooltip`; price colours (`DA_ShopCorrectPriceTextData`, Discount and Premium) set white as each shop opens and on each purchase (`ClearBuyItemSelect` `list` hook). Shop `instant` hooks are on by default.
- `ffrap_shop on|off|trace|instant [on|off]` toggles names, tracing, or the first-frame shop hooks; `ffrap_popup instant [on|off]` toggles the opt-in first-frame AP item pop-up hook probe (`CPP_BFL_Dialog:OpenDialog`, `WBP_DialogBox_C:SetDialogTag`, `OnUpdateMessage`).

## Open in-game checks

`docs/playtesting.md` holds them. The user tested round 138 part eight: Sell tab, hover hiding, and `ffrap_shop instant on` passed with no crashes. Part nine (`5a1856ee`) turns shop `instant` on by default, fixes the two purchase nits (prices returning to yellow and bought items moving to the bottom as Sold Out), and adds the opt-in `ffrap_popup instant on` probe. Round 137 checks (Behemoth, battle sprites, Adrastea, the reward font, the logic changes, Arena battles, Chamber of Arms, steles, Victoria's Shrine) are mostly still untested.

## Next steps, in order

1. **Verify round 138 part nine in game** (`docs/playtesting.md`, mod `5a1856ee`): confirm shop prices stay white after buying, bought slots vanish immediately, and `ffrap_popup instant on` rewrites AP item pop-ups on frame 0 without flashing `"You obtained the following:"` or crashing. Once verified in game, turn `popup` `instant` on by default (`G.POPUP_COLORS.instant = true`).
2. **Only if hooks cannot do it:** a small UE4SS C++ mod for the UI-heavy parts (it can pass `FSlateColor`, which crashes from Lua, e.g. `WBP_Money_C:SetTextColor`). Keep game logic in Lua. The user and the last session agreed **not** to mod the game's pak files: per-seed data must stay runtime patches, and pak modding means a UE 5.6 editor toolchain, more for players to manage, and breakage on game updates.
3. **Stage C.3:** hints bought with gil (`docs/roadmap.md`, idea 25).
4. **Decisions waiting on the user:** `final_boss_fragments`' default (still 14; the maximum is now 68, `len(BOSSES)`); Sephiroth's rule; whether the islet ESE of Dragon's Maw is reachable by airship (round 74 said yes, the user now says no; logic follows the user).
5. **Smaller leftovers:** Bahamut (nothing runs his first step: probe), Dabih (the Bow's pedestal: Chloe's event is no location), Victoria's Shrine greyed while fast travel works (round 117 rule; left open), Stage B.3 hosts.

## Gotchas from this session

- **Write edit scripts with the Write tool**, then run them. Bash heredocs collapse `\t` and `\n` (this bit several times again).
- **`main.lua` and `game.lua` are at Lua's 200-local limit.** New state goes on `state`, `G` or a table (`state.SOLD_GREY`, `G.SYSTEM_FONT`).
- **`seedCfg.radar` is a boolean;** the newer options (`arena`, `arms`, `espers`, `ships`, `shops`) are numbers.
- **The game's names have curly apostrophes** ("Knight’s Jacket"); generated names in `data.py` are ASCII. Match on-screen text against `data/game/items.tsv`'s names, not `data.py`'s.
- **Tables or assets the game reloads** lose patches (the price colour asset). Patch at the moment of use, or each time.
- `tools/gen_from_dump.py` rewrites every `data/game/*.tsv`; only `items.tsv` really changed last time (others only line endings: `git checkout` them).
- **Shop tests:** `tests/mod/test_game.py` (table patches, records, rows, tooltip, price colours) and `tests/mod/test_main.py` (purchase flow, shop open and close, fast tick); fakes for the shop functions sit near `G.SANCTISSIMUS` in `test_main.py`.
