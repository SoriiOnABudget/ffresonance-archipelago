# Ideas and to-investigate

A scratch pad for ideas that are not on the test plan yet. Each one lists what we already know, from logs, dumps and the installed mods, and what to find out.

The chapter-by-chapter progression (party, vehicles, gates, Visions, Espers) is in [docs/progression.md](docs/progression.md). The logic design built on it is in [docs/logic.md](docs/logic.md). Resolved and parked ideas (1–6, 13, 14, 16–19, 21, 23, 24, 26, 27, 29, 32–39, 42–44, 48) are archived in [docs/ideas_archive.md](docs/ideas_archive.md).

## 7. Enemy randomization

**Idea:** shuffle which enemies appear in each encounter, and maybe the bosses.

**Known so far:**
- Battles start from a table entry: FFRRandomizer's probe hooks `CPP_MapManager:Encount`, whose battle entry carries `battleGroupId`, `battleEventId` and `isEvent` (idea 3). FFRRandomizer already tells boss and event fights apart in the battle tables.
- FFRBestiary maps enemies to areas from the game data (`data.entries`, `mapArea`), so the encounter and enemy tables are readable.

**To find out:**
- Which data tables hold the encounter groups (the enemies in each `battleGroupId`) and the enemy stats.
- How to keep it fair: shuffle within a level band, or scale stats to the area.
- Story and event battles: scripted fights (Iron Giant, bosses) may expect a certain enemy and break if swapped. Start with normal encounters only.
- Whether FFRRandomizer already does some of this, and whether we should build on it or stay out of its way (idea 10).

## 8. Stat, weakness and resistance randomization

**Idea:** randomize enemy stats, elemental weaknesses and resistances, and maybe the party's growth.

**Known so far:**
- The save keeps per-enemy scan data (`unitList[n].analyzedElments{element}`), so elements are keyed per unit in the game data.
- `CPP_BFL_SaveDataUnit` has `GetBaseParameter`, `AddBaseParameter` and `IsAnayzedElement` (from `ffrap_functions`).

**To find out:**
- Which table rows hold enemy stats and element tables, and whether a row change applies at once or needs a map change. Chest rows applied at once (rounds 3 and 4), so data-table patching is a good first guess.
- The Libra / scan display: it should show the randomized weaknesses, or players learn wrong ones.

## 9. Music randomization

**Idea:** shuffle the music for each map and battle.

**Known so far:**
- The game's map data carries the BGM for each map (FFRSLib's notes on `MAP_DATA`: camera id, encounter group, battle stage, BGM, spawn points).
- The save keeps sound settings (`SaveData_Sound_BGMData`, `SaveData_Sound_SaveData`).

**To find out:**
- The BGM ids or cue names in `MAP_DATA` and the battle tables, and whether changing one changes what plays.
- Whether music can be swapped by table rows only, or needs a hook on the play call.

**From a tester (2026-11-26):** with cosmetics or music in the seed, a menu in game to roll them again or change them. The Archipelago page in the main menu (archived ideas 38 and 39) could hold it.

## 10. Conflicts with other mods

**Idea:** know where this mod can clash with others, say so to the player, and avoid the clashes we can.

**Known so far:**
- **FFRRandomizer** patches the same chest table (`CDT_MapGimmickTreasureBox`) that chest blanking changes. Every test plan says to keep it disabled.
- **Round 33: FFRRandomizer was on during a test** (the first round on the user's laptop, where it was still enabled), and it explained the enemy levels that made no sense.
  - It writes its whole plan again every 3 seconds (`CHECK_INTERVAL_MS = 3000`, through `LoopAsync`). Its 1.0.1 plan had 8405 changes: chests, shops, visions, enemies and bosses.
  - Its enemy shuffle gives a swapped-in enemy the replaced enemy's level, stats, EXP, gil, drops and steals (`ENEMY_SPOT_FIELDS`). Steel Bat fought in place of Nanochu (level 47), so Steel Bat's row read level 47, HP 4800. Metal Gigantuar fought in place of Thunder Gigas (level 45), so it showed level 45.
  - 1.5 seconds after our rescale changed 357 rows, it logged `Applied 2147 field changes`: our rescale was gone.
  - From one second after the save was linked to the seed, its count went 9, 693, 9, 693... every 3 seconds. That fits our chest blanks and its item shuffle writing the same chest rows in turn.
  - How to tell: `[FFRRandomizer]` lines in `UE4SS.log`, and `Mods/FFRRandomizer/Status.txt` with `state=applied`.
- **FFRBestiary** reads the same save state (slots, timestamps, visited maps). Nothing has gone wrong running it with this mod: it is a neighbour, not a known conflict. Its notes mention a start-up crash once, in its own code.
- **FFRSLib** adds entries to the System Menu data asset and hooks its view model. A title-menu entry (idea 6) works the same way on a different asset, so both should be able to live together. Two mods writing the same list at once could still clash.
- **ModSettings Lua mod (`Mods/ModSettings`, from FFR Modding Tools):** can crash the game 1 to 2 seconds after a map change when **Hint on map load** is enabled (round 77, `ac54844`). Happens with or without `FFRArchipelago`; the workaround is disabling Hint on map load or setting `ModSettings : 0` in `Mods/mods.txt`.
- **FFRS_QoL:** writes difficulty and encounter fields (`ExpRate`, `MoneyRate`, `MRPointRate`, `ap`, encounters). Mod 0.49.0's fast tick overrides its difficulty writes, and the README advises leaving its encounter rate at 1 and disabling its multiplier and encounter overrides.
- **FFR_MapMarkers and FFRBestiary:** one crash seen about 6 hours into a run after landing the airship with both active (v0.31.0 known issues / `docs/playtesting.md`); still being isolated.
- Any mod that edits the save while we skip the prologue, or that grants items, can confuse the per-save item count.

**To find out:**
- **A start-up check:** done for FFRRandomizer in mod 0.15.2. If `Mods/FFRRandomizer/enabled.txt` exists, or `mods.txt` has `FFRRandomizer : 1`, the mod logs a warning at start and shows it once when the first save loads. Other known clashes can go in the same place.
- **Shared tables:** patch them through one place. Offer a small shared helper, or agree on an order with the other mod authors.
- **A compatibility list** in the README: done (`README.md` now has a "Mod compatibility" section covering `FFRRandomizer`, `FFRS_QoL`, and `ModSettings`, kept updated as new clashes turn up).
- The other conflicts you have seen outside this project: which mods, and what happened.

## 12. The client inside the game

**Idea:** no separate client window. The player types the server, slot name and password in the game and connects from there.

**What is realistic:**
- **UE4SS Lua has no sockets.** The mod can read and write files, start programs and call the game's functions, but cannot open a websocket. That is why the client is a Python program and the two talk through files.
- **Option A, a UE4SS C++ mod.** UE4SS also loads C++ mods (DLLs). APCpp, the C++ Archipelago client library that several PC ports use, could be built into one and called from Lua. That is a real in-game client. The cost: a C++ build against the matching UE4SS version, websocket and TLS libraries, and more to fix when the game or UE4SS updates.
- **Option B, start the existing client from the game.** An in-game connect screen writes host, slot and password to a file. The mod then starts the Archipelago client without its window, using `os.execute` or the launcher with the component's arguments. The player never touches the client, but the Archipelago install is still needed. Generating seeds needs it anyway.
- **Recommendation:** B first, because it reuses the tested client and the file bridge. Then A, if the separate install is still a sticking point. With A the connect screen from B stays, and only what is behind it changes.

**To find out:**
- For B: whether the launcher can start our client with no window and connection arguments, and how to find the install folder (a setting in the mod's config).
- For A: whether APCpp builds against UE4SS's C++ template, and how big a release that makes.

## 15. A chest pop-up of our own, and no 1 gil

**Idea (2026-11-05):** today the mod rewrites the game's own pop-up a moment after it shows, and the chest still gives 1 gil. Better: the chest gives nothing of its own, and the player sees an Archipelago pop-up from the start.

**Why it looks this way now:** chest blanking gives 1 gil because that is the shape of the game's own gil chests (`ItemId -1, Money N`). An empty chest (`Money 0`) was never tried. The pop-up is the game's, so it shows the game's reward until the mod changes it.

**Ways to get there, cheapest first:**
1. **Empty chests (one in-game test).** Blank a row to `ItemId -1, Money 0` and open that chest. If it opens with no pop-up, the mod can show its own: a line in the item feed, or a pop-up drawn the way the feed is. Then the 1 gil is gone too.

   It might instead show "obtained 0", refuse to open, or not be marked open in the save. In those cases this way is out.
2. **Change the text before it is drawn.** Hook the call that sets the pop-up's message (`RichTextBlock:SetText`, if the dialog calls it through a UFunction, the way `ExecuteEntry` is called on the title menu) and write the Archipelago text in the same frame. The gil line is collapsed in the same moment. The player never sees the game's version, but the 1 gil stays. This needs a guard so the hook does not catch the mod's own `SetText`.
3. **An "Archipelago item" in the game's item table.** Add a row to the item data table at start-up (FFRSLib adds rows to its menu tables the same way), with the logo as its icon. Every Archipelago chest then holds that item, and its name is set per chest just before the chest is opened. Then the pop-up shows it natively, which is how many Archipelago ports do it. This is the biggest piece of work:
   - the item's text and icon,
   - the item landing in the bag (it would need removing),
   - knowing which chest is about to be opened, not just opened.

**Verdict:** worth one cheap test (way 1), when there is time. If chests can be empty, the rest follows from what the feed already does. If not, way 2 is a small, safe polish, and way 3 waits until long after progression logic.

**Round 79 (the user asked whether to probe this now).** Token Legacy showed the stand-in Potion because its check came after the game's pop-up had closed, not because of the widget. An own pop-up shown at check time would still come after a Potion pop-up. Way 1 is the one that helps every kind of check: with an empty reward row (a chest's `Money 0`, a quest's empty `ObtainItemList`) the game shows no pop-up of its own, and the mod shows its text whenever the check comes. Its test also covers quests: empty one quest's reward row and see whether the row still runs, completes the quest and moves the counter. Build 42898077 fixes the quest case without it (arms the pop-up from the counter's value before the reward). **Probe built (round 81, build 27ed563a):** `ffrap_empty chest|shiny|quest <id>|off` makes this map's closed chests, its shinies or one quest's reward rows give nothing. Chests are kept empty through chest blanking (`G.emptyRows`); the check logic does not look at the contents, so the checks still go out. **Round 81 result:** it works. An empty chest shows the game's pop-up with "0 gil", an empty shiny and an empty quest row (Rogue Rebel) show their pop-up too, and each opens or completes as normal with its check sent. Rogue Rebel gave nothing of its own and showed complete. **Built (after round 81, updated through v0.32.0):** chests and shinies give nothing in place of 1 gil (`24aa6c4`), though the game still shows "0 gil" underneath before the mod rewrites it. Quest reward rows left empty showed "You obtained a vision!" in round 84, so since round 88 (`8b979d5`, `d1437b9`) quest rows that would be left empty keep the stand-in Potion again (`docs/side_quests.md`, section 4). Radar treasures, boss rewards, and NPC gifts also keep the stand-in Potion, and the pop-up is still the game's rewritten `WBP_DialogBox_C` (so two checks arriving at once, such as a chest right after a boss win, can still show the game's own item on the second pop-up). In round 119, a story boss win (`boss:9012`, The Hunger) logged `chest pop-up for boss:9012: no chest pop-up on screen`, so story boss item pop-ups can still miss the rewrite while the item arrives in the feed (v0.32.0 known issue, queued for v0.33.0).

**Round 120 (the user):** many story bosses give no item, so maybe no pop-up came. But the mod gives the story bosses' shared win row (`Gim_EV_Majipot_Delete_02`) the stand-in Potion on their maps so that one comes, and in round 97 it did, with the item. The story boss line now says whether the row held the stand-in (`2 win (2 with the stand-in)`), and the next round asks what the pop-up said (mod build 3f446645).

**Round 122 (the logs):** the win row held the stand-in each time (`2 with the stand-in`), yet the mod has still not found a story boss's pop-up: Kolobos Ruins' win has no pop-up line, and a win on map 3060 logged `no chest pop-up on screen`. The next round asks what the screen showed (mod build 6e80d2ed).

**Round 124 (the user):** after The Hunger, nothing showed on screen, and the user takes that as right: the item comes in the feed. Adrastea's win was the same (`no chest pop-up on screen`). Story bosses need nothing more. Left of this idea: an Archipelago pop-up of our own (way 3), not planned yet.

**Round 138 part nine (mod build 5a1856ee):** added an opt-in first-frame pop-up hook probe (`ffrap_popup instant on`, off by default) hooking `CPP_BFL_Dialog:OpenDialog`, `WBP_DialogBox_C:SetDialogTag`, and `WBP_DialogBox_C:OnUpdateMessage` (way 2 above). When `SetDialogTag` sets up an `"obtained"` item dialog, the hook scans and rewrites it on frame 0 so chests, shinies, tablet shards, radar digs, quests, gifts, merchant ships, Arena, Chamber of Arms, and Aileen's forge can show `"You found:"` without flashing `"You obtained the following:"`.

**Round 144 (the user):** another player's 98-character item name ran out of the pop-up's frame. A long name is now broken at spaces into rows of its own (mod build e7f00185, to test).

**Round 138 part nine, tested:** the first chest was right; every later pop-up showed our text over the game's "0" line. The game uses the dialog again, and then `OnUpdateMessage` runs before `SetDialogTag`, whose Blueprint shows `Overlay_Custom` again; the `SetDialogTag` hook's forced restore then took our row out. **Part ten (mod build 8358013f)** keeps a pop-up whose message is still ours and hides its item line again (`G.ChestPopupRetag`). Part ten passed in game (2026-12-02): `instant` is on by default from the v0.33.1 tester build. When the testers find no pop-up that still flashes, this idea moves to the archive.

## 20. Trap items, banked until the next battle

**Idea:** trap items that hit the party: "Bad Breath" (random status ailments), and stat downs such as Deprotect (defence down) and Deshell (magic defence down). Status ailments end with the battle. So a trap that arrives on a map or in a menu is banked by the mod and fires at the start of the next battle.

**Known so far:**
- **The statuses, from the game's enums (`eUnitStatusCondition`):** Poison 1, Blind 2, Sleep 3, Silence 4, Paralyzation 5, Confusion 6, Stoned 7, Charme 8, Stop 9, Berserk 10, Doom 11, Slow 12, and the stat downs AttackDown 15, DeffenceDown 16, IntelligenceDown 17, MindDown 18, BreakDmgDown 19, BreakDmgTakenUp 20. There are 87 in all, buffs too (Haste 33, Regene 30).
- **Bad Breath is in the game.** It is skill `くさいいき` in `DT_SkillData` ("Bad Breath"), plus "Super Bad Breath" (`ちょ～くさいいき`). Its effect is row 1376 of `DT_SkillEffectData`: an `AddEffect` with a 50% chance that lasts 3 actions. Its `ParamList` holds 1023, 1027, 1028 and 1029, which look like the ailment effect rows it picks from.
- **A battle start can be seen.** FFRSLib hooks `/Script/mucha.CPP_MapManager:Encount` for field encounters.

**The design:**
- The apworld gets trap items and a `trap_chance` option (filler replaced by traps).
- The mod queues a trap (a new item kind `trap`) and keeps the queue in its state file, so a restart keeps it. At the next battle, once the party's battle units exist, it applies each banked trap and says so in the feed ("Bad Breath! Poison, Blind").
- Traps never fire in a story battle with a fixed party, or in a boss battle, if that can be told apart (a setting).

**Probe results (round 30, `ffrap_find` in a battle):**
- **No call adds a status directly.** `ffrap_find AddStatus` found only the class `CPP_ContFxAddStatusCondRegist`.
- **The game adds statuses through continuous effects.** `CPP_ContFxAddRandStatusCondition` adds a random status (which is what Bad Breath does), and `CPP_ContFxCureStatusCondition` cures one. `CPP_ContEffect.GetStatusCondition` reads an effect's status.
- **Units read their statuses** through `CPP_UnitParameter`: `GetStatusConditionList`, `HasStatusCondition`, `GetStatusConditionEffect`. `CPP_VM_UnitParam` has the same for the UI.
- **Battle units can be found** through `CPP_BFL_Battle`: `GetBattleUnitByUnitId`, `GetBattleUnitListByRelation`, `GetBattleUnitParameterByUnitId` and others. `GetStatusConditionList` is there too.
- There is a debug call, `CPP_DBG_BFL_Battle.DBG_ShowStatusConditionResistances`. The debug battle menu (`DT_DebugMenu_BattleUnit`, 38 entries) may have a "give status" entry to copy.

**To find out (round 31):**
- The parameters of those calls: `ffrap_functions CPP_BFL_Battle CPP_UnitParameter CPP_ContFxAddRandStatusCondition` in a battle.
- How to start a continuous effect on a unit: through a skill (Bad Breath's effect 1376), or by making a `CPP_ContFxAddRandStatusCondition` and adding it to the unit.
- Whether a status set at the very start of a battle is cleared by the battle's own setup.

## 22. A welcome window on an Archipelago new game

**Idea (round 37, 2026-11-08):** a dialogue window when an Archipelago new game starts: a short welcome to the mod and some tips. Planned for v0.33.0 ([docs/roadmap.md](docs/roadmap.md), milestone 1).

**Round 115:** the game's own dialog windows can likely show our text: rows of `DialogBoxInfo` in `CDT_DialogBox`, opened by tag through `CPP_BFL_Dialog` (idea 54). The user wants the window to cover the start's move.

**Round 117 (the dialog probe):** `CPP_BFL_Dialog.OpenDialog(InTag, InParent)` opens a row by its tag, with `IsDialogActive()`, `CloseDialog(InIsImmediately)` and `BindToDialogClose(InDialogTag, InDel)`. A GameplayTag cannot be made up, so the window is an existing row with its `Message` written first and put back after. `Map_FastTravel_CanNot` (`UI.Dialog.Box.Map.FastTravel.Prohibited`, an OK button, no message of its own) is the first to try. Since round 116 the start holds move input, so the window is not needed to cover the move.

**To find out:**
- Which of the game's own windows can show our text. The game's dialog rows are the first to try (idea 54), then the notices and tutorial windows (idea 8's notes on `CPP_WBP_ChatNotice` and the quest notice).
- When to show it: after the reload on the world map, once per save, and not while the item feed is busy.
- What to say: how to connect the client, what the airship and continents do, and where the checks are.

**Built in round 130 (mod build 14e1934e):** the game's own dialog, borrowing `Map_FastTravel_CanNot` (OK only, no message of its own): our text goes into its `Message` before `OpenDialog`, and is emptied once no dialog is open. It opens about a second after the new start gives move input back, and with `ffrap_welcome`. It says the slot name, the goal, the scaling and continents lines for the seed, and where the Archipelago entry is. To test in game: the call itself, the fit, and the game's own fast travel window afterwards.

**Round 130 in game: passed** (the window, OK, the game's own window afterwards, and the new game). **Round 131 (mod build e12b7a1f, apworld build f487fd9c, the user):** the text is the seed's own settings, not what every seed has: the goal and what the tower's top needs, what is shuffled or vanilla (party members, Visions, key items), and which optional checks are on (radar, Aileen's forge, side quests), with the Archipelago entry line kept. Later: Espers and the "sanity" options, once they are options. **Passed in round 131.** Round 132 (mod build b2010ab2): a blank line between the items, and the last line reads "You can check your settings and progress in the Archipelago menu." (the user). To test.

## 25. Making the run more than picking up checks

**The concern (round 49, 2026-11-09):** the game feels like exploration only: go to an area, get the chests, go to the next. Battles in between are mostly grinding. The user pictures something like FF4 Free Enterprise, where bosses are the real fun and your current setup is what makes each one a puzzle. The hard part is MRP, which needs battles. The likely answer is sliders: grind as much as you like, then turn encounters off until you want more (idea 18).

**Found off-line (round 49):**
- **Fights that need no story are already in the talk tables.** 210 talk rows start a battle through `encountGroupId`: 40 Arena, 24 Twelve Arms awakenings, 19 side-quest, 15 strong enemies, and the rest story. A battle group also has `battleFinishEventId`, so a win can run an event. So a row may be able to start any boss's group from anywhere. This is the likely way to bring story bosses back as fights on the map.
- **How a fight row works.** It is a Sequence row that plays a shared sequence (`SEQ_CommonEncount`) and names a group in `DT_BattleGroup` by number. `encountGroupId` is a plain int, so it is cheap to change.
- **How a win is seen.** The group's `battleFinishEventId` names the talk row to run after a win. Strong enemies use it: `StrEne_C01_Orge_Destroy` sets flags and gives the reward. The same row with our own flag would be a check. Lose and escape have their own fields.
- **What the story bosses carry.** Almost all have a finish event that plays a story scene (for example `C01_037_01`), and 33 have a scripted event inside the battle (`battleEventId`). These must be cleared or they would run story from the middle of an open world. Only one group moves the party after a battle (9059, the opening Iron Giant).
- Chests can have `battleFinishEventId` too (`MAP_GIMMICK_TREASURE_BOX_DATA`), so a monster-in-a-box chest is a pattern the game has.
- **The test is `ffrap_bossfight <group>`** (mod 0.35.0). It borrows the first Twelve Arms fight and its Victory row, and points the sanctum crystals at it.
- **Round 49: a claimed crystal is a different event.** After a claim, the crystal stands in an inner room (for example map 10231, the Sanctum of Cecil). It runs `Int_LegendEV_Retry_Start_NN_01`, which asks whether to revisit the vision. "Yes" runs `_02`, which goes back to the scenes. Mod 0.35.0 only changed the unclaimed crystal's rows, so the user got the old revisit. Mod 0.35.1 points `_02` at the fight too, so the question becomes "fight?". A yes/no before a boss is a pattern we could keep.
- **Round 49, second try: "yes" did nothing,** and touching the crystal again asked again. 0.35.1 made `_02` a Blueprint row with no Blueprint, chained to the fight. A guess: a talk event that starts as a Blueprint row does not play a chained row's sequence. The crystal skip only ever chains Blueprint rows to Blueprint rows. Mod 0.35.2 copies the game's own shapes instead: the question's "yes" branch goes straight to the fight row (as `12Arms_..._Choice` does), and an unclaimed crystal's opening stays a Sequence row that leads to the fight. It also logs `CPP_MapManager:Encount`, to tell "no battle asked for" from "asked for, but did not start".
- **Round 49, third try: still nothing, and `Encount` was never called.** So either no battle was asked for, or event battles do not go through `CPP_MapManager:Encount`. All three tries reached the borrowed fight row (`12Arms_01Sword_1stAwake_Encount`), so the fight row itself is the likely problem when it plays outside its own Twelve Arms setting. Its sequence, `SEQ_CommonEncount`, is in the game's patch pak (`FFRS-Windows_0_P`), which `dump_game` cannot read ("Couldn't find chunk"), so its director code is unknown. Its name table shows a director Blueprint with a custom event `IsMovie`. Mod 0.35.3 adds `ffrap_bossfight watch`: it hooks the talk event and encounter classes and logs which functions run, so one play-through shows where the chain stops. Testing group 9957 (the row's own Twelve Arms fight) tells the group apart from the place.
- **Round 49, fourth try (mod 0.35.4): no fight with 9957 either,** so the borrowed row is the problem, not the group. The watcher found little that helps: `CPP_TalkEventManager` has 3 hookable functions, `CPP_BFL_TalkEvent` 6 and `CPP_MapManager` 12. Only `OnFinishFade` ran around the crystal, once per talk. `PlayEvent` never ran. The useful finding: **a normal random battle never called `CPP_MapManager:Encount`.** A battle shows only as a move to map 20001. So the "no battle was asked for" of the third try meant nothing. The game's own event and battle code runs in C++ that UFunction hooks do not see.
- **Chests can be traps.** Every chest row (`MAP_GIMMICK_TREASURE_BOX_DATA`) has `IsTrap`, `battleGroupId` and `battleFinishEventId`: a monster-in-a-box. No shipped chest sets `IsTrap` (one row in the Grandshelt Castle dungeon names group 51, which does not exist). Mod 0.36.0 drops the crystal trigger and makes the closed chests near the player traps for the group, in the table and in the live chests' copies, as chest blanking does. If the engine still acts on `IsTrap`, a boss check could simply be a chest.
- **The game's own fight trigger, as a control (mod 0.36.1).** The user asked about an NPC on the airship instead. Spawned NPC pawns destroyed themselves or crashed (idea 16), and talking to an NPC is the same talk event chain that failed. The Twelve Arms pedestals in the Chamber of Arms (map 3290) are the shipped version: an interact trigger runs `12Arms_01Sword_Check` (a Sequence row with no sequence), which needs the Ancient Greatsword (10198) and flag 901 off, then `_1stAwake_Choice` asks, then its branch runs `_1stAwake_Encount`. The test changes only that last row's `encountGroupId`. If Siren appears there, retargeting a fight row works, and the crystal failure was our chain. `ffrap_bossfight sword` gives the Greatsword.
- **Round 49, fifth try (mod 0.36.1): it works.** The pedestal started the sword fight with 9957, and **Siren with 9013**. Both wins logged `boss test: WIN seen`, so the flag on the after-win row is a working check. A loss gave the normal game over (Retry, Load, Return to Title). So a fight row can be pointed at any boss group, and the crystal failure was our chain, not the fight row. Siren fought on her own stage.
- **But both wins ended on a black screen.** The after-win row was a Blueprint row with no Blueprint. The screen is faded out after a battle, and all of the game's after-win rows are Sequence rows. Mod 0.36.2 tries two Sequence rows: the Victory row with its own scene, and `choice_cancel` (a Sequence row with no sequence) with `quiet`.
- **Round 49, sixth try (mod 0.36.2):** the pedestal with the Victory row worked end to end: Siren, a win, the sword's victory scene (it said the weapon was upgraded, though no item was given), and back in the Chamber. **A chest started Siren too** (`IsTrap` works), but with `quiet` (`choice_cancel`, a Sequence row with no sequence) the screen stayed black after the win. So an after-win row needs a real sequence. Mod 0.37.0 makes `quiet` use `Gim_EV_Majipot_Delete_02`, the magic pots' short after-win scene. The chest's own check went out, but its pop-up was missed (the battle came instead).
- **Round 51: a chest in a dungeon started the fight again** (map 3000). The user lost, so the after-win scene is still unseen.
- **Round 52: a chest boss works end to end** (map 3000, `quiet`): the fight, the win (`boss test: WIN seen`), the magic pots' short scene, and back on the field. So a boss check can be a chest in any map with battles.
- **Round 50: a chest in a town did not start the fight.** In Grandshelt (map 2000) the trapped chest opened as normal and gave its item, with the default and the `quiet` win row both. In round 49 a chest in a dungeon (map 3050) did start Siren. So a trap chest likely needs a map where battles happen. Not proven.
- **What this means for the design:** a boss check can be an interact point whose own chain asks and then fights, like the pedestals. The Chamber of Arms has 12 such pedestals, and other "challenge?" spots may too. Next: find out whether the chain can be added to an interact point that has none, or whether the checks should borrow the game's own fight spots. Chests are now a proven second option: any chest can be a boss.
- There are 176 battle groups with a boss in them: 48 story chapter bosses by name, 15 strong enemies and 113 others.
- A boss's MRP is `ap` in its battle group, which the mod already writes. Boss wins could pay for most of a character's growth, so grinding becomes a choice.

**Round 59: [docs/bosses.md](docs/bosses.md) has the design.** 25 fights that still start by themselves are locations in world 0.17.0, and story bosses give Crystal Fragments for the tower.

**v0.30.0 to v0.32.0:** all 40 bosses (story bosses, cave masters, and optional bosses) are now locations giving both a shuffled item and a Crystal Fragment (`9edc8ae`), boss capability logic is in place (idea 29, `640712a`, `862f260`), enemy/boss scaling plus MRP retention were tuned in v0.31.0 (`a336275`, `1734ad6`, `19a087b`), and v0.32.0 shipped the item pool pass (2 Ribbons, 13 enemy-only accessories, `extra_magicite`, `early_healing_vision`) and `include_aileens_forge`.

**Ideas, the strongest first:**
1. **Boss fights as checks.** 40 story, cave master, and optional bosses are done; Twelve Arms, Arena, and non-Siren Espers remain untouched. Planned for v0.34.0, Stage B (2026-11-30): the Tier 3 leftovers and Tier 2, with Twelve Arms and the Arena each behind its own option. Round 133 surveyed them off-line (`data/game/event_fights.tsv`, docs/bosses.md section 4b). Round 134 built seven (Wave Lopros, Alluvion, the Emperor, Byblos, Dante, then Guardian and Lasswell on maps with a boss already); 48 bosses give a fragment. Round 134 also shows every story boss on the map: its sprite stands on its fight spot (a spawned sprite gimmick), and walking into it starts the fight (the user). Leg 1 of round 134 passed Wave Lopros, Alluvion and Guardian; Dante's teleporter stayed shut after his win, fixed in part sixteen (to test). Round 135 built the Arena behind `arena_ranks` (four ranks, each with a fragment) and seven Chamber of Arms fights behind `include_chamber_of_arms` (to test). Round 136 built five espers behind `include_espers`, with the Gaia Hammer in the pool (round 143: Siren no longer at the start with the bosses on, and with the espers on every summon but Bahamut's is an item, with Carbuncle's quest a location; mod build 44b36db2, apworld build 9d557b7d; round 143 played Carbuncle's quest as a location, and the summons as items passed in round 146; round 148 (the user): the game's "You can now summon" window is closed as it opens, and the Archipelago page lists the summons held, mod build 48dd59cc, to test), and two more Chamber of Arms fights that need the merchant ships (to test). Leg 2 (round 137) passed the Arena, the Chamber of Arms, the ships and every sprite met; round 137 made Behemoth a boss again (his walkway had no fight once Dante was a location), took Lasswell's duel out (his pawn could not be reached), and gave every boss its battle sprite (to test). Round 137 part two made each Arena battle's first-time reward a location (with `arena_ranks`), put the Chamber of Arms' awakened weapons in the pool with Alpherg and Sadalsuud added, and marks Sanctissimus's steles read on arrival (to test). Round 139 found Behemoth's walkway never matched (his row is in the actor's own `m_EventList2`) and fixed it (mod build 984260ca). Round 141: he started, but his fight needs its battle script (the Sworn Six's support hits); it is kept now (mod build 38cdba47). Round 142: the script's lines came but no support hits, which come from the story's guest, Alluvion (unit 1014); the fight row sets the guest now (mod build f5099ab8); passed in round 144 (the user beat him). The Colosseum's battle detail shows each battle's Archipelago item as its first-time reward, in its colour (round 142, to test). A plain win in Kolobos Ruins sent Fledgling Battle 1: Arena clears now count only in the Colosseum, and one seen elsewhere is set back. Round 142: that undid every real clear, as an Arena fight runs on its own map (5198); a clear there stays now (mod build f3581f94); passed in round 146. Round 146 (the user): ranks 3 and 4 were near unbeatable on normal/normal at level 45, as their units (levels 55 to 99) kept 1.6 to 9 times a story boss's HP. Round 147: Arena units take the lower of the boss curve's HP and one fitted to the story bosses with no level cap (mod build 27b74411, to test). Round 152 added Ignis 9023. Round 153 built Bahamut (with the espers, his summon an item), Gilgamesh's three fights and six character-quest bosses behind `include_quest_bosses`, Lazarov in Zoldaad Castle and Leviathan in Lake Dorr, with `ffrap_bossat` to place their zones; Evan waits for `ffrap_hosts` on the shipyard's top (mod build 1ae75cbc, apworld build e1c65197, to test). Round 153 (the user): Bahamut, the Chamber of Arms checks, Ignis and Leviathan's start passed; the summon window and the arms windows stayed, Leviathan's fight was black, and Lazarov was not on the balcony. The user: Evan is the balcony's fight, and Lazarov's comes right after him. Round 154 built Evan (9028) and Lazarov on the balcony map (5100) from its arrival event, back to back; Leviathan's battle stage loads on demand (passed); Ignis uses his second fight (9025, passed); Adrastea only from the ground floor (passed); the summon window closes (passed). Round 155 (the user): axed quest bosses, made all story bosses, cave masters, optional bosses, and espers always included with per-set priority toggles (`priority_bosses`, `priority_story_bosses`, `priority_espers`) and `shuffle_summons`, and fixed Chamber of Arms' popups to match `{Item1}` inside the victory sequence. Round 156 (the user): dropped Evan (`9028`, immune to damage outside his scripted duel) and moved Lazarov (`9029`) on map `5100` to `kind = "spot"` with battle sprite `415` at `(1384, 0, 102)` triggered via `CPP_BFL_TalkEvent:PlayEvent` (72 bosses total, 32 story; mod build `645e5fee`, apworld build `05c3d94f`); passed in round 156. Round 157: the sprites and Lazarov's spot run on the fast tick (0.1 s) and show 0.5 s after the field is up, and the sprites are destroyed while the field is away, as hiding them left them behind the battle (mod build `0b44554f`, to test). Round 158: Leviathan's fight was black again on a save loaded straight into Lake Dorr, as the game reads the stage row as the map loads; the boss stages now load on demand whenever a seed's save is loaded or expected, and a LoadMap pre-hook writes them first. Round 158 part two (the user) added Archwitch Fina (9037) as a spot fight on the Battlefield in Fina's Psyche (10042), battle sprite 416 (33 story bosses; mod build `44ea9ff5`, apworld build `bd759a82`); her sprite and the start of her fight passed in round 164, the win is still to test. Round 164 (the user): the priority toggles and `shuffle_summons` (rounds 155 and 156) and the sprites on the fast tick (round 157) passed. Round 162 (a tester): Behemoth was in logic with two continents as tier B, and could not be beaten at level 47; he is tier C at 49 now, with four in the party (apworld build `700b0faf`, to test).
2. **Bosses pay for growth.** Enemy and boss scaling and MRP retention are in (v0.31.0); dedicated bonus boss EXP and MRP payouts remain open.
3. **Bosses in a shuffled order.** Level sync makes any order fair. What you hold when you meet a boss is the puzzle. (Open.)
4. **Random objectives each seed.** Configurable static objectives (characters, visions, Crystal Fragments) are in (idea 24); random per-seed objective rolls remain open.
5. ~~**Hints bought with gil.**~~ Dropped (the user, 2026-12-07): gil already has good uses (consumables such as Mist Turbo Ethers), and shopsanity needs a lot of it.
6. **Traps and DeathLink** for multiworld spice (ideas 20 and 41). (Open.)
7. **Party slots as items.** Start with one or two slots and find the others, if the party limit can be changed. (Open.)

## 28. Character abilities as checks

**Idea:** party member abilities (Fire, Provoke, etc.) are locked until found in the multiworld. When characters level up and would normal get one or more abilities on that level, instead we would send checks to the server.

**Deferred to v0.35.0 (the user, 2026-11-30),** with 30 and 45: hundreds of locations need a filler design first ([docs/roadmap.md](docs/roadmap.md)).

**The user, round 133:** when abilities are shuffled, Lid's six Mechabo skills (from the Mechabo quests' rows' `AbilitySettings`) go in the pool too.

## 30. Libra options

**Idea(s):** Users have expressed interest in a "Librasanity" option, which basically means there's a check in the multiworld for scanning each enemy. This would introduce a bunch of extra locations, which would need lots of filler to be populated (gil, consumables, magicite, etc.). To help this out, I would want to introduce some supporting stuff:
- start with all characters knowing Libra
- all characters can learn Libra, either naturally or via AP items

Along the same lines, I would also want an option for players to start with all enemies already scanned. If this option is enabled, it would need to disable Librasanity though, otherwise the player would send out hundreds of checks immediately - unless we could set it up where the game needed to "see" the enemy to trigger the check. That's probably more work, but probably doable. Eventually I think I would also want an Enemysanity option, very similar where you get a check for each time you defeat a unique enemy.

**Deferred to v0.35.0 (the user, 2026-11-30),** with 28 and 45.

## 31. Shopsanity

**Round 71 (the user):** the merchant ships on the ocean, which the airship can visit, sell things such as Adamantite and the Ancient Tome. They could be locations that need the Airship. The game data has them as talk rows `GimEv_MerchantShip_01` to `_05` (`_Talk`, `_Buy_0N`, `_BuyAll`), found while looking at the ferry (round 67).


**Idea:** Each shop slot becomes an Archipelago location (see: Crystal Project, Cross-Code, ALttP, etc.) - you have to buy the item to trigger the send, afterwards that shop slot is removed (or replaced with its original vanilla item).

**Planned for v0.34.0, Stage C (2026-11-30):** probe how a purchase is seen and how a slot is rewritten, then the merchant ships, then the town shops, with hints bought with gil (25, item 5). Behind its own option, off by default.

**Round 135 survey (off-line):**
- **The merchant ships are five one-time purchases, each seen by its own flag**, so they can work as the NPC gifts do (a flag, a stand-in item, the pop-up). Each `GimEv_MerchantShip_Buy_0N` row takes the gil (`ConsumeItemList` ID -1), gives one item and sets its flag. The ships are `BP_MapGimmick_MerchantShip_C` on the world map (`Wld_GD`), each shown until its flag is on:

| Ship | uid | Price | Sells | Flag | Shown from story |
|---|---|---|---|---|---|
| 01 | 206 | 35,000 | Adamantite (20016) | 945 | 6010 |
| 02 | 205 | 40,000 | Ancient Cloak (11598) | 946 | 6100 |
| 03 | 199 | 45,000 | Ancient Tome (10598) | 947 | 7000 |
| 04 | 204 | 50,000 | Magicite Cryst (25002) | 948 | 7060 |
| 05 | 207 | 60,000 | a radar part (27008) | 949 | 8000, with the radar quest's counter 51 at 23 or more |

  All five are shown at story 8000, ship 05 only once the radar quest reaches it (it is a radar quest step, `quest_steps.tsv`). Buying all five sets flag 1450. Ship 01's Adamantite is a fourth copy the Adamantite work (round 134) does not count: logic never needs it, so it does no harm. Ship 05 is a radar part, so it goes with the radar treasures, as the Magi-tenna's gift does.
- **Built in round 136** (mod build 10aafa1c, apworld build 6aea14fc): `include_merchant_ships` (off by default) makes ships 1 to 4 locations. Each sale's row gives the stand-in in place of its item, as the NPC gifts' rows do, and still takes its gil. The check is the sale's flag. The ships sail, so the early pop-up finds the ship by its actor's name (`data/merchant_ships.tsv`) and reads its place live; it acts within 3,000 units, a guess the log line helps tune. Logic asks for the Airship only: it does not count gil. Ship 5 is left out (a radar part, shown only by the radar quest).
- **The town shops have no per-slot record.** `DT_ShopList`'s `MaxOrderNum` (3 or 5 on some items) is how many one order can take, not a stock that runs out. Seeing a purchase needs a probe: a hook on the shop's buy function, or the bag and gil before and after. That is Stage C's first probe.
- **Round 138 (off-line): the save does keep purchases.** `CPP_MuchaGameSaveData.shop` is a list of `SaveData_ShopItem` (`ItemId`, `ShopID`, `MaxOrderNum`, `CurrentBuyNum`), and `SHOP_ItemInfo` has `BuyCountLimit` and `Stock`. The Colosseum's unique weapons have `MaxOrderNum` 1, so it is most likely a stock limit after all. The plan (the user, 2026-12-01): every slot of a shop open at story 8000 is a location holding its own item, which goes into the pool, at the slot's own price. A slot keeps its item and price with a limit of 1, shows the Archipelago item's name in its classification's colour, and once bought the mod sends the check, takes the bought item back out of the bag, and puts the slot back as it was. A probe in the airship's item shop (snapshots before and after buying an X-Potion and a Potion, `ffrap_layout Potion`, `ffrap_find Shop`) checks this first.
- **Built in round 138 (world side only, apworld build 9f83f536):** `include_shops` (off by default) makes 534 slots locations, `shop:<shop>:<item>` (ID 9_000_000_000 + shop x 100,000 + item), named like "Town of Mitra Item Shop - Potion". The gear shops are those of round 73's `SHOP_MAPS`; the item shops are mapped by name (`ITEM_SHOP_MAPS`), leaving out early-chapter and story-stage lists. The Colosseum's four shops need Arena rank 1, and a slot tested on a later proof that rank too. The airship's needs the Airship; Dwarven Forge's are past Liquid Thunder on foot, Dilmagia's are not. The pool's cheapest filler (Potions first) still makes room for progression items, so some Potion slots' Potions are left out. **The mod does nothing with it yet: do not turn it on until the probe is done.**

**Round 151 (the user, 2026-12-07):** the option is `shopsanity` now, in a new **Sanities** option group, so players know it by the name the community uses. Later sanities go in the same group. Its docstring now says about 430 slots.
- **Round 138's probe confirmed it** (the airship's item shop): an X-Potion bought moved its record's `CurrentBuyNum` from 0 to 1. **Built in round 138 part two** (mod build 96dd23a6, apworld build 3b506ba8): the mod side, as planned above (to test). Part two's test worked; part four (mod build 1588e996) makes each slot sell a stand-in consumable at the slot's own price, so gear asks no "Equip now?" and compares no stats (the user), and names the purchase dialog (to test). Part eight (mod build ce186aed) fixes the Sell tab (`IsBuy` check and restoring recycled rows) and adds an opt-in hook probe (`ffrap_shop instant on`). Dump checks showed `WBP_Tooltip_Action_C:SetText` is an empty stub (its text is MVVM-bound), while tooltips come from `WBP_ActionEntryBase_C:BP_OnFocused` (`bAllowDisplayTooltip`) and `WBP_SHOP_TradeWindow_C:HandleChangeFocusedList`, and list rows populate in `WBP_SHOP_ItemData_C:SetOptionMenuEntryInfo`. Part eight passed in game (Sell tab, hover hidden, `ffrap_shop instant on`), and part nine (mod build 5a1856ee) turns shop `instant` on by default and hooks `CPP_VM_Shop_TradeWindow:ClearBuyItemSelect` so bought slots vanish immediately and prices stay white after purchases. Part nine passed in game (2026-12-02). Part ten (mod build 8358013f): another player's item reads "Rat's Clump of Hair" (the user), with only the item in its colour; the row's ScaleBox already shrinks long names. Shops passed with other players in round 139 (v0.33.1).
- **Round 141 (a tester; apworld build 5f42cd3b, to test):** Olderion's "Armor and Accessory Shop" was for sale nowhere. A town NPC opens a shop by `ShopEntry.ShopID`, and an ID over 10000 is a counter of several lists (`DT_VariousShopsList`); the 8000s armor and accessory lists are opened by no NPC. A slot is a location now only if an NPC opens its shop at the open start (`data/game/shop_npcs.tsv`): 434 slots, 100 fewer, with the Slums' shops (gone once Zoldaad is freed) out too.
- **Round 139 (mod build 984260ca, to test):** a purchase writes no "Bought ..." feed line (the user: "Received" or "Sent ... to ..." already says it). The merchant ships' offer lines name the Archipelago item, with the player's name for another player's ("Got me Rat's Clump of Hair here! Yers for 40,000 gil!"), from `DT_GimEv_MerchantShip`'s rows 004 to 007; the game's own line comes back on a save not linked to the seed. Passed in round 142; the item's name is now in its colour in the talk window (mod build f5099ab8). Round 143: ship 4's was coloured, but ship 2 showed the game's own line; round 144 swaps the game's line for ours in the talk window too (mod build e7f00185, to test).

- **Round 163 (the user's Discord group):** `shop_price_min` and `shop_price_max` (500 to 5,000 by default since round 168; round 163 had 100 to 2,500, round 164 500 to 10,000, round 165 500 to 7,500) set each slot's price at random, and `restock_shop` (on by default) can stop a bought slot selling its own item again; with it off, boss logic counts shop gear only once received (mod build `7a86c925`, apworld build `553a4ddf`). Shops with no restock passed in round 165.
- **Round 165 (the user):** `starting_gil` (5,000 by default) is the new game's gil, written into the NewGame row in place of its 1,000 (mod build `8e296c19`, apworld build `01fa457b`, to test).
- **Round 147 (the user):** with `arena_ranks: 2`, the seed needed a rank 3 clear for an item in the Colosseum's shop. A Colosseum slot behind a rank past `arena_ranks` now holds only filler, with no new option (apworld build e9f9e585, to test).

## 41. Deathlink

**Idea**: when the user's party falls in battle, send out a deathlink to the multiworld. Similarly, when a deathlink is received from the multiworld, the party falls.

**Look into**
* What happens if the player is not in a battle?
  * bank until next battle? Inflict death on all party members?
  * what happens if you enter a battle with all party members in death status?
* What happens if the player is in a cutscene or shopping?

## 45. Quest second rewards, and stat bonuses as items

**From the user, 2026-11-19 (round 97).** A quest with two rewards gives both as Archipelago items, to make quests worth doing. Leave out the stat bonuses, unless they can be items too.

**Built (round 98, build 22b9afbc, v0.30.0 `0662c63`):** 17 quests give a second reward (8 gil, 2 an item, 7 a vision), and each is a location of its own, `quest2:<id>` (docs/side_quests.md, section 6).

**Round 106 (mod build 5f911663, shipped in v0.32.0 `c2e8b3a`):** the pop-up's two names touched (the user). The second now has 10 px of space above it.

**To find out (stat bonuses only; second rewards and pop-up spacing shipped):** what writes a character quest's stat bonus ("Attribute Bonus: Fina" in the Rewards list, an ID 0 entry). If it is a field of the reward row, a stat bonus could be an item the mod applies when it comes in. Not looked at yet. Deferred to v0.35.0 with 28 and 30 (the user, 2026-11-30).

## 46. Supporting custom vision mods

**Idea:** Many users have asked for the ability to use custom visions in the AP mod. I haven't looked into how custom visions are done in-game and what sorts of data tables they manipulate, so I don't know how feasible this is technically. We'd also need to think through how this could work functionally in the game. Without having dynamic custom locations, I'm not sure that we could support more than the base number of visions that FFRS has. I do think (and users have suggested) that we could possibly just take the user's full list of available visions (base + mods) and put them into the pool, either with amount caps (pool of 50 total visions gets truncated to 26 for the final available pool), or possibly sacrifice some filler for others. I lean towards truncating to 26, but open to exploring other options.

**Research:** I believe most custom visions are created with https://github.com/FFBE-JP-Translation/FFR-Vision-Studio, though I'm sure there are other methods. An example of a custom vision mod: https://www.nexusmods.com/finalfantasyresonance/mods/321
## 47. A PopTracker pack

**From the user and a tester, 2026-11-22.** [PopTracker](http://poptracker.github.io/) is a map-based tracker with Archipelago auto-tracking. Players like it for the overview a map gives. On the list, not a priority ([docs/roadmap.md](docs/roadmap.md), milestone 4).

**Known so far (PopTracker's PACKS.md and AUTOTRACKING.md):**
- A pack is a folder or zip: `manifest.json`, `scripts/init.lua`, JSON for items, locations, maps and layouts, and the images.
- Logic is rule strings in the locations' JSON: comma-separated codes are AND, array entries are OR, `item:3` is a count, `$func|arg` calls the pack's Lua, `@location/section` reuses another location's rule.
- Map pins are `map_locations` with x and y in the map image's pixels.
- Auto-tracking: the variant's `ap` flag, then `Archipelago:AddClearHandler` (gets slot data), `AddItemHandler` and `AddLocationHandler`. The pack maps Archipelago's ids to its own codes itself.
- Universal Tracker already rebuilds our logic from slot data (round 72), so players have a logic tracker today, without a map.

**To find out:**
- Map images: the world map, and one picture per town or dungeon, or one pin per place with its checks as sections.
- Pin positions: `data/game` has x and y for chests, shinies and radar treasures. A script can turn them into image pixels, as the location names (idea 34) use them.
- Generating the pack's locations and rules from `data.py` and the apworld's rules, so the pack does not drift from the logic. Boss rules (`boss_logic.py`) are the hard part: they count party, visions and Magicite, which suits `$func` rules.
- The options that change the location list (`include_side_quests` and the like), read from slot data in the clear handler.

**Order:** after idea 40, side quests on by default, and the last location renames, so the pack is not rebuilt each round. `data/location_names.tsv` names are all filled (the last three, the Research Center Ruins lab key card shinies, in round 133).

## 49. Standard or custom scaling on the Settings page

**From the user, 2026-11-22.** Bring back the custom scaling sliders of round 102, but on the Settings page next to the strength, not on a tab of their own. A toggle picks Standard or Custom. Standard shows the presets and hides the sliders. Custom shows the sliders and hides the presets. Standard is the default. Roadmap milestone 1 (v0.33.0).

**Decided (2026-11-27):** ideas 49 and 56 build together on the Settings tab. In `Standard` mode (`Custom scaling` off), Enemies and Bosses get separate On/Off switches and separate `Casual`, `Normal`, and `Expert` presets. Turning `Custom scaling` on hides the presets and shows the five enemy/boss sliders (`elevel`, `ehp`, `eatk`, `blevel`, `bpower`), seeded from the active presets.

**Known so far:**
- Round 102 (`891e70d`) had a preset slider (A, B, C, Custom) and five Custom sliders on a third tab: enemy level, enemy HP, enemy Attack, boss level, boss power. `ffrap_set elevel|ehp|eatk|blevel|bpower <percent>` set the same. The sliders worked. Round 103 (`19a087b`) took the tab out, as a curve of each tester's own would make reports hard to compare. The `battle: won` line names the preset, so a report shows when Custom was on.
- An on/off row works on the page (the encounters and scaling switches). Every radio button table in the game is in use (round 52), so the toggle is a switch row ("Custom scaling"), not a two-choice row.
- Our rows are taken off the page when it closes and added again when it opens, in reverse order so they keep their order (round 103). The page also checks the tables at each tick while it is open (round 88).
- A Custom curve is flat: one percent per slider. Standard ramps each value from party level 5 to 25 (`SEED_SCALES` in `main.lua`). The sliders could set the level-25 end, with the ramp kept.

**To find out:**
- Whether rows can be added or taken off while the page is open, so the page changes the moment the toggle flips. If not, hide the rows (`ESlateVisibility` Collapsed) or show the change at the next open, with a help line that says so.
- Whether the game's row list keeps a hidden row's focus slot, so a gamepad does not stop on a row it cannot see (idea 39 has the gamepad scroll problem).
- Where the sliders start when Custom is first turned on: the current strength's numbers.

**Built in round 125 (mod build 8a217013), with idea 56:** a **Custom scaling** switch. Off (the default), the page has the two strengths; on, it has the five sliders in their place. Each slider is its value at party level 25 and up, and the ramp below keeps the strength's shape. The rows change at the next open of the page (a row is in the table only in its mode); the help text says so. While Custom is off, the mod writes the strengths' values into the sliders' save entries at each open, so Custom starts from the curve in force. To test in game: the rows at each open, whether the page changes without a reopen, the gamepad, and the curve (docs/playtesting.md).

**Round 125 in game:** passed, but the rows changed only after the player left the page and opened it again (the user: "not a great experience"). **Round 126 (mod build 7621a6db):** all rows stay in the table while the page is open, the other mode's hidden by ShowType, so a flip writes only ShowTypes. With `ffrap_apmenu live on` (a test switch) the page builds its list again at once: the tab widget selects the Seed tab and back, and the cursor goes back to the Custom row. To test: that, and whether a player's own tab switch already shows the rows. If live works, it becomes the default and the help text loses "Open this page again".

**Round 126 in game:** both worked, but a flip took 1 to 3 s: the mod read it on a 0.5 s tick and wrote the rows on the next. **Round 127 (mod build 835b0b16):** live is the default, and the fast tick (0.1 s) reads the switch and writes the rows in one pass. A hook times each switch press, so the log shows the delay that is left. **Passed in round 127** ("Works perfectly now").

**Round 128 (mod build 9b13ca59, the user):** enemies and bosses get the same three sliders, level, HP and power (Attack and Intelligence). Boss HP is new; Enemy attack is now named Enemy power. To test.

## 50. The field character follows the party leader

**From the user and a tester, 2026-11-22. The user had this idea before, but it was not written down.** On the field the player is always Rain. With `shuffle_party_members` the starting party can be anyone, so the field character could be the party's leader.

**Known so far (from [Change field Leader](https://www.nexusmods.com/finalfantasyresonance/mods/124) on Nexus, version 1.1, read 2026-11-22):**
- It is a UE4SS Lua mod (`ChangeLeader`), with a pak (`000_FFRS_AnimTiming_P`) that fixes diagonal walk animations. F6 or holding L3 changes the field character. It is based on YeOldeTreeStump's FinaLeader script.
- It changes the field look only. Rain comes back for cutscenes and story events it detects, and the chosen character returns after them and after map changes. It has a 2-second cooldown between changes.
- A "Party Members Only (Experimental)" version cycles only the current party and follows party changes. The page says this version may still crash now and then.
- Known gaps: some characters have no ladder climb animation, and some have diagonal movement glitches.
- **Its permissions:** use of its files, changes to them, forks, and changes made with generative AI all need the author's permission first. So we may not take its code. We can find the method ourselves with our own probes, or ask the author.

**Ways to do it:**
1. Compatibility only: test our mod with its Party Members Only version and list it in the README (idea 10). In an Archipelago seed that version already follows our party. Cheap.
2. Our own: the field character is the party's leader, and the swap happens on its own (no key). This needs our own probes: what the field pawn is made from, and how the game plays as Fina in her own story parts.

**To find out:**
- Whether their mod and ours conflict. Our mod checks the pawn's class (`BP_MapUnit_Player_Field_C` on the world map) before it trusts a world-map position (round 69). If the swap changes that class, the airship position and the gate crossings could break.
- Off-line, before a probe: the player pawn Blueprints and any data table that ties a unit to a field mesh and animation set (`dump_game structs` and `assets`).
- How cutscenes find Rain. A scene that looks for Rain's actor may break if the field pawn is someone else. Their mod puts Rain back for scenes, so this risk is real.

## 51. Key items the game still gives, or never gives, at the open start

**From the user, 2026-11-23 (after round 107's Throne Room Key fix).** With `shuffle_key_items` off there is the opposite problem: no way to get the Dungeon Key, so Zoldaad Dungeon's cells never open. Look at every key item and the story triggers that give it.

**Found off-line (round 107 audit, `tools/key_audit.py`; the table is in docs/logic.md, section 8b):**
- The Dungeon Key is only a drop from the soldier in battle group 9096, whose trigger needs story 4180. With key items off, its six locations can never be checked.
- The Cabin Key is given free by the man in front of Sian's inn once the cabin door is tried. With key items on, the cabin chest opens out of logic.
- The merchant ship sells the High-Power Generator once 23 radar treasures are found. With radar treasures on, this may open tier 3 early (to check).
- The Proofs of Victory gate no location: they only open Colosseum shop stock.
- With key items off, the Throne Room Key and Cabin Key chests could be in logic behind the game's own givers, not filler only.

**Built in round 108 (mod build 4e6c553b, apworld build 937b4b93):** all of them (docs/logic.md, section 8b). The Generator needed no change. To test in game: the Cabin Key man, the Dungeon Key given in the dungeon, and the spoiler log with key items off.

**Found with it (a tester, round 108):** a quest scene ("The Tide from the Sky") visits Grandport, which made it a fast travel place with Lanzelt locked. The mod now marks every map of a locked continent not visited. Other scenes that move the player to another continent would be caught the same way.

**Round 154 (the user, round 153):** with `ffrap_lock off`, Mysidia was greyed out on the Map screen after Victoria Revivified. The rule took places on a locked continent off the map even with the locks off. It now does so only while the locks are on (mod build e66d34aa, to test).

**Round 112 (testers, v0.31.1):** Token Legacy's last step is past the Throne Room Key's door, and Errand's End follows it. Both need the key now; a quest that starts after another takes its keys. Beyond the Blue needs a party of 4. Grandport's vision Moogle flag (144, round 107) made every Moogle play Grandport's scene: its flag 145 is set too (mod build 5d54d782).

**Round 118 (the user, shipped in v0.32.0):** the key-item fixes (`1dc94ca`, `dc2aaaf`, `01982db`) shipped in v0.32.0: with key items off, the Dungeon Key is given in Zoldaad Dungeon and the cells open, and the radar goes quiet once every reachable treasure is dug. Left of this idea for v0.33.0: the two radar findings below.

**Round 117 (the user, round 108's radar check):** the radar goes quiet when its treasures are dug, but Lid says the radar stopped finding treasure while some are still to find, likely when the last treasure in the game's order is dug. And a Progressive Radar received while flying turns the radar on at once, but its treasures can be dug only after a map change. Both to look at for v0.33.0: Lid's line is likely a chat or talk row with a radar counter condition.

**Round 120 (found off-line, mod build 3f446645):** Lid's line (`SubEv_C05_TreasureRadar_10_0n`) follows the dig rows of treasures 5, 9 and 13, the last of each tier in the game's order. 5's and 9's need step 30 and 40, which the mod holds, and 13's needs nothing. Each of the three rows now goes on to the line only while its dig would leave nothing the radar can find (`G.RadarLidLines`). To test in game. The dig points are `CPP_MapPingerPoint` actors with an `m_FlagCondition`, and the pinger keeps an `m_PingerPointList`, most likely made at the world map's load: that is the likely reason a radar received in flight works only after a map change. Next: `ffrap_inspect CPP_MapPinger` before and after a Progressive Radar arrives in flight, for the list's size and the pinger's functions.

**Round 122 (the user):** Lid spoke after the first dig, and none of her lines are wanted in flight. Dig rows 1, 14 and 15 go on to her step-20 scene (`SubEv_C05_TreasureRadar_05`), and 5, 9 and 13 to the "stopped" line. **Built (mod build 6e80d2ed):** every dig row's next entry is turned off (`G.RadarLidLines`). Left of this idea: digging right away when a radar arrives in flight (the pinger probe).

**Round 124 (the user):** passed. Lid said nothing after any dig, and the radar went quiet once all it could find were dug. Still left: the radar received in flight.

**Round 133 (mod build aa8f6f0b):** the probe, `ffrap_radar [label]`. It logs each pinger's point list by uid, the point storage's lists (`CPP_MapPingerPointStorage`), and each point's condition, hidden state and collision. Taken in flight before a Progressive Radar arrives, after it, and after a map change, it shows what the game does not refresh. In the v0.34.0 test plan.

**Round 133 result and round 134 (mod build cc68db17):** the probe showed every point `hidden true` before and after a radar arrived in flight, and points 1 to 5 `hidden false` after a map change: the game sets a point's hidden state only at the world map's load. The mod now shows a hidden point whose condition holds, on each radar tick on the world map (`G.RadarShowPoints`). To test.

**Also round 108 (a player):** in the game the radar goes quiet once every treasure it can find is dug, until the next part. The mod kept it pinging, as it held the found count in the band. Now the count goes 2 past the band once the level's tiers are all found (docs/playtesting_archive.md, round 108).

## 52. A new game with no prologue (the new start)

**From a tester, round 109.** With autosave off in the game's Options, the prologue skip never ran: it waits for the first autosave, to have a slot to save into and reload from. The seed's save played the prologue and chapter 1, with Rain at level 55 and the Earth Shrine boss fight coming back over and over (docs/playtesting_archive.md, round 109). The user does not want to make players turn autosave on, and wants the Archwitch Fina part gone too.

**Found off-line:** the new game's first map is `CPP_GameSettings`'s `GameStartSettings.TransitionMapId` (10040 in `DefaultProject.ini`), and the new save is built from `DT_InitGameSaveData`'s `NewGame` row (party, units, flags, story). The opening is map 10040's startup event at story 1000. This is the new lead that archived idea 2 (the opening's input lock) waited for: with no opening, there is no lock to keep.

**Built in round 109 (mod build 6a25a245), behind `ffrap_newstart on`:** the title entry points both at the arrival before the new game begins, and puts them back once the new game is in. The rest of the skip goes into the save in place. Then the mod tries `MapTestStartByLoadSaveData` to load the map again from the save in memory, or moves the player to the arrival on foot.

**Round 109's test (the user):** the game reads both at New Game. No opening, the party and menus work, and a plain New Game after it is vanilla. The new game stands where the world map puts one (south of the Earth Shrine). `MapTestStartByLoadSaveData` loads slot 0, another game, so it is gone. Rain's armor and accessory were in the bag, not on him. The user wants the start on foot by the starting continent's town for every seed, with the airship parked there.

**Built in round 110 (mod build d0634fd8):** the player and the airship are moved to the arrival in place, and moved again once if the player is found below it. The starters wear the `NewGame` row's gear.

**Round 110's test (the user): every check passed**, with autosave off too. One nit: the Active Time Chat "Thoughtful Resolve" (ATC11) played at the start. The game's new save holds it waiting for Lasswell, who is in a new start's party from the first frame.

**Built in round 111 (mod build 2a01167a):** the chats wait for a unit not in the party until the start has marked them all played. The new start is on by default.

**Round 111's full run (the user, v0.31.1):** the start, the chats and the run to the Crystal Tower's top went through, with no crash. The user's airship came up near Zoldaad on a Dirnado start: the game spawned the actor elsewhere and wrote that place over the park when the player left the world map. Round 112 (mod build 5d54d782) moves it to the start the first time it is on the world map after it came, and round 113 parks the save there again.

**Round 118 (the user):** a seed that starts with the airship had none at the start until a map change. The game places the airship at the first map load, before the mod parks it in the save. Every start on foot is an airship landing point, so the start now points `DT_MapAirShip`'s `initSpawnPointId` (9000, no point) at the start's landing point for that first load (mod build 2a4f7fce). It works (round 119): the game placed its airship by the landing point at the first load, and the move put it at the arrival.

**Shipped in v0.32.0 (`c9588fc`):** the direct open start is live. Left: take out the old autosave prologue skip fallback (still present with `ffrap_newstart off` or before a seed is heard) once v0.32.0 playtesting settles.

## 54. A start that cannot go wrong

**From the user, 2026-11-26 (round 115).** Rain froze at the start: the user walked while the new start moved him to the Town of Sian, and had to start again. Can the start load while a window is up (idea 22)? Can a new game be refused while the client is not connected? Make the opening hard to break.

**Known so far (docs/playtesting_archive.md, round 115):**
- The freeze came with the mod's second move, which moved a walking player back to the arrival. That check was for a player who fell through an island not loaded yet, but it also fires once the player walks 300 away.
- A new game stands at point 0 of the map: on the world map that is the Earth Shrine. `GameStartSettings` has only the map id.
- The game's dialogs are table rows opened by tag (`CDT_DialogBox`, `CPP_BFL_Dialog`). The mod's Lua runs on the game thread's tick, and that tick goes on while a window is open: the chest pop-up is written while the game's own pop-up is on screen. The world goes on loading too. A dialog takes the input, so the player cannot walk while it is open.
- With no client running, the mod still holds the last session's seed from the old `ap_in.txt`. The Archipelago entry then starts the last seed's start.

**Ways to do it, cheapest first:**
1. **No second move for a walking player, and no walking during the move.** Move again only when the player is below the arrival (the case it was for). Hold move input (`SetIgnoreMoveInput`, the engine's own) from the save's arrival until the player stands at the arrival on the ground, and let it go after that, on a time limit, and on leaving the game. No probe needed. If a freeze still comes, `ffrap_input` and `ffrap_input fix` tell what holds it.
2. **The client's heartbeat.** The client writes `ap_alive.txt` (one line: the time and the session) every few seconds while it is connected to the slot. The mod reads it at the title. With no live client, the entry reads "Archipelago (connect the client)", and choosing it starts no seed's start. This also ends the stale seed above. What the pre-hook turns the choice into needs a test: an unknown type, or the game's dialog (way 3) with a "connect the client" line.
3. **The welcome window over the move.** One probe for the dialog calls' parameters (`ffrap_functions CPP_BFL_Dialog CPP_DialogManager`). Then reuse a row with an OK-only choice: write our text into its `Message` while it is open and put it back after, as the Options rows are kept. GameplayTags cannot be made up, so the tag is an existing one. The window opens when the save is in, the move runs under it, and the player closes it. Way 1 stays as the guard.
4. **No move at all.** Move the world map's point 0 (`BP_MapTransitionPoint_C`, `m_PointID 0`, in `Wld_GD`) to the arrival before the game puts the player there, so the game loads the right island and places the player itself. To test: whether the game reads the point's place at that moment, and whether the mod can reach the point first (a map load hook or the first tick). Behind a test command, with the move as the fallback.

**Order:** 1 and 2 first (no probe for 1, a small client change for 2). The probes for 3 and 4 in the same round.

**Round 116 (mod build 517a874b, world build e0989726):** ways 1 and 2 are built. The second move is only for a player below the arrival, and move input is held until the player stands at the arrival (10 s at most). The client writes `ap_alive.txt` every 2 s while connected; without it the entry is labelled "New Game (Archipelago: connect the client)" and becomes Load Game. The probes are `ffrap_functions CPP_BFL_Dialog CPP_DialogManager` (way 3) and `ffrap_point0 on` (way 4). To test in game (docs/playtesting.md).

**Round 117 (the user tried round 116's build, shipped in v0.32.0):** ways 1 and 2 work and shipped in v0.32.0 (`c9588fc`). Rain could not walk until he stood at the town; one move each time. The entry read "connect the client" and opened Load Game with the client closed, and started the seed with it connected. The label changes only when the title screen is made again. Way 4 does not work: point 0 moved to the arrival before the pawn came, but the game still put Rain at the Earth Shrine, so it places a new game from its own data. The probe is taken out. Way 3's calls are known (idea 22); the window is no longer needed for the move. What is left of this idea for v0.33.0: live refresh of the label while the title screen stays open.

**Built in round 120 (mod build 3f446645):** every title check (3 s), text on screen that reads the other Archipelago label is rewritten to the current one (`G.RefreshTitleLabel`). The choice itself already followed the client live. To test in game; once it passes, this idea is done.

## 55. A stutter like a heartbeat

**From testers, 2026-11-26 (round 116).** One player had a constant stutter "like a heartbeat"; another had none. The user feels it on their laptop and not on their desktop. A player also had lag in Dragon's Maw.

**Known so far (docs/playtesting_archive.md, round 116):**
- The mod's loop runs every 0.5 s on the game thread, and the chest pop-up check every 0.1 s. A run's work all lands in one frame.
- `FindAllOf` and `FindFirstOf` go through every object in the game. The shiny scan searched every map gimmick each second; since round 116 it searches only the field items.
- Since round 116 the log has timings every 2 minutes (`perf:` lines) and each run over 25 ms; `ffrap_perf` logs them now.

**To find out:**
- Which steps and searches the timings name on a slower PC, and whether the stutter goes when they are fixed.
- What else could do it: the trace file (`ap_trace.txt`, a line per step, unbuffered), a `FindFirstOf` for an object that is not there (it goes through everything each call), or other mods.
- Whether Dragon's Maw is slow without the mod too.

**Ways to fix, once the timings say where:** keep found objects by path (as `Live` does) so searches happen only after a map load; spread the per-second work over the ticks between; run the slow scans less often away from chests.

**Round 117 (the user's desktop, 50 minutes of timings):** the main loop averaged 8 to 13 ms, and one run in four to one in ten went over 25 ms. The slow runs were the even ticks, where every step that runs one tick in two came together: the seed's extras and the continent locks (9 to 40 ms), the table patches (8 ms), the loot scan (7 ms), and every 5 s scale and settings (5 to 28 ms). The object searches were small (the busiest, `WBP_FieldFuncList2_C`, about 2 ms a second). So the time is in the steps, not the searches. **Built (mod build afd9cf66):** the extras and the patches run on odd ticks, and the extras are timed in eight parts, the locks and the level sync apart. To test: the laptop, and the next `perf:` lines to name the slow part of the extras.

**Round 118 (the user's laptop and desktop):** "better, but still noticeable, especially in towns" on the laptop; nothing felt on the desktop. The slow runs moved to the odd ticks, and the largest step on both computers was the story boss step: 7 to 26 ms on every odd tick, from a walk of every talk row to find two rows. The patches added 6 to 14 ms on the same ticks. **Built (mod build 2a4f7fce):** the story boss step finds its rows by `FindRow` and writes its battle group at a map's first pass and every 10 passes after. The patches and scale steps are timed in parts. To test: both computers' `perf:` lines.

**Round 119 (the user's desktop, shipped in v0.32.0):** 5 runs over 25 ms in 2 minutes, from 23 to 30, and the story boss step is gone from the timings. The largest step left was the quest colours' hook, tried every odd tick (about 7 ms each) until the Quests screen is first opened; it now waits for its class to load (`StaticFindObject` check, `805720b`, shipped in v0.32.0). Open in v0.32.0 playtesting (`docs/playtesting.md`): laptop and slower-PC `perf:` timings.

**Round 120 (the user's laptop, v0.32.0):** "definitely better", still seen now and then on the world map and in towns; a player says the same. The loop averaged 8 to 15 ms. The quest colours hook had never registered (the Quests screen was not opened) and still cost about 6 ms on every odd tick; the 5-second steps (settings, chest blanking, status file) came on the same tick as the locks and loot, 26 to 30 ms every 5 s; and `OnField()` searched for the field HUD about 6 times a tick. **Built (mod build 3f446645):** the hook is tried only with a reward line on screen, each 5-second step has a tick of its own (`state.STATUS_AT`), and `OnField()` is asked once per loop run. To test: the laptop's `perf:` lines.

**Round 139 (the user's desktop, v0.33.1):** two causes found. After the Quests screen was browsed, `patches: quest colours` took up to 518 ms: each coloured row was looked up again once its line was freed, and a `StaticFindObject` that finds nothing costs about 7 ms. And the `locks` step grew from 18 to 73 ms as the airship's shadow ignore list gained about 24 null entries per landing. **Built (mod build 984260ca):** rows whose line is gone are dropped with no look-up (`G.DropGoneRows`), and the null entries are taken off the list. To test: browsing quests, then airship landings.

## 56. Separate boss scaling options

**From tester feedback, paired with idea 49 for v0.33.0 (2026-11-27):**
- Separate On/Off switches for Enemy scaling and Boss scaling on the Settings tab.
- Separate `Casual`, `Normal`, and `Expert` preset rows for Enemies and Bosses (copied from `Difficulty`) in `Standard` mode, swapping to the 5 percentage sliders (`elevel`, `ehp`, `eatk`, `blevel`, `bpower`) when `Custom scaling` is turned on.
- `game.lua` already tells boss battle groups (`G.BOSSES` and Arena `9705` to `9721`) apart from regular field enemies, so no new engine probes are needed.

**Built in round 125 (mod build 8a217013), with idea 49:** **AP: Enemy scaling** and **AP: Boss scaling** switches, and **AP: Enemy strength** and **AP: Boss strength**. A kind switched off keeps the game's own stats (`off` in its knobs for `G.ScaleEnemies`). A boss strength never set follows the enemy strength, so a player's old setting holds for both. **Passed in round 125.**

## 60. No achievements a seed gives for free

**Asked (the user, round 145, 2026-12-04):** the Steam achievement "Conscience Renewed" (clear all party member substories) unlocked on loading a seed's save. A player who has not earned it would be let down to have it given.

**Found off-line (round 146):**
- The trophy names are 1-based: `ST_TrophyName_011` is `Achievement0010`. Talk rows give some achievements directly (`AchievementData.AchievementId`, such as `Tutorial_Chocobo` for "Kweh!"); `DT_AchievementCondition` lists others' conditions (all party members, all espers, the cave masters).
- "Conscience Renewed" is checked as a talk scene ends, against `DA_TrophyCharaQuestComplete`: counters 1 to 8, 31 and 33 at 50 or 60. The mod writes none of them, and Twin Titleholders was still open, so the cause is not known.

**Built in round 146 (mod build e76bd4e0, to test):** on a seed's save the asset's values are out of reach (`G.CharaTrophyHold`), and the counters are logged once a save.

**To find out:** the logged counters. Whether other achievements come free in a seed: the chapter clears (the story is skipped), "Those Who Defy Fate" (party members as items), the espers as items.

## 61. No player pawn on a new start (a slow load)

**Reported (a player, 2026-12-05, v0.33.1):** the game crashes on every Archipelago new game; a vanilla save with `/bind` works. Another player said the same, then deleted the message. The player's log shows UE4SS v4.0.0 (Git SHA 30afe5ff), released on 2026-11-12 and now GitHub's latest release. We test on v3.0.1 Beta d4aebbf0, and the README asks for "v3.0.1 Beta or newer", so new players get v4.

**Reported again (the same player, 2026-12-05):** the archive's v3 builds 1212-gd4aebbf0 and 1221-gaea3ed6e crash the same way. So the crash is not only v4's, and the default-object guess is weaker. The desktop's v3 (1ceefac8) is in no public zip, so no player runs the build we test on. Two causes are left: every public UE4SS build differs from 1ceefac8 here, or something in the player's seed. The user asked for the player's yaml. The user's own new starts without Rain worked on 1ceefac8 (2026-12-02: Lid and Jake, Lasswell and Fina, Fina and Archwitch Fina, Lid and Nichol), so Rain is not needed. Leaders not tried yet: Nichol, Archwitch Fina, Jake and Sakura. The test that tells them apart: on the desktop, `use v3-d4aebbf0` and an Archipelago new game on the user's own seed. If it finds no pawn, the UE4SS build is the cause; if it works, try the player's yaml on 1ceefac8. The hotfix's `Alive` checks stop the crash in both cases; the controller line in its log is still the clue to the cause.

**Found off-line (the player's log and minidump):**
- The crash is `EXCEPTION_ACCESS_VIOLATION reading address 0x10`, in UE4SS's Lua object calls, during a tick.
- The new start found no player pawn, both at the arrival and two ticks later (`newstart: not on the arrival's map, left there: map 1000, no player pawn`). `save.releaseMove` then called `G.InputState`, whose `pc:K2_GetPawn():GetClass()` reads the class (offset 0x10) of a null object. `pcall` does not catch it. The next line, `move input given back`, never came.
- The stack, named with v4.0.0's PDB (`tools/crashstack.py`): the mod's tick (`engine_tick_hook`, a delayed action), four nested `pcall`s, then a UObject member function, which reads the null object. This fits `G.InputState`'s `pcall` inside the tick's.
- Why there was no pawn is not known. A guess: v4's object search (`[HashTables]` in its log) gives `FindAllOf("PlayerController")` a class default object first, which has no pawn, and `Alive` does not exclude default objects.

**Built (tools, 2026-12-05):** `tools/ue4ss_switch.py` keeps both versions beside the game and switches them. `tools/crashstack.py` reads a player's minidump and names the frames only with the PDB of the UE4SS that crashed.

**The desktop (2026-12-05):** its v3 is Git SHA 1ceefac8, a build in no archive zip, with no PDB. `ue4ss_switch.py add-live v3` stores a copy of the live install (UE4SS's own files only). v3 and v4 are stored there, with the archive's 1212-gd4aebbf0 build as `v3-d4aebbf0`; a v4-and-back round trip left all 67 UE4SS and mod files the same. v3 is live.

**Built (round 149, mod build 984879e6, commit e205874):** `G.InputState` and `G.Snapshot` check the pawn with `Alive` first; `PlayerController()` skips default objects and archetypes and prefers the controller with a pawn; the new start's no-pawn line names the controller used (`G.PlayerControllerName`). The v0.33.2 hotfix carries only this fix: branch `release/0.33` from 434e906 (fix a078db4, bump bbd3cc6), packaged with mod build e8cdee32 and apworld build 269df588; `main` moved to world 0.33.3, mod 0.64.3 (bfda55a).

**Found in round 150 (the laptop, 2026-12-06):** two of three new starts found no pawn, on the archive's v3 (battery saver) and on v4; the third, on v3, found it at once. The controller was the real one, so the default-object guess was wrong. The pawn came seconds late: the start looked once, a second after the arrival, and gave up. On 0.33.1 that crashed, on every UE4SS build. On v4 the quest tracker also read an object where v3 gives a number.

**Built in round 150 (mod build 5080c185):** the start looks again each tick until the 10 s hold runs out (f50493c); the quest tracker takes only a number as a category (81a5e2b). The hotfix carries the first (03385b2, mod build d45066a1).

**Passed in round 150 (the laptop, the game held to one CPU core):** the hotfix's own mod (d45066a1) on v4 and on the archive's v3. Both starts found no pawn, waited 3 ticks, and put the player at Grandshelt.

**Released in v0.33.2 (2026-12-06).** **To do:** watch for `failed:` lines on v4 elsewhere; then the README can name v4 as tested.

## 62. The jump rope minigame as locations

**Idea (the user, the scratchpad, 2026-12-06):** the jump rope minigame's rewards as Archipelago locations, behind their own option, off by default. Deferred to v0.35.0 (the user, 2026-12-07).

**To find out:** where the minigame is, what it rewards and at which scores, and which flag or counter records each reward.

## 64. Two scaling strengths instead of three

**Idea (Lostii, a Discord tester, 2026-12-09):** "Maybe 3 difficulty levels is too much and we should reduce it to two?" The game's own difficulty (Casual, Normal, Expert) stacks on top of ours, so a player already has nine pairs.

**Built in round 159 (mod 0.64.6 build 24996ecd):** not this, but each strength moved up one, so Normal is round 158's Expert. Testing that first.

**Round 166:** the user and a tester say the scaling feels better on Normal; nobody has compared the three yet.

**Round 167 (the user):** the scaling "feels great all around now" on Normal. Still nobody has compared the three strengths.

**To find out:** whether testers can tell the three apart after round 159. Dropping one means a strength row of two choices (every radio button table in the game is in use, round 52), and saved settings of 2 must map to the new top.

## 66. The game slows to a crawl in a long session

**Finding (the user, round 161, 2026-12-09):** about 40 minutes into a session on mod build 44f95208, the game slowed until it was hard to play. It got bad in the Phantom Train battle and stayed slow after it.

**What is known (round 161):** the mod's ticks cost the same through the whole session. Two 100 ms loops (ours and FFR_MapMarkers') ran less often from the Phantom Train battle on: the frames got longer while our Lua work did not. Round 161 logs the Lua heap and each loop's time between runs in the perf summary (mod build d70aea69).

**Round 166 (the user):** not seen again in later sessions; the user takes it for a one-off. Open until a long session shows the heap flat.

**To find out:** whether the Lua heap grows over a session; whether a restart brings the speed back; whether it happens with `fastskip` off, or on v0.33.5 (round 159's scaling only); whether hooks that run outside the ticks cost more as the session goes on.

## 67. Bosses that open with a party-wide attack

**Finding (Lostii, a Discord tester, 2026-12-09, on round 159's scaling):** at party level 42 to 47 Behemoth opened with Flame Blast, twice in a row, and killed the whole party. In his third phase Meteor hit for 8000 against 2000 HP. Field enemies in the Crystal Tower hit for 1600 with a plain attack. The user: the Sworn Six open with party-wide attacks too.

**What is known (round 162):** the tester met Behemoth with two continents of shops, as tier B let him in. Round 162 moved him to tier C, so a seed now gives four continents' gear first. Scaled bosses stand a few levels over the party (`bossAt` 107% to 112%), so levelling up does not make one easier.

**Built in round 163 (mod build 7a86c925):** power tapers past counted level 30, enemies 1.5% a counted level (floor 50%) and bosses 1% (floor 60%), as HP has since round 158. Lostii's hard hitters in the Crystal Tower were the Chameleons.

**Round 166 (the user, level 48):** field enemies feel good, and bosses fight back but can be beaten; a tester agrees. Boss HP may still be high. Behemoth stayed out of logic until tier C (passed).

**Round 167 (the user, mod build 19c49d8c, apworld build 7a95ed67):** scaling passed: it "feels great all around now". But a tester on v0.33.6 met Behemoth in logic with every tier need and no Vision, and could not beat him, and others found him hard too. Behemoth is tier D at 52 now (five members, six continents, the Airship), and every tier from B asks for a Vision per party member (docs/boss_logic.md, section 1).

**To find out:** whether boss HP past level 40 is still too high; whether a party that meets Behemoth in tier D logic, with five Visions, can live through his opening; whether the top of the scaling is too steep past party level 40 (field attack 115% on Normal since round 159); whether bosses whose first turn hits the whole party need a fire or other resist in logic, or a lower power.

## 68. Which quality-of-life features are settings

**Question (the user, 2026-12-09):** the instant scene skip is a setting on the Archipelago page (round 160). The princess's safes with no turn-in (idea 37) and fast travel from dungeons (round 84) are always on in a seed's save. Should all three be settings, or none?

**Answer in round 163 (not built):** keep the line where it is. A setting is a player's taste that changes nothing in the seed: the rates, encounters, scaling and the instant skip, which a player who reads every scene may want off. The other two are part of how an open-world seed plays: the safes follow the shards Archipelago sends, and the lift and raft fixes (rounds 113 and 114) were built around fast travel out of a dungeon. A switch to turn them off would be a path nobody plays or tests. The Seed tab could list them as the seed's own rules, so players know they are there.

**Built in round 164 (the user, mod build a93b27f8):** the Seed tab ends with a **Quality of life** section: fast travel from dungeons, the palace safes with no talk, and the scene skip as its setting has it. It passed in round 166, but the heading looked like an empty row.

**Built in round 166 (the user, mod build 2e1c06b9):** no heading; each line starts "QoL:": "Fast travel from anywhere", "Oblivion Palace - skip talking to the princess", "Scene skip - instant" or "hold to skip".

## 69. The game's updates

**Finding (round 167, 2026-12-10):** the game's first update is a patch pak (`FFRS-Windows_0_P`, 606 files) and a new exe. Its notes: a 3D Resonance movie skip, the Colosseum's first-time rewards, calling the airship before the story gives it, typos. Off-line, against our November dump:
- No Blueprint the mod hooks changed, and every native class and function the mod calls is still in the exe.
- `data/game/` changes in three rows, none a location: the Colosseum's new shiny (uid 5, `{IsCompensationItem}`), and the Bow pedestal and Chloe's quest step in the Chamber of Arms, which test the Bow's awakening flags (903, 933) in place of the Artemis Bow.
- The Colosseum's shiny runs `BP_CompensationEntry`: native code (`CPP_BFL_Compensation::GetCompensationItemData`) lists the items owed from `CDT_Colosseum_RankBattle`, the Blueprint adds them to the bag, and `UpdateReceivedFlags` marks them. The mod writes the stand-in into that table's `FirstWinItemList` for the seed's ranks.
- The airship fix is in the exe only.
- Our usmap is the old exe's: the skill animation tables read empty, and `eDataTableType` gained a member.

**Round 168 (the user's test):** on a seed's save the shiny did not show until the third Arena battle was won, the one whose first-time reward is the Ancient Greatsword. Then it showed and gave the Greatsword a second time. So the game checks the Arena wins against the bag. **Built in round 168** (mod build `bcc239d2`, to test): on a seed's save the spot gets a condition that never holds (`{IsCompensationItem}&!{IsCompensationItem}`) and is hidden with no collision, every tick on map 2016 (`G.HideCompensationSpot`).

**Round 168 (the new usmap):** with the new exe's usmap, `DT_CompensationColosseumData` reads 14 rows. The spot does not read `CDT_Colosseum_RankBattle`: each row is one Arena battle (`ColosseumArenaId`) with its own item and two event flags, `CompensationFlagIndex` and `ReceivedFlagIndex` (1500 to 1527). The items: Adamantite (rank 1 battle 2, rank 2 battles 2 and 3), Ancient Greatsword, Gaia Hammer, Ancient Cuirass, Reflect, Barrier and Protect Rings, and rank 4's Super Ribbon, Lorica Sancta, Lorica Apocalyptica, Dragon Seal and Omega Badge. So on a seed's save it would hand out real copies of Arena locations' items, three extra Adamantite (Aileen's forge counts them) and a second Gaia Hammer. Hiding the spot covers all of it. The mod and the apworld use none of these flags. The skill animation tables read again (430, 942 and 1355 rows), and `eDataTableType` reads right; `data/game/` is unchanged.

**After each update:** make a fresh usmap (press **Ctrl+Numpad 6** in game (UE4SS's built-in Keybinds mod), or click **Generate .usmap file** on the **Dumpers** tab of the UE4SS console. UE4SS v4 writes `FFRS\Binaries\Win64\ue4ss\FFRS-<version>+UE5-<UE4SS sha>.usmap`, and the dump tool takes the newest usmap by itself), dump the game again (`tools/dump_game`), run `python tools/gen_from_dump.py`, and diff `data/game/` and the dump against the last one. List the patch pak's files first: they are what changed.
